"""Read-only Linux log worker. Uses the host's file cache and a compact line index."""
import array
import bisect
from collections import deque
from concurrent.futures import ProcessPoolExecutor, TimeoutError as FutureTimeout, wait
from concurrent.futures.process import BrokenProcessPool
from functools import lru_cache
import json
import multiprocessing
import os
import posixpath
import queue
import re
import signal
import stat
import sys
import threading
import time

WORKER_VERSION = "__LOGRAM_VERSION__"  # 模板占位符：构建时由 LogRAM.Core 将根目录 Directory.Build.props 的 Version 替换后嵌入；版本唯一来源见该文件。
MAX_RESULTS = 1000
MAX_REPLY_BYTES = 1024 * 1024
MAX_SEARCH_REPLY_BYTES = 10 * 1024 * 1024
MAX_LINE_BYTES = 16 * 1024
CHUNK_BYTES = 16 * 1024 * 1024
WORKING_BYTES = 16 * 1024 * 1024
MEMORY_RESERVE_BYTES = 64 * 1024 * 1024
INDEX_ITEM_BYTES = array.array("Q").itemsize
INDEX_HEADER_BYTES = sys.getsizeof(array.array("Q"))
INDEX_CHECK_LINES = 256 * 1024
NEWLINES = re.compile(b"\n")


class Cancelled(Exception):
    pass


def check_cancel(event):
    if event.is_set():
        raise Cancelled()


def full_path(path):
    if not isinstance(path, str) or not path or len(path) > 32768:
        raise ValueError("Invalid remote path")
    return os.path.abspath(os.path.expanduser(path))


def decode(raw, encoding, first=False):
    codec = "gbk" if encoding == "gbk" else ("utf-8-sig" if first else "utf-8")
    return raw.rstrip(b"\r\n").decode(codec, errors="replace")


