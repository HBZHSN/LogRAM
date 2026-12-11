using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Numerics;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Threading.Tasks;

namespace LogRAM;

public sealed class LogFileDocument : ILogDocument
{
    public static readonly long MaxFileSize = CalculateMaxFileSize();

    public static long CurrentOpenLimit => Math.Min(MaxFileSize, CalculateMaxFileSize());

    private const double AvailableMemoryUsageRatio = 0.8;

    private const int ChunkBits = 26;
    private const int ChunkSize = 1 << ChunkBits;
    private const int ChunkMask = ChunkSize - 1;
    private const int SearchBatchSize = 1024;
    private const int AdvancedSubBlockSize = 256 * 1024;
    private const long ProgressBytes = 64L * 1024L * 1024L;
    private const long ParallelPlainSearchThreshold = 256L * 1024L * 1024L;
    private static readonly TimeSpan RegexTimeout = TimeSpan.FromSeconds(2);

    private static readonly Vector<byte> VectorLowercaseA = new((byte)'a');
    private static readonly Vector<byte> VectorLowercaseZ = new((byte)'z');
    private static readonly Vector<byte> VectorAsciiCaseBit = new(0x20);

    private readonly List<byte[]> _chunks;
    private readonly List<long> _lineStarts;
    private readonly Encoding _encoding;
    private readonly Func<long, bool>? _canAllocate;

    private LogFileDocument(
        string filePath,
        long fileSize,
        LogTextEncoding encodingKind,
        Encoding encoding,
        List<byte[]> chunks,
        List<long> lineStarts,
        Func<long, bool>? canAllocate)
    {
        FilePath = filePath;
        FileSize = fileSize;
        EncodingKind = encodingKind;
        _encoding = encoding;
        _chunks = chunks;
        _lineStarts = lineStarts;
        _canAllocate = canAllocate;
    }

    public string FilePath { get; }

    public long FileSize { get; private set; }

    public LogTextEncoding EncodingKind { get; }

    public long LineCount => _lineStarts.Count;

    public long MemoryUsage => FileSize + (long)_lineStarts.Count * sizeof(long);

    public Task<LogPage> ReadPageAsync(long startLineNumber, int maxLines, CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        return Task.FromResult(ReadLinesFromLine(startLineNumber, maxLines));
    }

    public Task<AppendResult> RefreshAsync() => Task.Run(AppendNewContent);

    public readonly record struct AppendResult(
        long OldFileSize,
        long NewFileSize,
        long OldLineCount,
        long NewLineCount,
        bool IsTruncated)
    {
        public bool HasNewContent => NewFileSize > OldFileSize;
    }

    public static LogFileDocument Open(string filePath, LogTextEncoding? encodingOverride)
    {
        return Open(filePath, encodingOverride, progress: null);
    }

    internal static LogFileDocument Open(
        string filePath,
        LogTextEncoding? encodingOverride,
        IProgress<(long BytesRead, long TotalBytes)>? progress,
        CancellationToken cancellationToken = default)
    {
        cancellationToken.ThrowIfCancellationRequested();
        if (!File.Exists(filePath))
        {
            throw new FileNotFoundException("File does not exist.", filePath);
        }

        var fileInfo = new FileInfo(filePath);
        if (fileInfo.Length > CurrentOpenLimit)
        {
            throw new InvalidOperationException("The log file exceeds the available memory limit.");
        }

        using var stream = OpenReadStream(filePath);
        return OpenFromStream(filePath, stream, fileInfo.Length, encodingOverride ?? LogTextEncoding.Utf8, cancellationToken, progress);
    }

    internal static LogFileDocument OpenFromStream(string path, FileStream stream, long size, LogTextEncoding encoding,
        CancellationToken token, IProgress<(long BytesRead, long TotalBytes)>? progress = null, Func<long, bool>? canAllocate = null)
    {
        token.ThrowIfCancellationRequested();
        Encoding.RegisterProvider(CodePagesEncodingProvider.Instance);
        var textEncoding = GetEncoding(encoding);
        var chunks = LoadFileIntoMemory(stream, size, out var lineStarts, progress, token, canAllocate);
        return new LogFileDocument(path, size, encoding, textEncoding, chunks, lineStarts, canAllocate);
    }

    private static FileStream OpenReadStream(string path) =>
        new(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete, 1024 * 1024, FileOptions.SequentialScan);

    private static long CalculateMaxFileSize()
    {
        return (long)(GetAvailablePhysicalMemory() * AvailableMemoryUsageRatio);
    }

