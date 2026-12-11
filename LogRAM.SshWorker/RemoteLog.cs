using System.Text.Json;
using System.Text.Json.Serialization.Metadata;

namespace LogRAM;

internal sealed record OpenedLog(string Path, long FileSize, long LineCount);
internal sealed record RemoteMatch(long LineNumber, long Offset, string Text);
internal sealed record RemoteSearch(long MatchCount, List<RemoteMatch> Results, bool LastLineMatched,
    List<LogQueryLine>? Context, bool ContextTruncated);

internal sealed class RemoteLog : IDisposable
{
    private const int MaxLineBytes = 16 * 1024;
    private const int MaxReadBytes = SshLogDocument.MaxMcpReplyBytes;
    private const int MaxSearchBytes = SshLogDocument.MaxSearchReplyBytes;
    private const int MaxEntries = 1000;
    private LogFileDocument? _document;
    private LinuxLogFiles.FileStatus _identity;

    internal async Task<object> DispatchAsync(string? operation, JsonElement arguments, IProgress<LogSearchProgress> progress, CancellationToken token)
    {
        switch (operation)
        {
            case "memory": return new object();
            case "list": return ListDirectory(arguments, token);
            case "open": return Open(arguments, token);
        }
        var document = _document ?? throw new InvalidOperationException("Open a log first");
        return operation switch
        {
            "read" => Read(document, arguments, token),
            "refresh" => Refresh(document, token),
            "search" => await SearchAsync(document, arguments, progress, token),
            _ => throw new ArgumentException("Unknown operation")
        };
    }

    private OpenedLog Open(JsonElement arguments, CancellationToken token)
    {
        var path = LinuxLogFiles.FullPath(arguments.GetProperty("path").GetString()!);
        var encoding = Text(arguments, "encoding", "utf8") switch
        {
            "utf8" => LogTextEncoding.Utf8,
            "gbk" => LogTextEncoding.Gbk,
            _ => throw new ArgumentException("Encoding must be utf8 or gbk")
        };
        using var stream = LinuxLogFiles.Open(path, out var identity);
        var document = LogFileDocument.OpenFromStream(path, stream, identity.Size, encoding, token, canAllocate: LinuxLogFiles.CanAllocate);
        _document?.Dispose();
        _document = document;
        _identity = identity;
        return new OpenedLog(document.FilePath, document.FileSize, document.LineCount);
    }

    private LogFileDocument.AppendResult Refresh(LogFileDocument document, CancellationToken token)
    {
        using var stream = LinuxLogFiles.Open(document.FilePath, out var status);
        var truncated = !_identity.SameFile(status) || status.Size < document.FileSize;
        if (truncated || status.Size == document.FileSize)
            return new LogFileDocument.AppendResult(document.FileSize, status.Size, document.LineCount, document.LineCount, truncated);
        return document.AppendFromStream(stream, status.Size, token);
    }

    private static SshDirectory ListDirectory(JsonElement arguments, CancellationToken token)
    {
        var query = Text(arguments, "path", "~");
        var path = LinuxLogFiles.FullPath(query);
        var prefix = "";
        if (Flag(arguments, "filter") && !query.EndsWith('/') && query != "~" && path != "/" || !Directory.Exists(path))
        {
            prefix = Path.GetFileName(path);
            path = Path.GetDirectoryName(path) ?? "/";
        }

        var entries = new List<SshDirectoryEntry>();
        var limited = false;
        foreach (var item in Directory.EnumerateFileSystemEntries(path))
        {
            token.ThrowIfCancellationRequested();
            var name = Path.GetFileName(item);
            if (!name.StartsWith(prefix, StringComparison.Ordinal) || !LinuxLogFiles.TryStat(item, out var status) ||
                !(status.IsDirectory || status.IsRegular)) continue;
            if (entries.Count == MaxEntries) { limited = true; break; }
            entries.Add(new SshDirectoryEntry(name, item, status.IsDirectory, status.Size));
        }
        return new SshDirectory(path, Path.GetDirectoryName(path) ?? "/",
            entries.OrderByDescending(entry => entry.IsDirectory).ThenBy(entry => entry.Name, StringComparer.OrdinalIgnoreCase).ToArray(),
            limited, prefix);
    }

    private static LogPage Read(LogFileDocument document, JsonElement arguments, CancellationToken token)
    {
        var maxLines = BoundedInt(arguments, "maxLines", 100, 1, 2000);
        if (document.LineCount == 0) return new LogPage([], 0, 0);
        var start = Math.Clamp(Number(arguments, "startLine") ?? 1, 1, document.LineCount);
        var used = 0;
        var lines = new List<LogLine>();
        for (var number = start; number <= document.LineCount && lines.Count < maxLines; number++)
        {
            token.ThrowIfCancellationRequested();
            var line = document.ReadBoundedLine(number, MaxLineBytes);
            used += ReplyCost(line, WorkerJson.Types.LogLine);
            if (lines.Count > 0 && used > MaxReadBytes) break;
            lines.Add(line);
        }
        return new LogPage(lines, lines[0].StartOffset, lines[^1].NextOffset);
    }