def reply_cost(item):
    return len(json.dumps(item, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) + 1


def read_kib(path):
    values = {}
    with open(path) as source:
        for line in source:
            parts = line.split()
            if len(parts) == 3 and parts[2] == "kB":
                values[parts[0].rstrip(":")] = int(parts[1]) * 1024
    return values


def cgroup_available(available):
    try:
        with open("/proc/self/cgroup") as source:
            groups = source.readlines()
    except FileNotFoundError:
        return available
    for line in groups:
        _, controllers, group = line.strip().split(":", 2)
        if not controllers:
            root, limit_name, usage_name = "/sys/fs/cgroup", "memory.max", "memory.current"
        elif "memory" in controllers.split(","):
            root, limit_name, usage_name = "/sys/fs/cgroup/memory", "memory.limit_in_bytes", "memory.usage_in_bytes"
        else:
            continue
        directory = posixpath.normpath(root + "/" + group.lstrip("/"))
        if posixpath.commonpath([directory, root]) != root:
            directory = root
        while True:
            try:
                with open(posixpath.join(directory, limit_name)) as source:
                    limit = source.read().strip()
            except FileNotFoundError:
                limit = "max"
            if limit != "max":
                with open(posixpath.join(directory, usage_name)) as source:
                    used = int(source.read().strip())
                available = min(available, max(0, int(limit) - used))
            if directory == root:
                break
            directory = posixpath.dirname(directory)
    return available


def memory_status():
    if sys.platform == "win32":
        # Keep the same worker testable against the Windows client's local protocol fixtures.
        import ctypes
        from ctypes import wintypes

        class MemoryStatus(ctypes.Structure):
            _fields_ = [("length", wintypes.DWORD), ("load", wintypes.DWORD)] + [
                (name, ctypes.c_ulonglong) for name in ("total", "available", "page_total", "page_available", "virtual_total", "virtual_available", "extended")]

        class ProcessMemory(ctypes.Structure):
            _fields_ = [("length", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
                (name, ctypes.c_size_t) for name in ("peak_rss", "rss", "peak_paged", "paged", "peak_nonpaged", "nonpaged", "pagefile", "peak_pagefile")]

        system, process = MemoryStatus(), ProcessMemory()
        system.length, process.length = ctypes.sizeof(system), ctypes.sizeof(process)
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        get_memory = ctypes.WinDLL("psapi", use_last_error=True).GetProcessMemoryInfo
        get_memory.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
        if not kernel.GlobalMemoryStatusEx(ctypes.byref(system)) or not get_memory(kernel.GetCurrentProcess(), ctypes.byref(process), process.length):
            raise ctypes.WinError(ctypes.get_last_error())
        return dict(availableBytes=system.available, processBytes=process.rss)
    try:
        rss = read_kib("/proc/self/smaps_rollup")["Rss"]
    except (FileNotFoundError, PermissionError):
        rss = read_kib("/proc/self/status")["VmRSS"]
    return dict(availableBytes=available_memory(), processBytes=rss)


def available_memory():
    if sys.platform == "win32":
        return memory_status()["availableBytes"]
    return cgroup_available(read_kib("/proc/meminfo")["MemAvailable"])


def memory_budget():
    try:
        available = available_memory()
    except (OSError, KeyError, ValueError) as error:
        raise OSError("Cannot determine remote free memory; operation refused: " + str(error)) from error
    return max(0, min(available * 4 // 5, available - MEMORY_RESERVE_BYTES)), available


def require_memory(required):
    budget, available = memory_budget()
    if required > budget:
        raise MemoryError("Remote memory insufficient: need at least %.1f MiB extra, %.1f MiB available "
                          "(reserve 20%% or 64 MiB, whichever is larger)" %
                          (required / 1048576, available / 1048576))


def build_index(source, size, event, previous=None, previous_longest=0):
    starts = previous if previous is not None else array.array("Q")
    original_count = len(starts)
    offset = line_start = starts[-1] if starts else 0
    longest = previous_longest
    check_index_at = original_count
    source.seek(offset)
    try:
        if not starts and size:
            starts.append(0)
        while offset < size:
            check_cancel(event)
            length = min(CHUNK_BYTES, size - offset)
            require_memory(length)
            chunk = source.read(length)
            if len(chunk) != length:
                raise OSError("The log was truncated while indexing; reopen it")
            for newline in NEWLINES.finditer(chunk):
                end = offset + newline.end()
                if end - line_start > longest:
                    longest = end - line_start
                line_start = end
                if end < size:
                    if len(starts) >= check_index_at:
                        check_cancel(event)
                        check_index_at = len(starts) + INDEX_CHECK_LINES
                        if check_index_at * INDEX_ITEM_BYTES > sys.getsizeof(starts) - INDEX_HEADER_BYTES:
                            # The array may hold its previous allocation while growing.
                            require_memory((check_index_at * 17 // 16 + 8) * INDEX_ITEM_BYTES)
                    starts.append(end)
            offset += length
            del chunk
        longest = max(longest, size - line_start)
        require_memory(WORKING_BYTES + longest * 16)
        check_cancel(event)
    except BaseException:
        del starts[original_count:]
        raise
    return starts, longest


def regex_timeout(signum, frame):
    raise TimeoutError("Regex exceeded the 2 second per-line limit")


def is_stable_caseless_char(char):
    return char.casefold() == char and char.lower() == char and char.upper() == char


def caseless_anchor(term, encoding):
    if not term or "\r" in term or "\n" in term:
        return None
    codec = "gbk" if encoding == "gbk" else "utf-8"
    best, best_length, run = None, -1, []

    def flush():
        nonlocal best, best_length, run
        if run:
            try:
                data = "".join(run).encode(codec)
            except (UnicodeEncodeError, ValueError):
                data = None
            if data is not None and len(data) > best_length:
                best, best_length = data, len(data)
        run = []

    for char in term:
        if char != "\ufffd" and is_stable_caseless_char(char):
            run.append(char)
        else:
            flush()
    flush()
    return best


@lru_cache(maxsize=16)
def search_matcher(spec):
    pattern, includes, include_all, excludes, sensitive, use_regex, encoding = spec
    regex = re.compile(pattern, 0 if sensitive else re.IGNORECASE) if use_regex else None
    if not sensitive:
        pattern = pattern.casefold()
        includes = tuple(term.casefold() for term in includes)
        include_all = tuple(term.casefold() for term in include_all)
        excludes = tuple(term.casefold() for term in excludes)
    terms = (pattern, includes, include_all, excludes)
    ascii_terms = None
    if regex is None and all(term.isascii() for term in (spec[0],) + spec[1] + spec[2] + spec[3]):
        ascii_terms = (pattern.encode("ascii"), tuple(term.encode("ascii") for term in includes),
                       tuple(term.encode("ascii") for term in include_all), tuple(term.encode("ascii") for term in excludes))
    anchors = None
    if regex is None:
        raw_terms = (spec[0],) + spec[1] + spec[2] + spec[3]
        computed = tuple(caseless_anchor(term, encoding) for term in raw_terms)
        pattern_anchor = computed[0]
        include_anchors = computed[1:1 + len(spec[1])]
        all_anchors = computed[1 + len(spec[1]):1 + len(spec[1]) + len(spec[2])]
        exclude_anchors = computed[1 + len(spec[1]) + len(spec[2]):]
        required_ok = (not spec[0] or pattern_anchor is not None) and all(anchor is not None for anchor in all_anchors)
        any_ok = not include_anchors or all(anchor is not None for anchor in include_anchors)
        if required_ok and any_ok:
            anchors = (pattern_anchor, include_anchors, all_anchors, exclude_anchors)
    return regex, terms, ascii_terms, anchors, sensitive, encoding


def matching_lines(raw, first, offset, spec, event):
    regex, terms, ascii_terms, anchors, sensitive, encoding = search_matcher(spec)
    if encoding == "utf8" and offset == 0 and raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
        offset = 3
    if ascii_terms is not None and ascii_terms[0] and not any(ascii_terms[1:]) and b"\r" not in ascii_terms[0] and b"\n" not in ascii_terms[0] and raw.isascii():
        # Byte scans skip whole spans of non-matching lines without allocating or decoding them.
        target = ascii_terms[0]
        comparable = raw if sensitive else raw.lower()
        cursor, index = 0, first
        while cursor < len(raw):
            check_cancel(event)
            match = comparable.find(target, cursor)
            if match < 0:
                break
            index += raw.count(b"\n", cursor, match)
            yield index
            newline = raw.find(b"\n", match + len(target))
            if newline < 0:
                break
            cursor, index = newline + 1, index + 1
        return

    if regex is None and anchors is not None and anchors[0] is not None and not any(anchors[1:]):
        # Byte-scan a caseless anchor (a maximal run of characters without case
        # variants) and decode-verify only candidate lines. The anchor cannot
        # contain a newline byte in UTF-8 or GBK, so a hit lies within one line.
        target = anchors[0]
        pattern_text = terms[0]
        cursor, index = 0, first
        while cursor < len(raw):
            check_cancel(event)
            match = raw.find(target, cursor)
            if match < 0:
                break
            index += raw.count(b"\n", cursor, match)
            line_start = raw.rfind(b"\n", cursor, match) + 1
            newline = raw.find(b"\n", match)
            line_end = len(raw) if newline < 0 else newline
            text = decode(raw[line_start:line_end], encoding, offset == 0 and line_start == 0)
            comparable = text if sensitive else text.casefold()
            if pattern_text in comparable:
                yield index
            if newline < 0:
                break
            cursor, index = newline + 1, index + 1
        return

    cursor, index = 0, first
    # A BOM can be the sole content of a final line.
    while cursor < len(raw) or (cursor == 0 and offset == 3 and not raw):
        if regex is not None or (index - first) % 1024 == 0:
            check_cancel(event)
        newline = raw.find(b"\n", cursor)
        end = len(raw) if newline < 0 else newline
        line = raw[cursor:end]
        anchor_rejected = False
        if regex is None and anchors is not None and not (ascii_terms is not None and line.isascii()):
            pattern_anchor, include_anchors, all_anchors, _exclude_anchors = anchors
            anchor_rejected = (
                (pattern_anchor is not None and pattern_anchor not in line) or
                any(anchor not in line for anchor in all_anchors) or
                (bool(include_anchors) and all(anchor not in line for anchor in include_anchors)))
        if anchor_rejected:
            pattern, includes, include_all, excludes = terms
            comparable = ""
            matches = False
        elif ascii_terms is not None and line.isascii():
            pattern, includes, include_all, excludes = ascii_terms
            comparable = line.rstrip(b"\r")
            if not sensitive:
                comparable = comparable.lower()
            matches = not pattern or pattern in comparable
        else:
            pattern, includes, include_all, excludes = terms
            text = decode(line, encoding, offset == 0 and cursor == 0)
            comparable = text if sensitive else text.casefold()
            if regex is not None:
                if hasattr(signal, "setitimer"):
                    signal.setitimer(signal.ITIMER_REAL, 2)
                try:
                    matches = regex.search(text) is not None
                finally:
                    if hasattr(signal, "setitimer"):
                        signal.setitimer(signal.ITIMER_REAL, 0)
            else:
                matches = not pattern or pattern in comparable
        if (matches and (not includes or any(term in comparable for term in includes))
                and (not include_all or all(term in comparable for term in include_all))
                and not any(term in comparable for term in excludes)):
            yield index
        cursor, index = end + 1, index + 1


def start_search_process(path, event):
    global search_descriptor, search_cancel
    search_descriptor = os.open(path, os.O_RDONLY)
    search_cancel = event
    signal.signal(signal.SIGALRM, regex_timeout)


def search_block(block, spec, keep):
    first, stop, start, end = block
    check_cancel(search_cancel)
    raw = os.pread(search_descriptor, end - start, start)
    if len(raw) != end - start:
        raise OSError("The log changed while searching; refresh it")
    count, last = 0, -1
    indexes = array.array("Q")
    for index in matching_lines(raw, first, start, spec, search_cancel):
        count += 1
        last = index
        if len(indexes) < keep:
            indexes.append(index)
    return count, last == stop - 1, indexes


class Agent:
    def __init__(self):
        self.file = None
        self.starts = array.array("Q")
        self.size = 0
        self.longest = 0
        self.pool = None
        self.pool_size = 1
        if sys.platform == "linux":
            try:
                self.pool_size = min(4, len(os.sched_getaffinity(0)))
            except OSError:
                pass

    def close(self):
        if self.pool is not None:
            self.pool.shutdown()
            self.pool = None
        if self.file is not None:
            self.file.close()
            self.file = None

    def metadata(self):
        return dict(path=self.path, fileSize=self.size, lineCount=len(self.starts))

    def open(self, request, event):
        path = full_path(request["path"])
        descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
        new_file = os.fdopen(descriptor, "rb")
        info = os.fstat(new_file.fileno())
        if not stat.S_ISREG(info.st_mode):
            new_file.close()
            raise ValueError("Only regular log files can be opened")
        encoding = request.get("encoding", "utf8")
        if encoding not in ("utf8", "gbk"):
            new_file.close()
            raise ValueError("Encoding must be utf8 or gbk")
        try:
            starts, longest = build_index(new_file, info.st_size, event)
        except BaseException:
            new_file.close()
            raise
        self.close()
        self.file, self.path, self.encoding = new_file, path, encoding
        self.identity = (info.st_dev, info.st_ino)
        self.starts, self.longest, self.size = starts, longest, info.st_size
        return self.metadata()

    def list_directory(self, request, event):
        query = request.get("path", "~")
        path = full_path(query)
        prefix = ""
        if (request.get("filter") and not query.endswith(("/", os.sep)) and query != "~"
                and path != os.path.dirname(path)) or not os.path.isdir(path):
            path, prefix = os.path.dirname(path), os.path.basename(path)
        entries, limited = [], False
        with os.scandir(path) as directory:
            for entry in directory:
                check_cancel(event)
                if not entry.name.startswith(prefix):
                    continue
                try:
                    info = entry.stat()
                except OSError:
                    continue
                if stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode):
                    if len(entries) >= MAX_RESULTS:
                        limited = True
                        break
                    entries.append(dict(name=entry.name, path=entry.path,
                                        isDirectory=stat.S_ISDIR(info.st_mode), size=info.st_size))
        entries.sort(key=lambda entry: (not entry["isDirectory"], entry["name"].casefold()))
        return dict(path=path, parent=os.path.dirname(path), entries=entries,
                    limited=limited, prefix=prefix)

    def line(self, line_index):
        start = self.starts[line_index]
        end = self.starts[line_index + 1] if line_index + 1 < len(self.starts) else self.size
        self.file.seek(start)
        raw = self.file.read(min(end - start, MAX_LINE_BYTES))
        clipped = end - start > MAX_LINE_BYTES
        text = decode(raw, self.encoding, start == 0) + (" … [truncated]" if clipped else "")
        return dict(lineNumber=line_index + 1, text=text, startOffset=start, nextOffset=end)

    def read(self, request, event):
        count = request.get("maxLines", 100)
        if not isinstance(count, int) or not 1 <= count <= 2000:
            raise ValueError("maxLines must be between 1 and 2000")
        start = max(0, min(int(request.get("startLine", 1)) - 1, len(self.starts) - 1))
        lines, used = [], 0
        for index in range(start, min(len(self.starts), start + count)):
            check_cancel(event)
            line = self.line(index)
            cost = reply_cost(line)
            if lines and used + cost > MAX_REPLY_BYTES:
                break
            lines.append(line)
            used += cost
        return dict(lines=lines, startOffset=lines[0]["startOffset"] if lines else 0,
                    nextOffset=lines[-1]["nextOffset"] if lines else 0)

    def refresh(self, request, event):
        info = os.stat(self.path)
        old_size, old_lines = self.size, len(self.starts)
        truncated = (info.st_dev, info.st_ino) != self.identity or info.st_size < old_size
        if not truncated and info.st_size > old_size:
            starts, longest = build_index(self.file, info.st_size, event, self.starts, self.longest)
            self.starts, self.longest, self.size = starts, longest, info.st_size
        return dict(oldFileSize=old_size, newFileSize=info.st_size, oldLineCount=old_lines,
                    newLineCount=len(self.starts), isTruncated=truncated)

    def search_blocks(self, first, stop, range_end):
        while first < stop:
            start = self.starts[first]
            if range_end - start <= CHUNK_BYTES:
                yield first, stop, start, range_end
                break
            next_line = max(first + 1, bisect.bisect_right(self.starts, start + CHUNK_BYTES, first + 1, stop) - 1)
            yield first, next_line, start, self.starts[next_line] if next_line < stop else range_end
            first = next_line

    def parallel_search(self, blocks, spec, retain, workers, event, on_block):
        if self.pool is None:
            context = multiprocessing.get_context("spawn")
            try:
                self.scan_cancel = context.Event()
                # Each child opens the already validated inode, including after a rename.
                path = "/proc/%d/fd/%d" % (os.getpid(), self.file.fileno())
                self.pool = ProcessPoolExecutor(self.pool_size, mp_context=context, initializer=start_search_process,
                                                initargs=(path, self.scan_cancel))
            except (OSError, ImportError):
                self.pool_size = 1
                return
        self.scan_cancel.clear()
        pending = deque()

        def submit():
            block = next(blocks, None)
            if block is not None:
                pending.append((block, self.pool.submit(search_block, block, spec, retain())))

        try:
            for _ in range(workers):
                submit()
            while pending:
                check_cancel(event)
                block, future = pending[0]
                try:
                    result = future.result(timeout=0.1)
                except FutureTimeout:
                    if not future.done():
                        continue
                    result = future.result()
                pending.popleft()
                on_block(block, *result)
                submit()
        except BaseException as error:
            self.scan_cancel.set()
            futures = [future for _, future in pending]
            for future in futures:
                future.cancel()
            wait(futures)
            if isinstance(error, BrokenProcessPool):
                self.pool.shutdown()
                self.pool = None
                self.pool_size = 1
                return
            raise

    def search(self, request, event, progress):
        pattern = request.get("pattern", "")
        includes, excludes = tuple(request.get("includes", [])), tuple(request.get("excludes", []))
        include_all = tuple(request.get("includeAll", []))
        if not pattern and not includes and not include_all and not excludes:
            raise ValueError("A search condition is required")
        spec = (pattern, includes, include_all, excludes, request.get("caseSensitive", False),
                request.get("useRegex", False), self.encoding)
        search_matcher(spec)
        first = max(0, int(request.get("startLine", 1)) - 1)
        last = request.get("endLine")
        if last is not None and (isinstance(last, bool) or not isinstance(last, int) or last <= first):
            raise ValueError("endLine must be at least startLine")
        stop = len(self.starts) if last is None else min(last, len(self.starts))
        max_results = request.get("maxResults")
        if max_results is not None and (isinstance(max_results, bool) or not isinstance(max_results, int) or max_results < 0):
            raise ValueError("maxResults must be a non-negative integer")
        reply_limit = request.get("maxReplyBytes")
        if reply_limit is None:
            reply_limit = MAX_SEARCH_REPLY_BYTES
        elif isinstance(reply_limit, bool) or not isinstance(reply_limit, int) or not 1 <= reply_limit <= MAX_SEARCH_REPLY_BYTES:
            raise ValueError("maxReplyBytes must be between 1 and %d" % MAX_SEARCH_REPLY_BYTES)
        before, after = request.get("before", 0), request.get("after", 0)
        if any(isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 200 for value in (before, after)):
            raise ValueError("before and after must be between 0 and 200")
        page_only = request.get("pageOnly", False)
        range_end = self.starts[stop] if stop < len(self.starts) else self.size
        search_size = range_end - self.starts[first] if first < stop else 0
        reply_working = 0 if max_results == 0 else min(reply_limit * 5, search_size * 4 + max(0, stop - first) * 512 + MAX_REPLY_BYTES)
        block_working = WORKING_BYTES + min(CHUNK_BYTES, search_size) * 2 + self.longest * 16
        require_memory(block_working + reply_working)
        count, results, used, last_matched = 0, [], 0, False
        limit_reached = max_results == 0
        last_progress = time.monotonic()

        def accept(index):
            nonlocal used, limit_reached
            if limit_reached:
                return
            check_cancel(event)
            line = self.line(index)
            result = dict(lineNumber=line["lineNumber"], offset=line["startOffset"], text=line["text"])
            cost = reply_cost(result)
            if not results or used + cost <= reply_limit:
                results.append(result)
                used += cost
                limit_reached = used >= reply_limit or (max_results is not None and len(results) >= max_results)
            else:
                limit_reached = True

        def report(end):
            nonlocal last_progress
            if time.monotonic() - last_progress >= 0.25:
                progress(dict(bytesRead=end, totalBytes=self.size, matchCount=count))
                last_progress = time.monotonic()

        def retained_indexes():
            if limit_reached:
                return 0
            # Every serialized match uses more than 32 bytes, even with empty text.
            limit = (reply_limit - used) // 32 + 1
            return limit if max_results is None else min(limit, max_results - len(results))

        scanned_through = first
        workers = 1
        if not page_only and search_size >= 2 * CHUNK_BYTES and self.pool_size > 1:
            budget, _ = memory_budget()
            per_worker = block_working + retained_indexes() * INDEX_ITEM_BYTES * 2
            workers = min(self.pool_size, (budget - reply_working) // per_worker)
        if workers > 1:
            def accept_block(block, block_count, block_last, indexes):
                nonlocal count, last_matched, scanned_through
                count += block_count
                last_matched = block_last
                for index in indexes:
                    if limit_reached:
                        break
                    accept(index)
                report(block[-1])
                scanned_through = block[1]

            self.parallel_search(self.search_blocks(first, stop, range_end), spec, retained_indexes, workers, event, accept_block)
        for block_first, block_stop, start, end in self.search_blocks(scanned_through, stop, range_end):
            check_cancel(event)
            self.file.seek(start)
            raw = self.file.read(end - start)
            if len(raw) != end - start:
                raise OSError("The log changed while searching; refresh it")
            last_matched = False
            for index in matching_lines(raw, block_first, start, spec, event):
                count += 1
                last_matched = index == block_stop - 1
                accept(index)
                if page_only and limit_reached:
                    break
            del raw
            if page_only and limit_reached:
                break
            report(end)
        check_cancel(event)
        if not page_only:
            progress(dict(bytesRead=self.size, totalBytes=self.size, matchCount=count))
        reply = dict(matchCount=count, results=results, lastLineMatched=last_matched)
        if (before or after) and results:
            reply["context"], reply["contextTruncated"] = self.search_context(results, before, after, used, reply_limit, event)
        return reply

    def search_context(self, matches, before, after, used, reply_limit, event):
        lines = []
        seen = {match["lineNumber"] for match in matches}
        for match in matches:
            number = match["lineNumber"]
            for line_number in range(max(1, number - before), min(len(self.starts), number + after) + 1):
                if line_number in seen:
                    continue
                check_cancel(event)
                line = dict(lineNumber=line_number, text=self.line(line_number - 1)["text"], isMatch=False)
                cost = reply_cost(line)
                if used + cost > reply_limit:
                    return lines, True
                used += cost
                seen.add(line_number)
                lines.append(line)
        return lines, False

    def dispatch(self, request, event, progress):
        operation = request.get("op")
        request = request.get("arguments", request)
        if operation == "memory":
            return {}
        if operation == "list":
            return self.list_directory(request, event)
        if operation == "open":
            return self.open(request, event)
        if self.file is None:
            raise ValueError("Open a log first")
        if operation == "read":
            return self.read(request, event)
        if operation == "refresh":
            return self.refresh(request, event)
        if operation == "search":
            return self.search(request, event, progress)
        raise ValueError("Unknown operation")


def serve():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    pending, events = queue.Queue(), {}

    def emit(value):
        print(json.dumps(value, ensure_ascii=False, separators=(",", ":")), flush=True)

    def receive():
        try:
            for raw in sys.stdin.buffer:
                request = json.loads(raw)
                request_id = request["id"]
                if request.get("op") == "cancel":
                    event = events.get(request_id)
                    if event is not None:
                        event.set()
                else:
                    event = threading.Event()
                    events[request_id] = event
                    pending.put((request, event))
        finally:
            for event in list(events.values()):
                event.set()
            pending.put(None)

    if hasattr(signal, "SIGALRM"):
        signal.signal(signal.SIGALRM, regex_timeout)
    agent = Agent()
    emit(dict(ready=1, home=os.path.expanduser("~"), version=WORKER_VERSION))
    threading.Thread(target=receive, daemon=True).start()
    try:
        while True:
            item = pending.get()
            if item is None:
                break
            request, event = item
            request_id = request["id"]
            try:
                check_cancel(event)
                result = agent.dispatch(request, event,
                                        lambda value: emit(dict(id=request_id, progress=value, memory=memory_status())))
                emit(dict(id=request_id, result=result, memory=memory_status()))
            except Cancelled:
                emit(dict(id=request_id, cancelled=True))
            except Exception as error:
                emit(dict(id=request_id, error=str(error) or "Remote memory exhausted; operation refused"))
            finally:
                events.pop(request_id, None)
    except BrokenPipeError:
        pass
    finally:
        agent.close()


if __name__ == "__main__":
    serve()