    public static long GetAvailablePhysicalMemory()
    {
        const long fallback = 2L * 1024L * 1024L * 1024L;

        if (OperatingSystem.IsWindows())
        {
            try
            {
                var status = new MemoryStatusEx { dwLength = (uint)Marshal.SizeOf<MemoryStatusEx>() };
                if (GlobalMemoryStatusEx(ref status) && status.ullAvailPhys > 0)
                {
                    return (long)status.ullAvailPhys;
                }
            }
            catch (DllNotFoundException)
            {
            }
            catch (EntryPointNotFoundException)
            {
            }
        }

        var available = GC.GetGCMemoryInfo().TotalAvailableMemoryBytes;
        return available > 0 ? available : fallback;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct MemoryStatusEx
    {
        public uint dwLength;
        public uint dwMemoryLoad;
        public ulong ullTotalPhys;
        public ulong ullAvailPhys;
        public ulong ullTotalPageFile;
        public ulong ullAvailPageFile;
        public ulong ullTotalVirtual;
        public ulong ullAvailVirtual;
        public ulong ullAvailExtendedVirtual;
    }

    [DllImport("kernel32.dll", SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    private static extern bool GlobalMemoryStatusEx(ref MemoryStatusEx lpBuffer);

    public LogPage ReadLines(long startOffset, long startLineNumber, int maxLines)
    {
        return ReadLinesFromLine(GetLineNumberForOffset(startOffset), maxLines);
    }

    public LogPage ReadLinesFromLine(long startLineNumber, int maxLines)
    {
        if (maxLines <= 0)
        {
            throw new ArgumentOutOfRangeException(nameof(maxLines));
        }

        if (FileSize == 0 || _lineStarts.Count == 0)
        {
            return new LogPage(Array.Empty<LogLine>(), 0, 0);
        }

        var startIndex = (int)Math.Clamp(startLineNumber - 1, 0, _lineStarts.Count - 1);
        var count = Math.Min(maxLines, _lineStarts.Count - startIndex);
        var lines = new List<LogLine>(count);

        for (var i = 0; i < count; i++)
        {
            var lineIndex = startIndex + i;
            var start = _lineStarts[lineIndex];
            var next = GetLineEndOffset(lineIndex);
            lines.Add(new LogLine(lineIndex + 1L, DecodeLine(start, next), start, next));
        }

        var nextIndex = startIndex + count;
        var nextOffset = nextIndex < _lineStarts.Count ? _lineStarts[nextIndex] : FileSize;
        return new LogPage(lines, _lineStarts[startIndex], nextOffset);
    }

    internal string GetLineText(long lineNumber)
    {
        if (_lineStarts.Count == 0)
        {
            return string.Empty;
        }

        var lineIndex = (int)Math.Clamp(lineNumber - 1, 0, _lineStarts.Count - 1);
        return DecodeLine(_lineStarts[lineIndex], GetLineEndOffset(lineIndex));
    }

    internal LogLine ReadBoundedLine(long lineNumber, int maxBytes)
    {
        var lineIndex = (int)(lineNumber - 1);
        var start = _lineStarts[lineIndex];
        var end = GetLineEndOffset(lineIndex);
        var clipped = end - start > maxBytes;
        var text = clipped ? DecodeLine(start, start + maxBytes, trimEnding: false) + " … [truncated]" : DecodeLine(start, end);
        return new LogLine(lineNumber, text, start, end);
    }

    internal LineTextMatcher CreateLineTextMatcher(string pattern, bool caseSensitive)
    {
        return new LineTextMatcher(_encoding, pattern, caseSensitive);
    }

    internal bool SupportsAdvancedByteSearch(string term, bool caseSensitive)
    {
        return CreatePlainSearchPlan(term, caseSensitive).Mode != PlainSearchMode.Decode;
    }

    internal readonly struct LineTextMatcher
    {
        private readonly string _pattern;
        private readonly PlainSearchPlan _plan;

        internal LineTextMatcher(Encoding encoding, string pattern, bool caseSensitive)
        {
            _pattern = pattern;
            _plan = string.IsNullOrEmpty(pattern)
                ? new PlainSearchPlan(PlainSearchMode.Decode, Array.Empty<byte>(), null, true, caseSensitive)
                : CreatePlainSearchPlan(encoding, encoding.CodePage == 936, pattern, caseSensitive);
        }

        internal bool Matches(LogFileDocument document, long lineNumber)
        {
            if (_pattern.Length == 0 || document._lineStarts.Count == 0 || lineNumber < 1 || lineNumber > document._lineStarts.Count)
            {
                return false;
            }

            var lineIndex = (int)(lineNumber - 1);
            var start = document._lineStarts[lineIndex];
            var next = document.GetLineEndOffset(lineIndex);
            if (next > start && document.GetByte(next - 1) == (byte)'\n')
            {
                next--;
            }

            if (next > start && document.GetByte(next - 1) == (byte)'\r')
            {
                next--;
            }

            if (start == 0 && next - start >= 3 &&
                document.GetByte(0) == 0xEF && document.GetByte(1) == 0xBB && document.GetByte(2) == 0xBF)
            {
                start = 3;
            }

            return _plan.Mode switch
            {
                PlainSearchMode.ExactBytes => document.ContainsBytes(start, next, _plan.PatternBytes),
                PlainSearchMode.AsciiIgnoreCaseBytes => document.ContainsBytesAsciiIgnoreCase(start, next, _plan.PatternBytes),
                PlainSearchMode.AnchorCandidate => (_plan.ScanCaseSensitive
                        ? document.ContainsBytes(start, next, _plan.ScanBytes)
                        : document.ContainsBytesAsciiIgnoreCase(start, next, _plan.ScanBytes)) &&
                    document.DecodeLine(start, next).Contains(_pattern, _plan.Comparison),
                _ => document.DecodeLine(start, next).Contains(_pattern, _plan.Comparison),
            };
        }
    }

    public long GetOffsetForLine(long lineNumber)
    {
        if (_lineStarts.Count == 0)
        {
            return 0;
        }

        var index = (int)Math.Clamp(lineNumber - 1, 0, _lineStarts.Count - 1);
        return _lineStarts[index];
    }

    public long GetLineNumberForOffset(long offset)
    {
        return GetLineIndexForOffset(offset) + 1L;
    }

    public AppendResult AppendNewContent()
    {
        if (!File.Exists(FilePath))
        {
            throw new FileNotFoundException("File does not exist.", FilePath);
        }

        var fileInfo = new FileInfo(FilePath);
        var oldFileSize = FileSize;
        var oldLineCount = LineCount;
        var newFileSize = fileInfo.Length;

        if (newFileSize < oldFileSize)
        {
            return new AppendResult(oldFileSize, newFileSize, oldLineCount, oldLineCount, IsTruncated: true);
        }

        if (newFileSize == oldFileSize)
        {
            return new AppendResult(oldFileSize, newFileSize, oldLineCount, oldLineCount, IsTruncated: false);
        }

        if (newFileSize > MaxFileSize)
        {
            throw new InvalidOperationException("The log file exceeds the available memory limit.");
        }

        using var stream = OpenReadStream(FilePath);
        return AppendFromStream(stream, newFileSize, CancellationToken.None);
    }

    internal AppendResult AppendFromStream(FileStream stream, long newFileSize, CancellationToken token)
    {
        var oldFileSize = FileSize;
        var oldLineCount = _lineStarts.Count;
        var oldChunkCount = _chunks.Count;
        var oldLastChunk = oldChunkCount == 0 ? null : _chunks[^1];
        RequireMemory(_canAllocate, newFileSize - oldFileSize);
        try
        {
            AppendFileRange(stream, oldFileSize, newFileSize, token);
        }
        catch
        {
            _lineStarts.RemoveRange(oldLineCount, _lineStarts.Count - oldLineCount);
            _chunks.RemoveRange(oldChunkCount, _chunks.Count - oldChunkCount);
            if (oldLastChunk is not null) _chunks[^1] = oldLastChunk;
            throw;
        }
        return new AppendResult(oldFileSize, newFileSize, oldLineCount, LineCount, IsTruncated: false);
    }

    private int GetLineIndexForOffset(long offset)
    {
        if (_lineStarts.Count == 0)
        {
            return 0;
        }

        var clampedOffset = Math.Clamp(offset, 0, FileSize);
        var index = _lineStarts.BinarySearch(clampedOffset);
        if (index >= 0)
        {
            return index;
        }

        return Math.Max(0, ~index - 1);
    }

    private void AppendFileRange(FileStream stream, long oldFileSize, long newFileSize, CancellationToken token)
    {
        if (oldFileSize == 0)
        {
            AddLineStart(_lineStarts, 0, _canAllocate);
        }
        else if (GetByte(oldFileSize - 1) == (byte)'\n' &&
                 (_lineStarts.Count == 0 || _lineStarts[^1] != oldFileSize))
        {
            AddLineStart(_lineStarts, oldFileSize, _canAllocate);
        }

        stream.Seek(oldFileSize, SeekOrigin.Begin);

        var position = oldFileSize;
        while (position < newFileSize)
        {
            token.ThrowIfCancellationRequested();
            var chunkIndex = (int)(position >> ChunkBits);
            var chunkOffset = (int)(position & ChunkMask);
            var readLength = (int)Math.Min(ChunkSize - chunkOffset, newFileSize - position);

            EnsureChunkCapacity(chunkIndex, chunkOffset + readLength);
            var chunk = _chunks[chunkIndex];
            ReadExactly(stream, chunk, chunkOffset, readLength);
            IndexNewLines(chunk, chunkOffset, readLength, position, newFileSize, token);

            position += readLength;
        }

        token.ThrowIfCancellationRequested();
        FileSize = newFileSize;
    }

    private void EnsureChunkCapacity(int chunkIndex, int requiredCapacity)
    {
        while (_chunks.Count <= chunkIndex)
        {
            _chunks.Add(Array.Empty<byte>());
        }

        var chunk = _chunks[chunkIndex];
        if (chunk.Length >= requiredCapacity)
        {
            return;
        }

        var newCapacity = GrowChunkCapacity(chunk.Length, requiredCapacity);
        RequireMemory(_canAllocate, newCapacity);
        Array.Resize(ref chunk, newCapacity);
        _chunks[chunkIndex] = chunk;
    }

    private static int GrowChunkCapacity(int currentCapacity, int requiredCapacity)
    {
        var capacity = currentCapacity <= 0 ? Math.Min(ChunkSize, Math.Max(requiredCapacity, 1024 * 1024)) : currentCapacity;
        while (capacity < requiredCapacity)
        {
            capacity = Math.Min(ChunkSize, capacity * 2);
        }

        return capacity;
    }

    private void IndexNewLines(byte[] chunk, int chunkOffset, int count, long absoluteOffset, long newFileSize, CancellationToken token)
    {
        var searchStart = chunkOffset;
        var searchEnd = chunkOffset + count;
        while (searchStart < searchEnd)
        {
            if ((_lineStarts.Count & 0xFFFF) == 0) token.ThrowIfCancellationRequested();
            var index = Array.IndexOf(chunk, (byte)'\n', searchStart, searchEnd - searchStart);
            if (index < 0)
            {
                break;
            }

            var nextOffset = absoluteOffset + index - chunkOffset + 1;
            if (nextOffset < newFileSize)
            {
                AddLineStart(_lineStarts, nextOffset, _canAllocate);
            }

            searchStart = index + 1;
        }
    }

    public Task<LogSearchSummary> SearchAsync(
        string pattern,
        bool useRegex,
        bool caseSensitive,
        Action<IReadOnlyList<LogSearchResult>> onBatch,
        IProgress<LogSearchProgress>? progress,
        CancellationToken cancellationToken)
    {
        if (string.IsNullOrWhiteSpace(pattern))
        {
            throw new ArgumentException("Search pattern cannot be empty.", nameof(pattern));
        }

        Regex? regex = null;
        PlainSearchPlan? plan = null;
        List<(byte[] ScanBytes, bool ScanCaseSensitive)>? regexAnchors = null;

        if (useRegex)
        {
            var options = RegexOptions.CultureInvariant;
            if (!caseSensitive)
            {
                options |= RegexOptions.IgnoreCase;
            }

            regex = new Regex(pattern, options, RegexTimeout);
            regexAnchors = CreateRegexPreFilter(pattern, caseSensitive);
        }
        else
        {
            plan = CreatePlainSearchPlan(pattern, caseSensitive);
        }

        return Task.Run(() =>
        {
            if (FileSize == 0)
            {
                progress?.Report(new LogSearchProgress(0, FileSize, 0));
                return new LogSearchSummary(0);
            }

            if (regex is null && plan.HasValue)
            {
                var plainPlan = plan.Value;
                switch (plainPlan.Mode)
                {
                    case PlainSearchMode.ExactBytes:
                        return SearchPlainBytes(plainPlan.PatternBytes, true, onBatch, progress, cancellationToken);
                    case PlainSearchMode.AsciiIgnoreCaseBytes:
                        return SearchPlainBytes(plainPlan.PatternBytes, false, onBatch, progress, cancellationToken);
                    case PlainSearchMode.AnchorCandidate:
                        return SearchCandidateLines(
                            new List<(byte[] ScanBytes, bool ScanCaseSensitive)> { (plainPlan.ScanBytes, plainPlan.ScanCaseSensitive) },
                            text => text.Contains(pattern, plainPlan.Comparison),
                            onBatch,
                            progress,
                            cancellationToken);
                }
            }
            else if (regex is not null && regexAnchors is not null)
            {
                var expression = regex;
                return SearchCandidateLines(
                    regexAnchors,
                    text => expression.IsMatch(text),
                    onBatch,
                    progress,
                    cancellationToken);
            }

            var batch = new List<LogSearchResult>(SearchBatchSize);
            var matchCount = 0L;
            var lastProgressAt = 0L;

            for (var lineIndex = 0; lineIndex < _lineStarts.Count; lineIndex++)
            {
                cancellationToken.ThrowIfCancellationRequested();

                var start = _lineStarts[lineIndex];
                var next = GetLineEndOffset(lineIndex);
                var match = IsSearchMatch(start, next, pattern, regex, plan, regexAnchors);

                if (match)
                {
                    matchCount++;
                    batch.Add(new LogSearchResult(lineIndex + 1L, start, this));

                    if (batch.Count >= SearchBatchSize)
                    {
                        onBatch(batch.ToArray());
                        batch.Clear();
                    }
                }

                if (next - lastProgressAt >= ProgressBytes || next >= FileSize)
                {
                    progress?.Report(new LogSearchProgress(next, FileSize, matchCount));
                    lastProgressAt = next;
                }
            }

            if (batch.Count > 0)
            {
                onBatch(batch.ToArray());
            }

            progress?.Report(new LogSearchProgress(FileSize, FileSize, matchCount));
            return new LogSearchSummary(matchCount);
        }, cancellationToken);
    }

    public Task<LogSearchSummary> SearchLinesAsync(
        long firstLineNumber,
        string pattern,
        bool useRegex,
        bool caseSensitive,
        Action<IReadOnlyList<LogSearchResult>> onBatch,
        CancellationToken cancellationToken)
    {
        return SearchLinesAsync(
            firstLineNumber,
            lastLineNumber: null,
            pattern,
            useRegex,
            caseSensitive,
            onBatch,
            cancellationToken);
    }

    public Task<LogSearchSummary> SearchLinesAsync(
        long firstLineNumber,
        long? lastLineNumber,
        string pattern,
        bool useRegex,
        bool caseSensitive,
        Action<IReadOnlyList<LogSearchResult>> onBatch,
        CancellationToken cancellationToken)
    {
        if (string.IsNullOrWhiteSpace(pattern))
        {
            throw new ArgumentException("Search pattern cannot be empty.", nameof(pattern));
        }

        Regex? regex = null;
        PlainSearchPlan? plan = null;
        List<(byte[] ScanBytes, bool ScanCaseSensitive)>? regexAnchors = null;

        if (useRegex)
        {
            var options = RegexOptions.CultureInvariant;
            if (!caseSensitive)
            {
                options |= RegexOptions.IgnoreCase;
            }

            regex = new Regex(pattern, options, RegexTimeout);
            regexAnchors = CreateRegexPreFilter(pattern, caseSensitive);
        }
        else
        {
            plan = CreatePlainSearchPlan(pattern, caseSensitive);
        }

        return Task.Run(
            () => SearchLineRange(
                firstLineNumber,
                lastLineNumber,
                pattern,
                regex,
                plan,
                regexAnchors,
                onBatch,
                cancellationToken),
            cancellationToken);
    }

    public Task<LogSearchSummary> AdvancedSearchAsync(
        IReadOnlyList<string> includeTerms,
        IReadOnlyList<string> excludeTerms,
        bool caseSensitive,
        Action<IReadOnlyList<LogSearchResult>> onBatch,
        IProgress<LogSearchProgress>? progress,
        CancellationToken cancellationToken)
    {
        var includes = BuildAdvancedPatterns(includeTerms, caseSensitive);
        var excludes = BuildAdvancedPatterns(excludeTerms, caseSensitive);

        if (includes.Length == 0 && excludes.Length == 0)
        {
            throw new ArgumentException("Advanced search requires at least one keyword.", nameof(includeTerms));
        }

        return Task.Run(() =>
        {
            if (FileSize == 0 || _lineStarts.Count == 0)
            {
                progress?.Report(new LogSearchProgress(FileSize, FileSize, 0));
                return new LogSearchSummary(0);
            }

            return RunAdvancedSearch(includes, excludes, onBatch, progress, cancellationToken);
        }, cancellationToken);
    }

    public Task<LogSearchSummary> AdvancedSearchLinesAsync(
        long firstLineNumber,
        IReadOnlyList<string> includeTerms,
        IReadOnlyList<string> excludeTerms,
        bool caseSensitive,
        Action<IReadOnlyList<LogSearchResult>> onBatch,
        CancellationToken cancellationToken)
    {
        return AdvancedSearchLinesAsync(
            firstLineNumber,
            lastLineNumber: null,
            includeTerms,
            excludeTerms,
            caseSensitive,
            onBatch,
            cancellationToken);
    }

    public Task<LogSearchSummary> AdvancedSearchLinesAsync(
        long firstLineNumber,
        long? lastLineNumber,
        IReadOnlyList<string> includeTerms,
        IReadOnlyList<string> excludeTerms,
        bool caseSensitive,
        Action<IReadOnlyList<LogSearchResult>> onBatch,
        CancellationToken cancellationToken)
    {
        var includes = BuildAdvancedPatterns(includeTerms, caseSensitive);
        var excludes = BuildAdvancedPatterns(excludeTerms, caseSensitive);

        if (includes.Length == 0 && excludes.Length == 0)
        {
            throw new ArgumentException("Advanced search requires at least one keyword.", nameof(includeTerms));
        }

        return Task.Run(
            () => SearchAdvancedLineRange(firstLineNumber, lastLineNumber, includes, excludes, onBatch, cancellationToken),
            cancellationToken);
    }

    private LogSearchSummary RunAdvancedSearch(
        AdvancedPattern[] includes,
        AdvancedPattern[] excludes,
        Action<IReadOnlyList<LogSearchResult>> onBatch,
        IProgress<LogSearchProgress>? progress,
        CancellationToken cancellationToken)
    {
        var lineCount = _lineStarts.Count;
        var includeCandidates = CreateAdvancedCandidateArrays(includes, lineCount);
        var excludeCandidates = CreateAdvancedCandidateArrays(excludes, lineCount);
        var verifyPatternCount = 0;
        foreach (var candidates in includeCandidates)
        {
            if (candidates is not null)
            {
                verifyPatternCount++;
            }
        }

        foreach (var candidates in excludeCandidates)
        {
            if (candidates is not null)
            {
                verifyPatternCount++;
            }
        }
        RequireMemory(_canAllocate, (2L + verifyPatternCount) * lineCount);
        var includeHit = new byte[lineCount];
        var excludeHit = new byte[lineCount];
        var scannedBytes = 0L;

        var parallelOptions = new ParallelOptions
        {
            CancellationToken = cancellationToken,
            MaxDegreeOfParallelism = Math.Max(1, Math.Min(Environment.ProcessorCount, _chunks.Count))
        };

        Parallel.For(0, _chunks.Count, parallelOptions, chunkIndex =>
        {
            var chunkLength = GetChunkDataLength(chunkIndex);
            ScanChunkAdvanced(chunkIndex, chunkLength, includes, excludes, includeHit, excludeHit, includeCandidates, excludeCandidates, cancellationToken);

            var done = Interlocked.Add(ref scannedBytes, chunkLength);
            progress?.Report(new LogSearchProgress(done, FileSize, 0));
        });

        cancellationToken.ThrowIfCancellationRequested();
        VerifyAdvancedCandidates(includes, includeCandidates, includeHit, cancellationToken);
        VerifyAdvancedCandidates(excludes, excludeCandidates, excludeHit, cancellationToken);

        var hasIncludes = includes.Length > 0;
        var batch = new List<LogSearchResult>(SearchBatchSize);
        var matchCount = 0L;

        for (var lineIndex = 0; lineIndex < lineCount; lineIndex++)
        {
            if ((lineIndex & 0xFFFF) == 0)
            {
                cancellationToken.ThrowIfCancellationRequested();
            }

            if (hasIncludes && includeHit[lineIndex] == 0)
            {
                continue;
            }

            if (excludeHit[lineIndex] != 0)
            {
                continue;
            }

            matchCount++;
            batch.Add(new LogSearchResult(lineIndex + 1L, _lineStarts[lineIndex], this));

            if (batch.Count >= SearchBatchSize)
            {
                onBatch(batch.ToArray());
                batch.Clear();
            }
        }

        if (batch.Count > 0)
        {
            onBatch(batch.ToArray());
        }

        progress?.Report(new LogSearchProgress(FileSize, FileSize, matchCount));
        return new LogSearchSummary(matchCount);
    }

    private LogSearchSummary SearchLineRange(
        long firstLineNumber,
        long? lastLineNumber,
        string pattern,
        Regex? regex,
        PlainSearchPlan? plan,
        List<(byte[] ScanBytes, bool ScanCaseSensitive)>? regexAnchors,
        Action<IReadOnlyList<LogSearchResult>> onBatch,
        CancellationToken cancellationToken)
    {
        if (FileSize == 0 || _lineStarts.Count == 0)
        {
            return new LogSearchSummary(0);
        }

        var firstIndex = (int)Math.Clamp(firstLineNumber - 1, 0, _lineStarts.Count);
        if (firstIndex >= _lineStarts.Count)
        {
            return new LogSearchSummary(0);
        }

        var batch = new List<LogSearchResult>(SearchBatchSize);
        var matchCount = 0L;

        var lastIndexExclusive = lastLineNumber.HasValue
            ? (int)Math.Clamp(lastLineNumber.Value, firstIndex, _lineStarts.Count)
            : _lineStarts.Count;

        for (var lineIndex = firstIndex; lineIndex < lastIndexExclusive; lineIndex++)
        {
            cancellationToken.ThrowIfCancellationRequested();

            var start = _lineStarts[lineIndex];
            var next = GetLineEndOffset(lineIndex);
            if (!IsSearchMatch(start, next, pattern, regex, plan, regexAnchors))
            {
                continue;
            }

            matchCount++;
            batch.Add(new LogSearchResult(lineIndex + 1L, start, this));
            if (batch.Count >= SearchBatchSize)
            {
                onBatch(batch.ToArray());
                batch.Clear();
            }
        }

        if (batch.Count > 0)
        {
            onBatch(batch.ToArray());
        }

        return new LogSearchSummary(matchCount);
    }

    private LogSearchSummary SearchAdvancedLineRange(
        long firstLineNumber,
        long? lastLineNumber,
        AdvancedPattern[] includes,
        AdvancedPattern[] excludes,
        Action<IReadOnlyList<LogSearchResult>> onBatch,
        CancellationToken cancellationToken)
    {
        if (FileSize == 0 || _lineStarts.Count == 0)
        {
            return new LogSearchSummary(0);
        }

        var firstIndex = (int)Math.Clamp(firstLineNumber - 1, 0, _lineStarts.Count);
        if (firstIndex >= _lineStarts.Count)
        {
            return new LogSearchSummary(0);
        }

        var batch = new List<LogSearchResult>(SearchBatchSize);
        var matchCount = 0L;

        var lastIndexExclusive = lastLineNumber.HasValue
            ? (int)Math.Clamp(lastLineNumber.Value, firstIndex, _lineStarts.Count)
            : _lineStarts.Count;

        for (var lineIndex = firstIndex; lineIndex < lastIndexExclusive; lineIndex++)
        {
            cancellationToken.ThrowIfCancellationRequested();

            var start = _lineStarts[lineIndex];
            var next = GetLineEndOffset(lineIndex);
            if (!IsAdvancedSearchMatch(start, next, includes, excludes))
            {
                continue;
            }

            matchCount++;
            batch.Add(new LogSearchResult(lineIndex + 1L, start, this));
            if (batch.Count >= SearchBatchSize)
            {
                onBatch(batch.ToArray());
                batch.Clear();
            }
        }

        if (batch.Count > 0)
        {
            onBatch(batch.ToArray());
        }

        return new LogSearchSummary(matchCount);
    }

    private bool IsAdvancedSearchMatch(
        long start,
        long next,
        AdvancedPattern[] includes,
        AdvancedPattern[] excludes)
    {
        var hasInclude = includes.Length == 0;
        foreach (var include in includes)
        {
            if (ContainsAdvancedPattern(start, next, include))
            {
                hasInclude = true;
                break;
            }
        }

        if (!hasInclude)
        {
            return false;
        }

        foreach (var exclude in excludes)
        {
            if (ContainsAdvancedPattern(start, next, exclude))
            {
                return false;
            }
        }

        return true;
    }

    private bool ContainsAdvancedPattern(long start, long next, AdvancedPattern pattern)
    {
        return pattern.Mode switch
        {
            PlainSearchMode.ExactBytes => ContainsBytes(start, next, pattern.Bytes),
            PlainSearchMode.AsciiIgnoreCaseBytes => ContainsBytesAsciiIgnoreCase(start, next, pattern.Bytes),
            PlainSearchMode.AnchorCandidate => (pattern.ScanCaseSensitive
                    ? ContainsBytes(start, next, pattern.Bytes)
                    : ContainsBytesAsciiIgnoreCase(start, next, pattern.Bytes)) &&
                DecodeLine(start, next).Contains(pattern.Term, pattern.Comparison),
            _ => DecodeLine(start, next).Contains(pattern.Term, pattern.Comparison),
        };
    }

    private static byte[]?[] CreateAdvancedCandidateArrays(AdvancedPattern[] patterns, int lineCount)
    {
        var candidates = new byte[]?[patterns.Length];
        for (var i = 0; i < patterns.Length; i++)
        {
            if (patterns[i].NeedsVerification)
            {
                candidates[i] = new byte[lineCount];
            }
        }

        return candidates;
    }

    private void VerifyAdvancedCandidates(
        AdvancedPattern[] patterns,
        byte[]?[] candidates,
        byte[] hit,
        CancellationToken cancellationToken)
    {
        for (var p = 0; p < patterns.Length; p++)
        {
            var pattern = patterns[p];
            if (pattern.Mode == PlainSearchMode.Decode)
            {
                for (var lineIndex = 0; lineIndex < _lineStarts.Count; lineIndex++)
                {
                    if ((lineIndex & 0xFFFF) == 0)
                    {
                        cancellationToken.ThrowIfCancellationRequested();
                    }

                    if (DecodeLine(_lineStarts[lineIndex], GetLineEndOffset(lineIndex)).Contains(pattern.Term, pattern.Comparison))
                    {
                        hit[lineIndex] = 1;
                    }
                }
            }
            else if (pattern.Mode == PlainSearchMode.AnchorCandidate)
            {
                var candidate = candidates[p];
                if (candidate is null)
                {
                    continue;
                }

                for (var lineIndex = 0; lineIndex < _lineStarts.Count; lineIndex++)
                {
                    if (candidate[lineIndex] == 0)
                    {
                        continue;
                    }

                    if ((lineIndex & 0xFFFF) == 0)
                    {
                        cancellationToken.ThrowIfCancellationRequested();
                    }

                    if (DecodeLine(_lineStarts[lineIndex], GetLineEndOffset(lineIndex)).Contains(pattern.Term, pattern.Comparison))
                    {
                        hit[lineIndex] = 1;
                    }
                }
            }
        }
    }

    private void ScanChunkAdvanced(
        int chunkIndex,
        int chunkLength,
        AdvancedPattern[] includes,
        AdvancedPattern[] excludes,
        byte[] includeHit,
        byte[] excludeHit,
        byte[]?[] includeCandidates,
        byte[]?[] excludeCandidates,
        CancellationToken cancellationToken)
    {
        var chunk = _chunks[chunkIndex];
        var chunkBaseOffset = (long)chunkIndex << ChunkBits;
        var startLineIndex = GetLineIndexForOffset(chunkBaseOffset);

        var includeLine = new int[includes.Length];
        var excludeLine = new int[excludes.Length];
        Array.Fill(includeLine, startLineIndex);
        Array.Fill(excludeLine, startLineIndex);

        for (var subStart = 0; subStart < chunkLength; subStart += AdvancedSubBlockSize)
        {
            cancellationToken.ThrowIfCancellationRequested();

            var subEnd = Math.Min(subStart + AdvancedSubBlockSize, chunkLength);

            for (var p = 0; p < includes.Length; p++)
            {
                ScanWindowForPattern(chunk, chunkLength, chunkBaseOffset, includes[p], subStart, subEnd, ref includeLine[p], includeCandidates[p] ?? includeHit);
            }

            for (var p = 0; p < excludes.Length; p++)
            {
                ScanWindowForPattern(chunk, chunkLength, chunkBaseOffset, excludes[p], subStart, subEnd, ref excludeLine[p], excludeCandidates[p] ?? excludeHit);
            }
        }

        for (var p = 0; p < includes.Length; p++)
        {
            ScanChunkTailForPattern(chunkIndex, chunkLength, includes[p], ref includeLine[p], includeCandidates[p] ?? includeHit);
        }

        for (var p = 0; p < excludes.Length; p++)
        {
            ScanChunkTailForPattern(chunkIndex, chunkLength, excludes[p], ref excludeLine[p], excludeCandidates[p] ?? excludeHit);
        }
    }

    private void ScanWindowForPattern(
        byte[] chunk,
        int chunkLength,
        long chunkBaseOffset,
        AdvancedPattern pattern,
        int windowStart,
        int windowEnd,
        ref int currentLineIndex,
        byte[] hit)
    {
        var bytes = pattern.Bytes;
        if (bytes.Length == 0)
        {
            return;
        }

        var maxStartInChunk = chunkLength - bytes.Length;
        var startLimit = Math.Min(windowEnd - 1, maxStartInChunk);
        if (startLimit < windowStart)
        {
            return;
        }

        if (pattern.UseExactMatch)
        {
            var spanEnd = Math.Min(chunkLength, startLimit + bytes.Length);
            var searchOffset = windowStart;

            while (searchOffset <= startLimit)
            {
                var spanLength = spanEnd - searchOffset;
                if (spanLength < bytes.Length)
                {
                    break;
                }

                var relativeIndex = chunk.AsSpan(searchOffset, spanLength).IndexOf(bytes);
                if (relativeIndex < 0)
                {
                    break;
                }

                var localOffset = searchOffset + relativeIndex;
                AdvanceLineIndex(ref currentLineIndex, chunkBaseOffset + localOffset);
                hit[currentLineIndex] = 1;
                searchOffset = GetNextSearchOffset(chunkBaseOffset, chunkLength, localOffset, currentLineIndex);
            }

            return;
        }

        var anchor = pattern.Anchor;
        var maxAnchorOffset = startLimit + anchor.PatternOffset;
        var anchorSearchOffset = windowStart + anchor.PatternOffset;

        while (anchorSearchOffset <= maxAnchorOffset)
        {
            var relativeIndex = IndexOfAsciiIgnoreCase(
                chunk.AsSpan(anchorSearchOffset, maxAnchorOffset - anchorSearchOffset + 1),
                anchor.NormalizedValue);
            if (relativeIndex < 0)
            {
                break;
            }

            var anchorOffset = anchorSearchOffset + relativeIndex;
            var localOffset = anchorOffset - anchor.PatternOffset;
            if (AsciiBytesMatchAt(chunk.AsSpan(localOffset, bytes.Length), bytes))
            {
                AdvanceLineIndex(ref currentLineIndex, chunkBaseOffset + localOffset);
                hit[currentLineIndex] = 1;
                anchorSearchOffset = GetNextSearchOffset(chunkBaseOffset, chunkLength, localOffset, currentLineIndex) + anchor.PatternOffset;
            }
            else
            {
                anchorSearchOffset = anchorOffset + 1;
            }
        }
    }

    private void ScanChunkTailForPattern(
        int chunkIndex,
        int chunkLength,
        AdvancedPattern pattern,
        ref int currentLineIndex,
        byte[] hit)
    {
        var chunk = _chunks[chunkIndex];
        var chunkBaseOffset = (long)chunkIndex << ChunkBits;
        var bytes = pattern.Bytes;
        if (bytes.Length == 0)
        {
            return;
        }

        var tailStart = Math.Max(0, chunkLength - bytes.Length + 1);

        for (var localOffset = tailStart; localOffset < chunkLength; localOffset++)
        {
            var absoluteOffset = chunkBaseOffset + localOffset;
            if (absoluteOffset + bytes.Length > FileSize)
            {
                break;
            }

            if (!BytesMatchAt(absoluteOffset, bytes, pattern.UseExactMatch))
            {
                continue;
            }

            AdvanceLineIndex(ref currentLineIndex, absoluteOffset);
            hit[currentLineIndex] = 1;
        }
    }

    private void AdvanceLineIndex(ref int currentLineIndex, long absoluteOffset)
    {
        while (currentLineIndex + 1 < _lineStarts.Count && _lineStarts[currentLineIndex + 1] <= absoluteOffset)
        {
            currentLineIndex++;
        }
    }

    private AdvancedPattern[] BuildAdvancedPatterns(IReadOnlyList<string>? terms, bool caseSensitive)
    {
        if (terms is null || terms.Count == 0)
        {
            return Array.Empty<AdvancedPattern>();
        }

        var patterns = new List<AdvancedPattern>(terms.Count);
        foreach (var term in terms)
        {
            if (string.IsNullOrEmpty(term))
            {
                continue;
            }

            patterns.Add(new AdvancedPattern(term, CreatePlainSearchPlan(term, caseSensitive)));
        }

        return patterns.ToArray();
    }

    private readonly struct AdvancedPattern
    {
        public AdvancedPattern(string term, PlainSearchPlan plan)
        {
            Term = term;
            Mode = plan.Mode;
            Comparison = plan.Comparison;
            ScanCaseSensitive = plan.ScanCaseSensitive;
            Bytes = plan.Mode switch
            {
                PlainSearchMode.ExactBytes => plan.PatternBytes,
                PlainSearchMode.AsciiIgnoreCaseBytes => NormalizeAsciiPattern(plan.PatternBytes),
                PlainSearchMode.AnchorCandidate => plan.ScanBytes,
                _ => Array.Empty<byte>(),
            };
            UseExactMatch = plan.Mode == PlainSearchMode.ExactBytes ||
                (plan.Mode == PlainSearchMode.AnchorCandidate && plan.ScanCaseSensitive);
            Anchor = !UseExactMatch && Bytes.Length > 0 ? CreateAsciiSearchAnchors(Bytes)[0] : default;
        }

        public string Term { get; }

        public PlainSearchMode Mode { get; }

        public StringComparison Comparison { get; }

        public bool ScanCaseSensitive { get; }

        public byte[] Bytes { get; }

        public AsciiSearchAnchor Anchor { get; }

        public bool UseExactMatch { get; }

        public bool NeedsVerification => Mode is PlainSearchMode.AnchorCandidate or PlainSearchMode.Decode;
    }

    private LogSearchSummary SearchCandidateLines(
        IReadOnlyList<(byte[] ScanBytes, bool ScanCaseSensitive)> anchors,
        Func<string, bool> verify,
        Action<IReadOnlyList<LogSearchResult>> onBatch,
        IProgress<LogSearchProgress>? progress,
        CancellationToken cancellationToken)
    {
        if (anchors.Count == 1)
        {
            var anchor = anchors[0];
            var batch = new List<LogSearchResult>(SearchBatchSize);
            var matchCount = 0L;

            void Collect(IReadOnlyList<LogSearchResult> candidates)
            {
                foreach (var candidate in candidates)
                {
                    cancellationToken.ThrowIfCancellationRequested();
                    if (!verify(candidate.Text))
                    {
                        continue;
                    }

                    matchCount++;
                    batch.Add(candidate);
                    if (batch.Count >= SearchBatchSize)
                    {
                        onBatch(batch.ToArray());
                        batch.Clear();
                    }
                }
            }

            IProgress<LogSearchProgress>? candidateProgress = progress is null
                ? null
                : new CandidateProgress(progress, () => matchCount);
            SearchPlainBytes(anchor.ScanBytes, anchor.ScanCaseSensitive, Collect, candidateProgress, cancellationToken);

            if (batch.Count > 0)
            {
                onBatch(batch.ToArray());
            }

            progress?.Report(new LogSearchProgress(FileSize, FileSize, matchCount));
            return new LogSearchSummary(matchCount);
        }

        var candidateLines = new HashSet<long>();
        foreach (var anchor in anchors)
        {
            SearchPlainBytes(
                anchor.ScanBytes,
                anchor.ScanCaseSensitive,
                batch =>
                {
                    foreach (var candidate in batch)
                    {
                        candidateLines.Add(candidate.LineNumber);
                    }
                },
                null,
                cancellationToken);
        }

        var sortedLines = new long[candidateLines.Count];
        candidateLines.CopyTo(sortedLines);
        Array.Sort(sortedLines);
        var verifiedBatch = new List<LogSearchResult>(SearchBatchSize);
        var verifiedCount = 0L;
        foreach (var lineNumber in sortedLines)
        {
            cancellationToken.ThrowIfCancellationRequested();
            if (!verify(GetLineText(lineNumber)))
            {
                continue;
            }

            verifiedCount++;
            verifiedBatch.Add(new LogSearchResult(lineNumber, _lineStarts[(int)(lineNumber - 1)], this));
            if (verifiedBatch.Count >= SearchBatchSize)
            {
                onBatch(verifiedBatch.ToArray());
                verifiedBatch.Clear();
            }
        }

        if (verifiedBatch.Count > 0)
        {
            onBatch(verifiedBatch.ToArray());
        }

        progress?.Report(new LogSearchProgress(FileSize, FileSize, verifiedCount));
        return new LogSearchSummary(verifiedCount);
    }

    private sealed class CandidateProgress : IProgress<LogSearchProgress>
    {
        private readonly IProgress<LogSearchProgress> _inner;
        private readonly Func<long> _matchCount;

        public CandidateProgress(IProgress<LogSearchProgress> inner, Func<long> matchCount)
        {
            _inner = inner;
            _matchCount = matchCount;
        }

        public void Report(LogSearchProgress value)
        {
            _inner.Report(new LogSearchProgress(value.BytesRead, value.TotalBytes, _matchCount()));
        }
    }

    private LogSearchSummary SearchPlainBytes(
        byte[] pattern,
        bool caseSensitive,
        Action<IReadOnlyList<LogSearchResult>> onBatch,
        IProgress<LogSearchProgress>? progress,
        CancellationToken cancellationToken)
    {
        if (pattern.Length == 0 || pattern.Length > FileSize)
        {
            progress?.Report(new LogSearchProgress(FileSize, FileSize, 0));
            return new LogSearchSummary(0);
        }

        if (!caseSensitive && !ContainsAsciiLetter(pattern))
        {
            caseSensitive = true;
        }

        var batch = new List<LogSearchResult>(SearchBatchSize);
        var matchCount = 0L;
        var currentLineIndex = 0;
        var lastMatchedLineIndex = -1;
        var normalizedPattern = caseSensitive ? pattern : NormalizeAsciiPattern(pattern);
        var ignoreCaseAnchors = caseSensitive ? Array.Empty<AsciiSearchAnchor>() : CreateAsciiSearchAnchors(normalizedPattern);

        if (ShouldSearchPlainBytesInParallel())
        {
            return SearchPlainBytesParallel(
                normalizedPattern,
                caseSensitive,
                ignoreCaseAnchors,
                onBatch,
                progress,
                cancellationToken);
        }

        for (var chunkIndex = 0; chunkIndex < _chunks.Count; chunkIndex++)
        {
            cancellationToken.ThrowIfCancellationRequested();

            var chunk = _chunks[chunkIndex];
            var chunkLength = GetChunkDataLength(chunkIndex);
            var chunkBaseOffset = (long)chunkIndex << ChunkBits;
            currentLineIndex = Math.Max(currentLineIndex, GetLineIndexForOffset(chunkBaseOffset));
            var maxContainedStart = chunkLength - pattern.Length;

            if (caseSensitive)
            {
                SearchChunkCaseSensitive(
                    chunk,
                    chunkBaseOffset,
                    normalizedPattern,
                    chunkLength,
                    maxContainedStart,
                    ref currentLineIndex,
                    ref lastMatchedLineIndex,
                    batch,
                    onBatch,
                    ref matchCount,
                    cancellationToken);
            }
            else
            {
                SearchChunkAsciiIgnoreCase(
                    chunk,
                    chunkBaseOffset,
                    normalizedPattern,
                    ignoreCaseAnchors,
                    chunkLength,
                    maxContainedStart,
                    ref currentLineIndex,
                    ref lastMatchedLineIndex,
                    batch,
                    onBatch,
                    ref matchCount,
                    cancellationToken);
            }

            var tailStart = Math.Max(0, chunkLength - pattern.Length + 1);
            for (var localOffset = tailStart; localOffset < chunkLength; localOffset++)
            {
                cancellationToken.ThrowIfCancellationRequested();

                var absoluteOffset = chunkBaseOffset + localOffset;
                if (absoluteOffset + pattern.Length > FileSize)
                {
                    break;
                }

                if (!BytesMatchAt(absoluteOffset, normalizedPattern, caseSensitive))
                {
                    continue;
                }

                AddPlainSearchMatch(
                    absoluteOffset,
                    ref currentLineIndex,
                    ref lastMatchedLineIndex,
                    batch,
                    onBatch,
                    ref matchCount);
            }

            progress?.Report(new LogSearchProgress(Math.Min(chunkBaseOffset + chunkLength, FileSize), FileSize, matchCount));
        }

        if (batch.Count > 0)
        {
            onBatch(batch.ToArray());
        }

        progress?.Report(new LogSearchProgress(FileSize, FileSize, matchCount));
        return new LogSearchSummary(matchCount);
    }

    private bool ShouldSearchPlainBytesInParallel()
    {
        return FileSize >= ParallelPlainSearchThreshold && _chunks.Count > 1 && Environment.ProcessorCount > 1
            && _canAllocate?.Invoke(16L * (LineCount + _chunks.Count)) != false;
    }

    private LogSearchSummary SearchPlainBytesParallel(
        byte[] normalizedPattern,
        bool caseSensitive,
        AsciiSearchAnchor[] ignoreCaseAnchors,
        Action<IReadOnlyList<LogSearchResult>> onBatch,
        IProgress<LogSearchProgress>? progress,
        CancellationToken cancellationToken)
    {
        var chunkResults = new List<int>?[_chunks.Count];
        var scannedBytes = 0L;
        var reportedMatches = 0L;
        var parallelOptions = new ParallelOptions
        {
            CancellationToken = cancellationToken,
            MaxDegreeOfParallelism = Math.Min(Environment.ProcessorCount, _chunks.Count)
        };

        Parallel.For(0, _chunks.Count, parallelOptions, chunkIndex =>
        {
            var results = SearchPlainBytesInChunk(chunkIndex, normalizedPattern, caseSensitive, ignoreCaseAnchors, cancellationToken);
            chunkResults[chunkIndex] = results;

            var bytes = Interlocked.Add(ref scannedBytes, GetChunkDataLength(chunkIndex));
            var matches = Interlocked.Add(ref reportedMatches, results?.Count ?? 0);
            progress?.Report(new LogSearchProgress(bytes, FileSize, matches));
        });

        var batch = new List<LogSearchResult>(SearchBatchSize);
        var matchCount = 0L;
        var lastEmittedLineIndex = -1;

        for (var chunkIndex = 0; chunkIndex < chunkResults.Length; chunkIndex++)
        {
            cancellationToken.ThrowIfCancellationRequested();

            var results = chunkResults[chunkIndex];
            if (results is null)
            {
                continue;
            }

            foreach (var lineIndex in results)
            {
                if (lineIndex == lastEmittedLineIndex)
                {
                    continue;
                }

                lastEmittedLineIndex = lineIndex;
                matchCount++;
                batch.Add(new LogSearchResult(lineIndex + 1L, _lineStarts[lineIndex], this));

                if (batch.Count >= SearchBatchSize)
                {
                    onBatch(batch.ToArray());
                    batch.Clear();
                }
            }
        }

        if (batch.Count > 0)
        {
            onBatch(batch.ToArray());
        }

        progress?.Report(new LogSearchProgress(FileSize, FileSize, matchCount));
        return new LogSearchSummary(matchCount);
    }

    private List<int>? SearchPlainBytesInChunk(
        int chunkIndex,
        byte[] normalizedPattern,
        bool caseSensitive,
        AsciiSearchAnchor[] ignoreCaseAnchors,
        CancellationToken cancellationToken)
    {
        var chunk = _chunks[chunkIndex];
        var chunkLength = GetChunkDataLength(chunkIndex);
        var chunkBaseOffset = (long)chunkIndex << ChunkBits;
        var currentLineIndex = GetLineIndexForOffset(chunkBaseOffset);
        var lastMatchedLineIndex = -1;
        var results = new List<int>();
        var maxContainedStart = chunkLength - normalizedPattern.Length;

        if (caseSensitive)
        {
            SearchChunkCaseSensitiveToList(
                chunk,
                chunkBaseOffset,
                normalizedPattern,
                chunkLength,
                maxContainedStart,
                ref currentLineIndex,
                ref lastMatchedLineIndex,
                results,
                cancellationToken);
        }
        else
        {
            SearchChunkAsciiIgnoreCaseToList(
                chunk,
                chunkBaseOffset,
                normalizedPattern,
                ignoreCaseAnchors[0],
                chunkLength,
                maxContainedStart,
                ref currentLineIndex,
                ref lastMatchedLineIndex,
                results,
                cancellationToken);
        }

        var tailStart = Math.Max(0, chunkLength - normalizedPattern.Length + 1);
        for (var localOffset = tailStart; localOffset < chunkLength; localOffset++)
        {
            cancellationToken.ThrowIfCancellationRequested();

            var absoluteOffset = chunkBaseOffset + localOffset;
            if (absoluteOffset + normalizedPattern.Length > FileSize)
            {
                break;
            }

            if (!BytesMatchAt(absoluteOffset, normalizedPattern, caseSensitive))
            {
                continue;
            }

            AddPlainSearchMatchToList(absoluteOffset, ref currentLineIndex, ref lastMatchedLineIndex, results);
        }

        return results.Count == 0 ? null : results;
    }

    private void SearchChunkCaseSensitive(
        byte[] chunk,
        long chunkBaseOffset,
        byte[] pattern,
        int chunkLength,
        int maxContainedStart,
        ref int currentLineIndex,
        ref int lastMatchedLineIndex,
        List<LogSearchResult> batch,
        Action<IReadOnlyList<LogSearchResult>> onBatch,
        ref long matchCount,
        CancellationToken cancellationToken)
    {
        var searchOffset = 0;

        while (searchOffset <= maxContainedStart)
        {
            cancellationToken.ThrowIfCancellationRequested();

            var relativeIndex = chunk.AsSpan(searchOffset, chunkLength - searchOffset).IndexOf(pattern);
            if (relativeIndex < 0)
            {
                break;
            }

            var localOffset = searchOffset + relativeIndex;
            var absoluteOffset = chunkBaseOffset + localOffset;
            AddPlainSearchMatch(
                absoluteOffset,
                ref currentLineIndex,
                ref lastMatchedLineIndex,
                batch,
                onBatch,
                ref matchCount);

            searchOffset = GetNextSearchOffset(chunkBaseOffset, chunkLength, localOffset, currentLineIndex);
        }
    }

    private void SearchChunkAsciiIgnoreCase(
        byte[] chunk,
        long chunkBaseOffset,
        byte[] normalizedPattern,
        AsciiSearchAnchor[] anchors,
        int chunkLength,
        int maxContainedStart,
        ref int currentLineIndex,
        ref int lastMatchedLineIndex,
        List<LogSearchResult> batch,
        Action<IReadOnlyList<LogSearchResult>> onBatch,
        ref long matchCount,
        CancellationToken cancellationToken)
    {
        var anchor = anchors[0];
        var maxAnchorOffset = maxContainedStart + anchor.PatternOffset;
        var searchOffset = anchor.PatternOffset;

        while (searchOffset <= maxAnchorOffset)
        {
            cancellationToken.ThrowIfCancellationRequested();

            var relativeIndex = IndexOfAsciiIgnoreCase(
                chunk.AsSpan(searchOffset, maxAnchorOffset - searchOffset + 1),
                anchor.NormalizedValue);
            if (relativeIndex < 0)
            {
                break;
            }

            var anchorOffset = searchOffset + relativeIndex;
            var localOffset = anchorOffset - anchor.PatternOffset;
            if (AsciiBytesMatchAt(chunk.AsSpan(localOffset, normalizedPattern.Length), normalizedPattern))
            {
                var absoluteOffset = chunkBaseOffset + localOffset;
                AddPlainSearchMatch(
                    absoluteOffset,
                    ref currentLineIndex,
                    ref lastMatchedLineIndex,
                    batch,
                    onBatch,
                    ref matchCount);

                searchOffset = GetNextSearchOffset(chunkBaseOffset, chunkLength, localOffset, currentLineIndex) + anchor.PatternOffset;
            }
            else
            {
                searchOffset = anchorOffset + 1;
            }
        }
    }

    private void SearchChunkCaseSensitiveToList(
        byte[] chunk,
        long chunkBaseOffset,
        byte[] pattern,
        int chunkLength,
        int maxContainedStart,
        ref int currentLineIndex,
        ref int lastMatchedLineIndex,
        List<int> results,
        CancellationToken cancellationToken)
    {
        var searchOffset = 0;

        while (searchOffset <= maxContainedStart)
        {
            cancellationToken.ThrowIfCancellationRequested();

            var relativeIndex = chunk.AsSpan(searchOffset, chunkLength - searchOffset).IndexOf(pattern);
            if (relativeIndex < 0)
            {
                break;
            }

            var localOffset = searchOffset + relativeIndex;
            AddPlainSearchMatchToList(chunkBaseOffset + localOffset, ref currentLineIndex, ref lastMatchedLineIndex, results);
            searchOffset = GetNextSearchOffset(chunkBaseOffset, chunkLength, localOffset, currentLineIndex);
        }
    }

    private void SearchChunkAsciiIgnoreCaseToList(
        byte[] chunk,
        long chunkBaseOffset,
        byte[] normalizedPattern,
        AsciiSearchAnchor anchor,
        int chunkLength,
        int maxContainedStart,
        ref int currentLineIndex,
        ref int lastMatchedLineIndex,
        List<int> results,
        CancellationToken cancellationToken)
    {
        var maxAnchorOffset = maxContainedStart + anchor.PatternOffset;
        var searchOffset = anchor.PatternOffset;

        while (searchOffset <= maxAnchorOffset)
        {
            cancellationToken.ThrowIfCancellationRequested();

            var relativeIndex = IndexOfAsciiIgnoreCase(
                chunk.AsSpan(searchOffset, maxAnchorOffset - searchOffset + 1),
                anchor.NormalizedValue);
            if (relativeIndex < 0)
            {
                break;
            }

            var anchorOffset = searchOffset + relativeIndex;
            var localOffset = anchorOffset - anchor.PatternOffset;
            if (AsciiBytesMatchAt(chunk.AsSpan(localOffset, normalizedPattern.Length), normalizedPattern))
            {
                AddPlainSearchMatchToList(chunkBaseOffset + localOffset, ref currentLineIndex, ref lastMatchedLineIndex, results);
                searchOffset = GetNextSearchOffset(chunkBaseOffset, chunkLength, localOffset, currentLineIndex) + anchor.PatternOffset;
            }
            else
            {
                searchOffset = anchorOffset + 1;
            }
        }
    }

    private void AddPlainSearchMatch(
        long absoluteOffset,
        ref int currentLineIndex,
        ref int lastMatchedLineIndex,
        List<LogSearchResult> batch,
        Action<IReadOnlyList<LogSearchResult>> onBatch,
        ref long matchCount)
    {
        while (currentLineIndex + 1 < _lineStarts.Count && _lineStarts[currentLineIndex + 1] <= absoluteOffset)
        {
            currentLineIndex++;
        }

        if (currentLineIndex == lastMatchedLineIndex)
        {
            return;
        }

        lastMatchedLineIndex = currentLineIndex;
        matchCount++;
        batch.Add(new LogSearchResult(currentLineIndex + 1L, _lineStarts[currentLineIndex], this));

        if (batch.Count >= SearchBatchSize)
        {
            onBatch(batch.ToArray());
            batch.Clear();
        }
    }

    private void AddPlainSearchMatchToList(
        long absoluteOffset,
        ref int currentLineIndex,
        ref int lastMatchedLineIndex,
        List<int> results)
    {
        while (currentLineIndex + 1 < _lineStarts.Count && _lineStarts[currentLineIndex + 1] <= absoluteOffset)
        {
            currentLineIndex++;
        }

        if (currentLineIndex == lastMatchedLineIndex)
        {
            return;
        }

        lastMatchedLineIndex = currentLineIndex;
        results.Add(currentLineIndex);
    }

    private int GetNextSearchOffset(long chunkBaseOffset, int chunkLength, int localOffset, int currentLineIndex)
    {
        var nextOffset = localOffset + 1L;
        if (currentLineIndex + 1 < _lineStarts.Count)
        {
            var nextLineLocalOffset = _lineStarts[currentLineIndex + 1] - chunkBaseOffset;
            if (nextLineLocalOffset > localOffset)
            {
                nextOffset = Math.Max(nextOffset, nextLineLocalOffset);
            }
        }

        return (int)Math.Min(nextOffset, chunkLength);
    }

    private static List<byte[]> LoadFileIntoMemory(
        FileStream stream,
        long fileSize,
        out List<long> lineStarts,
        IProgress<(long BytesRead, long TotalBytes)>? progress,
        CancellationToken cancellationToken,
        Func<long, bool>? canAllocate)
    {
        var indexCapacity = EstimateLineIndexCapacity(fileSize);
        RequireMemory(canAllocate, fileSize + (long)indexCapacity * sizeof(long));
        lineStarts = new List<long>(indexCapacity) { 0 };

        if (fileSize == 0)
        {
            lineStarts.Clear();
            return new List<byte[]>();
        }

        var chunkCount = checked((int)((fileSize + ChunkSize - 1) / ChunkSize));
        var chunks = new List<byte[]>(chunkCount);
        var loaded = 0L;

        for (var chunkIndex = 0; chunkIndex < chunkCount; chunkIndex++)
        {
            cancellationToken.ThrowIfCancellationRequested();
            var chunkLength = (int)Math.Min(ChunkSize, fileSize - loaded);
            RequireMemory(canAllocate, chunkLength);
            var chunk = new byte[chunkLength];
            ReadExactly(stream, chunk);
            chunks.Add(chunk);

            var searchStart = 0;
            while (searchStart < chunk.Length)
            {
                if ((lineStarts.Count & 0xFFFF) == 0) cancellationToken.ThrowIfCancellationRequested();
                var index = Array.IndexOf(chunk, (byte)'\n', searchStart);
                if (index < 0)
                {
                    break;
                }

                var nextOffset = loaded + index + 1;
                if (nextOffset < fileSize)
                {
                    AddLineStart(lineStarts, nextOffset, canAllocate);
                }

                searchStart = index + 1;
            }

            loaded += chunk.Length;
            if (loaded < fileSize)
            {
                progress?.Report((loaded, fileSize));
            }
        }

        if (canAllocate is null) lineStarts.TrimExcess();
        progress?.Report((fileSize, fileSize));
        return chunks;
    }

    private static void AddLineStart(List<long> starts, long offset, Func<long, bool>? canAllocate)
    {
        if (canAllocate is not null && starts.Count == starts.Capacity)
        {
            RequireMemory(canAllocate, Math.Max(4L, 2L * starts.Capacity) * sizeof(long));
        }
        starts.Add(offset);
    }

    private static void RequireMemory(Func<long, bool>? canAllocate, long bytes)
    {
        if (canAllocate?.Invoke(bytes) == false)
            throw new InvalidOperationException($"Insufficient remote memory for {bytes / 1048576.0:F1} MiB (reserve 20% or 64 MiB).");
    }

    private static int EstimateLineIndexCapacity(long fileSize)
    {
        const long estimatedAverageLineBytes = 160;
        var estimated = fileSize / estimatedAverageLineBytes;
        if (estimated <= 0)
        {
            return 1;
        }

        return estimated > int.MaxValue - 1 ? int.MaxValue : (int)estimated + 1;
    }

    private static void ReadExactly(FileStream stream, byte[] buffer)
    {
        ReadExactly(stream, buffer, 0, buffer.Length);
    }

    private static void ReadExactly(FileStream stream, byte[] buffer, int offset, int count)
    {
        var totalRead = 0;
        while (totalRead < count)
        {
            var read = stream.Read(buffer, offset + totalRead, count - totalRead);
            if (read == 0)
            {
                throw new EndOfStreamException("Unexpected end of file while loading log into memory.");
            }

            totalRead += read;
        }
    }

    private static Encoding GetEncoding(LogTextEncoding encoding)
    {
        return encoding switch
        {
            LogTextEncoding.Utf8 => Encoding.UTF8,
            LogTextEncoding.Gbk => Encoding.GetEncoding(936),
            _ => throw new ArgumentOutOfRangeException(nameof(encoding))
        };
    }

    private long GetLineEndOffset(int lineIndex)
    {
        return lineIndex + 1 < _lineStarts.Count ? _lineStarts[lineIndex + 1] : FileSize;
    }

    private int GetChunkDataLength(int chunkIndex)
    {
        var chunkBaseOffset = (long)chunkIndex << ChunkBits;
        var remaining = FileSize - chunkBaseOffset;
        if (remaining <= 0)
        {
            return 0;
        }

        return (int)Math.Min(ChunkSize, remaining);
    }

    private byte GetByte(long offset)
    {
        return _chunks[(int)(offset >> ChunkBits)][(int)(offset & ChunkMask)];
    }

    private string DecodeLine(long start, long next, bool trimEnding = true)
    {
        var contentStart = start;
        var contentEnd = next;

        if (trimEnding && contentEnd > contentStart && GetByte(contentEnd - 1) == (byte)'\n')
        {
            contentEnd--;
        }

        if (trimEnding && contentEnd > contentStart && GetByte(contentEnd - 1) == (byte)'\r')
        {
            contentEnd--;
        }

        if (contentStart == 0 && contentEnd - contentStart >= 3 && GetByte(0) == 0xEF && GetByte(1) == 0xBB && GetByte(2) == 0xBF)
        {
            contentStart = 3;
        }

        var length = checked((int)(contentEnd - contentStart));
        if (length <= 0)
        {
            return string.Empty;
        }
        if (length >= 1024 * 1024) RequireMemory(_canAllocate, 5L * length);

        var chunkIndex = (int)(contentStart >> ChunkBits);
        var chunkOffset = (int)(contentStart & ChunkMask);
        var chunk = _chunks[chunkIndex];

        if (chunkOffset + length <= chunk.Length)
        {
            return _encoding.GetString(chunk, chunkOffset, length);
        }

        var bytes = new byte[length];
        CopyRange(contentStart, bytes);
        return _encoding.GetString(bytes);
    }

    private void CopyRange(long start, byte[] destination)
    {
        var copied = 0;
        var position = start;

        while (copied < destination.Length)
        {
            var chunkIndex = (int)(position >> ChunkBits);
            var chunkOffset = (int)(position & ChunkMask);
            var chunk = _chunks[chunkIndex];
            var count = Math.Min(destination.Length - copied, GetChunkDataLength(chunkIndex) - chunkOffset);

            Array.Copy(chunk, chunkOffset, destination, copied, count);
            copied += count;
            position += count;
        }
    }

    private bool IsSearchMatch(
        long start,
        long next,
        string pattern,
        Regex? regex,
        PlainSearchPlan? plan,
        List<(byte[] ScanBytes, bool ScanCaseSensitive)>? regexAnchors)
    {
        if (regex is not null)
        {
            if (regexAnchors is not null && !AnyAnchorPresent(start, next, regexAnchors))
            {
                return false;
            }

            return regex.IsMatch(DecodeLine(start, next));
        }

        var plainPlan = plan ?? new PlainSearchPlan(
            PlainSearchMode.Decode, Array.Empty<byte>(), null, true, true);
        return plainPlan.Mode switch
        {
            PlainSearchMode.ExactBytes => ContainsBytes(start, next, plainPlan.PatternBytes),
            PlainSearchMode.AsciiIgnoreCaseBytes => ContainsBytesAsciiIgnoreCase(start, next, plainPlan.PatternBytes),
            PlainSearchMode.AnchorCandidate => (plainPlan.ScanCaseSensitive
                    ? ContainsBytes(start, next, plainPlan.ScanBytes)
                    : ContainsBytesAsciiIgnoreCase(start, next, plainPlan.ScanBytes)) &&
                DecodeLine(start, next).Contains(pattern, plainPlan.Comparison),
            _ => DecodeLine(start, next).Contains(pattern, plainPlan.Comparison),
        };
    }

    private bool AnyAnchorPresent(
        long start,
        long next,
        IReadOnlyList<(byte[] ScanBytes, bool ScanCaseSensitive)> anchors)
    {
        foreach (var anchor in anchors)
        {
            if (anchor.ScanCaseSensitive
                ? ContainsBytes(start, next, anchor.ScanBytes)
                : ContainsBytesAsciiIgnoreCase(start, next, anchor.ScanBytes))
            {
                return true;
            }
        }

        return false;
    }

    private static byte[] NormalizeAsciiPattern(byte[] pattern)
    {
        var normalized = new byte[pattern.Length];
        for (var i = 0; i < pattern.Length; i++)
        {
            normalized[i] = ToAsciiUpper(pattern[i]);
        }

        return normalized;
    }

    private static AsciiSearchAnchor[] CreateAsciiSearchAnchors(byte[] normalizedPattern)
    {
        var anchorCount = Math.Min(3, normalizedPattern.Length);
        var anchors = new AsciiSearchAnchor[anchorCount];
        var firstIndex = FindBestAsciiSearchAnchor(normalizedPattern, -1, -1);
        anchors[0] = new AsciiSearchAnchor(firstIndex, normalizedPattern[firstIndex]);

        if (anchorCount > 1)
        {
            var secondIndex = FindBestAsciiSearchAnchor(normalizedPattern, firstIndex, -1);
            anchors[1] = new AsciiSearchAnchor(secondIndex, normalizedPattern[secondIndex]);
        }

        if (anchorCount > 2)
        {
            var thirdIndex = FindBestAsciiSearchAnchor(normalizedPattern, anchors[0].PatternOffset, anchors[1].PatternOffset);
            anchors[2] = new AsciiSearchAnchor(thirdIndex, normalizedPattern[thirdIndex]);
        }

        return anchors;
    }

    private static int FindBestAsciiSearchAnchor(byte[] normalizedPattern, int excludedIndex1, int excludedIndex2)
    {
        var bestIndex = -1;
        var bestScore = int.MinValue;
        var bestDistance = int.MinValue;

        for (var i = 0; i < normalizedPattern.Length; i++)
        {
            if (i == excludedIndex1 || i == excludedIndex2)
            {
                continue;
            }

            var score = GetAsciiSearchAnchorScore(normalizedPattern[i]);
            var distance = GetAsciiSearchAnchorDistance(i, excludedIndex1, excludedIndex2, normalizedPattern.Length);
            if (score > bestScore || (score == bestScore && distance > bestDistance))
            {
                bestIndex = i;
                bestScore = score;
                bestDistance = distance;
            }
        }

        return bestIndex;
    }

    private static int GetAsciiSearchAnchorDistance(int index, int excludedIndex1, int excludedIndex2, int patternLength)
    {
        var distance = Math.Max(index, patternLength - 1 - index);

        if (excludedIndex1 >= 0)
        {
            distance = Math.Min(distance, Math.Abs(index - excludedIndex1));
        }

        if (excludedIndex2 >= 0)
        {
            distance = Math.Min(distance, Math.Abs(index - excludedIndex2));
        }

        return distance;
    }

    private static int GetAsciiSearchAnchorScore(byte value)
    {
        if (value is (byte)' ' or (byte)'\t')
        {
            return 0;
        }

        if (IsAsciiUpperLetter(value))
        {
            return 1;
        }

        if (value is (byte)':' or (byte)'-' or (byte)'_' or (byte)'.' or (byte)'/' or (byte)'\\')
        {
            return 2;
        }

        if (value is >= (byte)'0' and <= (byte)'9')
        {
            return 3;
        }

        return 4;
    }

    private static int IndexOfAsciiIgnoreCase(ReadOnlySpan<byte> source, byte normalizedValue)
    {
        return IsAsciiUpperLetter(normalizedValue)
            ? source.IndexOfAny(normalizedValue, ToAsciiLower(normalizedValue))
            : source.IndexOf(normalizedValue);
    }

    private static bool AsciiBytesMatchAt(ReadOnlySpan<byte> source, byte[] normalizedPattern)
    {
        var index = 0;
        var vectorLength = Vector<byte>.Count;
        if (Vector.IsHardwareAccelerated && normalizedPattern.Length >= vectorLength)
        {
            for (; index <= normalizedPattern.Length - vectorLength; index += vectorLength)
            {
                var sourceVector = ToAsciiUpper(new Vector<byte>(source.Slice(index, vectorLength)));
                var patternVector = new Vector<byte>(normalizedPattern, index);
                if (!Vector.EqualsAll(sourceVector, patternVector))
                {
                    return false;
                }
            }
        }

        for (; index < normalizedPattern.Length; index++)
        {
            if (ToAsciiUpper(source[index]) != normalizedPattern[index])
            {
                return false;
            }
        }

        return true;
    }

    private bool BytesMatchAt(long offset, byte[] normalizedPattern, bool caseSensitive)
    {
        var remaining = normalizedPattern.Length;
        var patternIndex = 0;
        var position = offset;

        while (remaining > 0)
        {
            var chunkIndex = (int)(position >> ChunkBits);
            var chunkOffset = (int)(position & ChunkMask);
            var chunk = _chunks[chunkIndex];
            var count = Math.Min(remaining, GetChunkDataLength(chunkIndex) - chunkOffset);

            for (var i = 0; i < count; i++)
            {
                var source = chunk[chunkOffset + i];
                var normalizedSource = caseSensitive ? source : ToAsciiUpper(source);
                if (normalizedSource != normalizedPattern[patternIndex + i])
                {
                    return false;
                }
            }

            remaining -= count;
            patternIndex += count;
            position += count;
        }

        return true;
    }

    private bool ContainsBytes(long start, long next, byte[] pattern)
    {
        if (pattern.Length == 0)
        {
            return true;
        }

        if (next - start < pattern.Length)
        {
            return false;
        }

        var lastStart = next - pattern.Length;
        for (var offset = start; offset <= lastStart; offset++)
        {
            var matched = true;
            for (var i = 0; i < pattern.Length; i++)
            {
                if (GetByte(offset + i) != pattern[i])
                {
                    matched = false;
                    break;
                }
            }

            if (matched)
            {
                return true;
            }
        }

        return false;
    }

    private bool ContainsBytesAsciiIgnoreCase(long start, long next, byte[] pattern)
    {
        if (pattern.Length == 0)
        {
            return true;
        }

        if (next - start < pattern.Length)
        {
            return false;
        }

        var lastStart = next - pattern.Length;
        for (var offset = start; offset <= lastStart; offset++)
        {
            var matched = true;
            for (var i = 0; i < pattern.Length; i++)
            {
                if (ToAsciiUpper(GetByte(offset + i)) != ToAsciiUpper(pattern[i]))
                {
                    matched = false;
                    break;
                }
            }

            if (matched)
            {
                return true;
            }
        }

        return false;
    }

    private enum PlainSearchMode
    {
        ExactBytes,
        AsciiIgnoreCaseBytes,
        AnchorCandidate,
        Decode,
    }

    private readonly struct PlainSearchPlan
    {
        public PlainSearchPlan(PlainSearchMode mode, byte[] patternBytes, byte[]? scanBytes, bool scanCaseSensitive, bool caseSensitive)
        {
            Mode = mode;
            PatternBytes = patternBytes;
            ScanBytes = scanBytes ?? Array.Empty<byte>();
            ScanCaseSensitive = scanCaseSensitive;
            Comparison = caseSensitive ? StringComparison.Ordinal : StringComparison.OrdinalIgnoreCase;
        }

        public PlainSearchMode Mode { get; }

        public byte[] PatternBytes { get; }

        public byte[] ScanBytes { get; }

        public bool ScanCaseSensitive { get; }

        public StringComparison Comparison { get; }
    }

    private PlainSearchPlan CreatePlainSearchPlan(string pattern, bool caseSensitive)
    {
        return CreatePlainSearchPlan(_encoding, EncodingKind == LogTextEncoding.Gbk, pattern, caseSensitive);
    }

    private static PlainSearchPlan CreatePlainSearchPlan(Encoding encoding, bool isGbk, string pattern, bool caseSensitive)
    {
        PlainSearchPlan Decode(byte[] bytes) =>
            new(PlainSearchMode.Decode, bytes, null, true, caseSensitive);

        if (string.IsNullOrEmpty(pattern) || pattern.Contains('\r') || pattern.Contains('\n') || pattern[0] == '\uFEFF')
        {
            return Decode(Array.Empty<byte>());
        }

        byte[] patternBytes;
        try
        {
            patternBytes = encoding.GetBytes(pattern);
        }
        catch (Exception ex) when (ex is EncoderFallbackException or ArgumentException)
        {
            return Decode(Array.Empty<byte>());
        }

        if (patternBytes.Length == 0 || encoding.GetString(patternBytes) != pattern)
        {
            return Decode(patternBytes);
        }

        var hasAsciiCased = false;
        var hasNonAsciiCased = false;
        var hasReplacement = false;
        foreach (var rune in pattern.EnumerateRunes())
        {
            if (rune.Value == '\uFFFD')
            {
                hasReplacement = true;
            }

            if (rune.Value is >= 'A' and <= 'Z' or >= 'a' and <= 'z')
            {
                hasAsciiCased = true;
            }
            else if (rune.Value > 127 && !IsCaselessRune(rune))
            {
                hasNonAsciiCased = true;
            }
        }

        if (hasReplacement)
        {
            return Decode(patternBytes);
        }

        var anchorRun = FindCaselessAnchorRun(pattern, encoding);
        byte[]? anchorBytes = anchorRun is null ? null : encoding.GetBytes(anchorRun);

        if (caseSensitive)
        {
            return isGbk
                ? new PlainSearchPlan(PlainSearchMode.AnchorCandidate, patternBytes, patternBytes, true, caseSensitive)
                : new PlainSearchPlan(PlainSearchMode.ExactBytes, patternBytes, null, true, caseSensitive);
        }

        if (!hasAsciiCased && !hasNonAsciiCased)
        {
            return isGbk
                ? new PlainSearchPlan(PlainSearchMode.AnchorCandidate, patternBytes, patternBytes, true, caseSensitive)
                : new PlainSearchPlan(PlainSearchMode.ExactBytes, patternBytes, null, true, caseSensitive);
        }

        if (!hasNonAsciiCased)
        {
            if (!isGbk)
            {
                return new PlainSearchPlan(PlainSearchMode.AsciiIgnoreCaseBytes, patternBytes, null, false, caseSensitive);
            }

            if (anchorBytes is not null)
            {
                return new PlainSearchPlan(PlainSearchMode.AnchorCandidate, patternBytes, anchorBytes, true, caseSensitive);
            }

            var normalized = NormalizeAsciiPattern(patternBytes);
            var bestIndex = FindBestAsciiSearchAnchor(normalized, -1, -1);
            if (bestIndex < 0 || !IsAsciiUpperLetter(normalized[bestIndex]))
            {
                bestIndex = Array.FindIndex(normalized, IsAsciiUpperLetter);
            }

            return bestIndex < 0
                ? Decode(patternBytes)
                : new PlainSearchPlan(PlainSearchMode.AnchorCandidate, patternBytes, new[] { normalized[bestIndex] }, false, caseSensitive);
        }

        return anchorBytes is not null
            ? new PlainSearchPlan(PlainSearchMode.AnchorCandidate, patternBytes, anchorBytes, true, caseSensitive)
            : Decode(patternBytes);
    }

    private static bool IsCaselessRune(Rune rune)
    {
        return Rune.ToUpperInvariant(rune) == rune && Rune.ToLowerInvariant(rune) == rune;
    }

    private static bool IsAnchorRune(Rune rune)
    {
        return rune.Value != '\uFFFD' && IsCaselessRune(rune);
    }

    private static string? FindCaselessAnchorRun(string pattern, Encoding encoding)
    {
        string? best = null;
        var bestByteLength = -1;
        var runStart = -1;
        var runLength = 0;
        var charIndex = 0;

        void Flush()
        {
            if (runStart < 0)
            {
                return;
            }

            var candidate = pattern.Substring(runStart, runLength);
            var byteLength = encoding.GetByteCount(candidate);
            if (byteLength > bestByteLength)
            {
                best = candidate;
                bestByteLength = byteLength;
            }

            runStart = -1;
            runLength = 0;
        }

        foreach (var rune in pattern.EnumerateRunes())
        {
            if (IsAnchorRune(rune))
            {
                if (runStart < 0)
                {
                    runStart = charIndex;
                }

                runLength += rune.Utf16SequenceLength;
            }
            else
            {
                Flush();
            }

            charIndex += rune.Utf16SequenceLength;
        }

        Flush();
        return best;
    }

    private List<(byte[] ScanBytes, bool ScanCaseSensitive)>? CreateRegexPreFilter(string pattern, bool caseSensitive)
    {
        if (pattern.Contains("(?", StringComparison.Ordinal))
        {
            return null;
        }

        var branches = SplitRegexAlternation(pattern);
        if (branches is null)
        {
            return null;
        }

        var anchors = new List<(byte[] ScanBytes, bool ScanCaseSensitive)>();
        foreach (var branch in branches)
        {
            var segments = ExtractRegexLiteralSegments(branch);
            if (segments is null)
            {
                return null;
            }

            (byte[] ScanBytes, bool ScanCaseSensitive)? best = null;
            var bestLength = -1;
            foreach (var segment in segments)
            {
                var segmentPlan = CreatePlainSearchPlan(segment, caseSensitive);
                (byte[] ScanBytes, bool ScanCaseSensitive) candidate;
                switch (segmentPlan.Mode)
                {
                    case PlainSearchMode.ExactBytes:
                        candidate = (segmentPlan.PatternBytes, true);
                        break;
                    case PlainSearchMode.AsciiIgnoreCaseBytes:
                        candidate = (segmentPlan.PatternBytes, false);
                        break;
                    case PlainSearchMode.AnchorCandidate:
                        candidate = (segmentPlan.ScanBytes, segmentPlan.ScanCaseSensitive);
                        break;
                    default:
                        continue;
                }

                if (candidate.ScanBytes.Length > bestLength)
                {
                    best = candidate;
                    bestLength = candidate.ScanBytes.Length;
                }
            }

            if (best is null)
            {
                return null;
            }

            var duplicate = false;
            foreach (var existing in anchors)
            {
                if (existing.ScanCaseSensitive == best.Value.ScanCaseSensitive &&
                    existing.ScanBytes.AsSpan().SequenceEqual(best.Value.ScanBytes))
                {
                    duplicate = true;
                    break;
                }
            }

            if (!duplicate)
            {
                anchors.Add(best.Value);
            }
        }

        return anchors.Count > 0 ? anchors : null;
    }

    private static List<string>? SplitRegexAlternation(string pattern)
    {
        var branches = new List<string>();
        var depth = 0;
        var inClass = false;
        var classExempt = false;
        var start = 0;

        for (var i = 0; i < pattern.Length; i++)
        {
            var c = pattern[i];
            if (c == '\\')
            {
                i++;
                if (i >= pattern.Length)
                {
                    return null;
                }

                if (inClass)
                {
                    classExempt = false;
                }

                continue;
            }

            if (inClass)
            {
                if (c == '^' && classExempt)
                {
                    continue;
                }

                if (c == ']' && !classExempt)
                {
                    inClass = false;
                }

                classExempt = false;
                continue;
            }

            if (c == '[')
            {
                inClass = true;
                classExempt = true;
            }
            else if (c == '(')
            {
                depth++;
            }
            else if (c == ')')
            {
                depth--;
                if (depth < 0)
                {
                    return null;
                }
            }
            else if (c == '|' && depth == 0)
            {
                branches.Add(pattern.Substring(start, i - start));
                start = i + 1;
            }
        }

        if (depth != 0 || inClass)
        {
            return null;
        }

        branches.Add(pattern.Substring(start));
        return branches;
    }

    private static List<string>? ExtractRegexLiteralSegments(string branch)
    {
        var segments = new List<string>();
        var run = new StringBuilder();
        var depth = 0;
        var inClass = false;
        var classExempt = false;

        void Flush()
        {
            if (run.Length > 0)
            {
                segments.Add(run.ToString());
                run.Clear();
            }
        }

        void HandleQuantifier(bool mandatory)
        {
            if (run.Length == 0)
            {
                return;
            }

            if (!mandatory)
            {
                RemoveLastRune(run);
            }

            Flush();
        }

        for (var i = 0; i < branch.Length; i++)
        {
            var c = branch[i];
            if (c == '\\')
            {
                if (i + 1 >= branch.Length)
                {
                    return null;
                }

                var escaped = branch[++i];
                if (inClass)
                {
                    classExempt = false;
                    continue;
                }

                if (depth != 0)
                {
                    continue;
                }

                if (escaped == 't')
                {
                    run.Append('\t');
                }
                else if (escaped is 'n' or 'r')
                {
                    Flush();
                }
                else if (escaped is 'x' or 'u')
                {
                    var hexLength = escaped == 'x' ? 2 : 4;
                    if (i + hexLength >= branch.Length ||
                        !int.TryParse(branch.Substring(i + 1, hexLength), NumberStyles.HexNumber, CultureInfo.InvariantCulture, out var value))
                    {
                        Flush();
                        return segments;
                    }

                    i += hexLength;
                    if (value is '\r' or '\n')
                    {
                        Flush();
                    }
                    else
                    {
                        run.Append((char)value);
                    }
                }
                else if (!char.IsLetterOrDigit(escaped))
                {
                    run.Append(escaped);
                }
                else if (escaped is 'd' or 'D' or 'w' or 'W' or 's' or 'S' or 'b' or 'B' or 'A' or 'z' or 'G' or 'Z')
                {
                    Flush();
                }
                else
                {
                    Flush();
                    return segments;
                }

                continue;
            }

            if (inClass)
            {
                if (c == '^' && classExempt)
                {
                    continue;
                }

                if (c == ']' && !classExempt)
                {
                    inClass = false;
                }

                classExempt = false;
                continue;
            }

            if (depth > 0)
            {
                if (c == '(')
                {
                    depth++;
                }
                else if (c == ')')
                {
                    depth--;
                }
                else if (c == '[')
                {
                    inClass = true;
                    classExempt = true;
                }

                continue;
            }

            switch (c)
            {
                case '(':
                    Flush();
                    depth = 1;
                    break;
                case ')':
                    return null;
                case '[':
                    Flush();
                    inClass = true;
                    classExempt = true;
                    break;
                case '.':
                case '^':
                case '$':
                    Flush();
                    break;
                case '|':
                    return null;
                case '*':
                    HandleQuantifier(false);
                    if (i + 1 < branch.Length && branch[i + 1] == '?')
                    {
                        i++;
                    }

                    break;
                case '+':
                    HandleQuantifier(true);
                    if (i + 1 < branch.Length && branch[i + 1] == '?')
                    {
                        i++;
                    }

                    break;
                case '?':
                    HandleQuantifier(false);
                    if (i + 1 < branch.Length && branch[i + 1] == '?')
                    {
                        i++;
                    }

                    break;
                case '{':
                    if (TryParseBraceQuantifier(branch, i, out var minimum, out var consumed))
                    {
                        HandleQuantifier(minimum >= 1);
                        i += consumed;
                        if (i + 1 < branch.Length && branch[i + 1] == '?')
                        {
                            i++;
                        }
                    }
                    else
                    {
                        run.Append(c);
                    }

                    break;
                default:
                    run.Append(c);
                    break;
            }
        }

        if (depth != 0 || inClass)
        {
            return null;
        }

        Flush();
        return segments;
    }

    private static bool TryParseBraceQuantifier(string pattern, int start, out int minimum, out int consumed)
    {
        minimum = 0;
        consumed = 0;
        var i = start + 1;
        var firstStart = i;
        while (i < pattern.Length && char.IsDigit(pattern[i]))
        {
            i++;
        }

        if (i == firstStart || !int.TryParse(pattern.AsSpan(firstStart, i - firstStart), out var first))
        {
            return false;
        }

        minimum = first;
        if (i < pattern.Length && pattern[i] == ',')
        {
            i++;
            while (i < pattern.Length && char.IsDigit(pattern[i]))
            {
                i++;
            }
        }

        if (i >= pattern.Length || pattern[i] != '}')
        {
            return false;
        }

        consumed = i - start;
        return true;
    }

    private static void RemoveLastRune(StringBuilder builder)
    {
        if (builder.Length == 0)
        {
            return;
        }

        builder.Length -= builder.Length >= 2 &&
            char.IsHighSurrogate(builder[builder.Length - 2]) &&
            char.IsLowSurrogate(builder[builder.Length - 1]) ? 2 : 1;
    }

    private static bool ContainsAsciiLetter(byte[] bytes)
    {
        foreach (var value in bytes)
        {
            if ((value >= (byte)'A' && value <= (byte)'Z') || (value >= (byte)'a' && value <= (byte)'z'))
            {
                return true;
            }
        }

        return false;
    }

    private static byte ToAsciiUpper(byte value)
    {
        return value is >= (byte)'a' and <= (byte)'z' ? (byte)(value - 32) : value;
    }

    private static Vector<byte> ToAsciiUpper(Vector<byte> value)
    {
        var lowercaseMask = Vector.BitwiseAnd(
            Vector.GreaterThanOrEqual(value, VectorLowercaseA),
            Vector.LessThanOrEqual(value, VectorLowercaseZ));
        return value - Vector.BitwiseAnd(lowercaseMask, VectorAsciiCaseBit);
    }

    private static byte ToAsciiLower(byte normalizedUpperValue)
    {
        return (byte)(normalizedUpperValue + 32);
    }

    private static bool IsAsciiUpperLetter(byte value)
    {
        return value is >= (byte)'A' and <= (byte)'Z';
    }

    private readonly struct AsciiSearchAnchor
    {
        public AsciiSearchAnchor(int patternOffset, byte normalizedValue)
        {
            PatternOffset = patternOffset;
            NormalizedValue = normalizedValue;
        }

        public int PatternOffset { get; }

        public byte NormalizedValue { get; }
    }

    public void Dispose()
    {
    }
}