    private static async Task<RemoteSearch> SearchAsync(LogFileDocument document, JsonElement arguments,
        IProgress<LogSearchProgress> progress, CancellationToken token)
    {
        var query = new LogQuery
        {
            Pattern = Text(arguments, "pattern", ""),
            IncludeAny = Terms(arguments, "includes"),
            IncludeAll = Terms(arguments, "includeAll"),
            Exclude = Terms(arguments, "excludes"),
            UseRegex = Flag(arguments, "useRegex"),
            CaseSensitive = Flag(arguments, "caseSensitive"),
            StartLine = Math.Max(1, Number(arguments, "startLine") ?? 1),
            EndLine = Number(arguments, "endLine")
        };
        var before = BoundedInt(arguments, "before", 0, 0, 200);
        var after = BoundedInt(arguments, "after", 0, 0, 200);
        var replyLimit = BoundedInt(arguments, "maxReplyBytes", MaxSearchBytes, 1, MaxSearchBytes);
        var maxResults = BoundedInt(arguments, "maxResults", int.MaxValue, 0, int.MaxValue);
        var pageOnly = Flag(arguments, "pageOnly");
        if (maxResults != 0 && !LinuxLogFiles.CanAllocate(5L * replyLimit + MaxReadBytes))
            throw new InvalidOperationException("Remote memory insufficient for the search reply");

        var lastLine = Math.Min(query.EndLine ?? document.LineCount, document.LineCount);
        var matches = new List<RemoteMatch>();
        var used = 0;
        var reachedLimit = maxResults == 0;
        var lastMatched = false;
        var count = 0L;
        using var stopPage = CancellationTokenSource.CreateLinkedTokenSource(token);
        try
        {
            await LogQueryEngine.SearchAsync(document, query, result =>
            {
                if (stopPage.IsCancellationRequested) return;
                count++;
                lastMatched = result.LineNumber == lastLine;
                if (!reachedLimit)
                {
                    var text = document.ReadBoundedLine(result.LineNumber, MaxLineBytes).Text;
                    var match = new RemoteMatch(result.LineNumber, result.Offset, text);
                    var cost = ReplyCost(match, WorkerJson.Types.RemoteMatch);
                    if (matches.Count == 0 || used + cost <= replyLimit)
                    {
                        matches.Add(match);
                        used += cost;
                        reachedLimit = used >= replyLimit || matches.Count >= maxResults;
                    }
                    else reachedLimit = true;
                }
                if (pageOnly && reachedLimit) stopPage.Cancel();
            }, stopPage.Token, pageOnly ? null : progress);
        }
        catch (OperationCanceledException) when (pageOnly && stopPage.IsCancellationRequested && !token.IsCancellationRequested) { }
        token.ThrowIfCancellationRequested();

        List<LogQueryLine>? context = null;
        if ((before > 0 || after > 0) && matches.Count > 0)
        {
            context = [];
            var seen = matches.Select(match => match.LineNumber).ToHashSet();
            foreach (var match in matches)
            {
                for (var number = Math.Max(1, match.LineNumber - before); number <= Math.Min(document.LineCount, match.LineNumber + after); number++)
                {
                    token.ThrowIfCancellationRequested();
                    if (!seen.Add(number)) continue;
                    var line = new LogQueryLine(number, document.ReadBoundedLine(number, MaxLineBytes).Text, IsMatch: false);
                    used += ReplyCost(line, WorkerJson.Types.LogQueryLine);
                    if (used > replyLimit) return new RemoteSearch(count, matches, lastMatched, context, true);
                    context.Add(line);
                }
            }
        }
        return new RemoteSearch(count, matches, lastMatched, context, false);
    }

    private static int ReplyCost<T>(T line, JsonTypeInfo<T> type) => JsonSerializer.SerializeToUtf8Bytes(line, type).Length + 1;
    private static long? Number(JsonElement args, string key) =>
        args.TryGetProperty(key, out var value) && value.ValueKind != JsonValueKind.Null ? value.GetInt64() : null;
    private static bool Flag(JsonElement args, string key) => args.TryGetProperty(key, out var value) && value.GetBoolean();
    private static string Text(JsonElement args, string key, string fallback) =>
        args.TryGetProperty(key, out var value) ? value.GetString() ?? fallback : fallback;
    private static string[] Terms(JsonElement args, string key) =>
        args.TryGetProperty(key, out var value) ? value.Deserialize(WorkerJson.Types.StringArray)! : [];
    private static int BoundedInt(JsonElement args, string key, int fallback, int min, int max)
    {
        var number = Number(args, key) ?? fallback;
        return number >= min && number <= max ? (int)number : throw new ArgumentException($"{key} must be between {min} and {max}");
    }

    public void Dispose() => _document?.Dispose();
}
