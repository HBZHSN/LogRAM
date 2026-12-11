using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;

namespace LogRAM;

internal sealed class SshLogDocument(SshTarget target, SshSession session) : ILogDocument
{
    internal const int MaxSearchReplyBytes = 10 * 1024 * 1024;
    internal const int MaxMcpReplyBytes = 1024 * 1024;
    internal SshTarget Target { get; private set; } = target;
    /// <summary>Target 中请求的方案；实际运行的方案见 <see cref="ActualBackend"/>。</summary>
    internal SshBackend RequestedBackend => Target.Backend;
    /// <summary>当前会话实际使用的工作进程方案（Native 失败回退后为 Python）。</summary>
    internal SshBackend ActualBackend => session.Backend;
    internal bool FellBackToPython => RequestedBackend == SshBackend.Native && ActualBackend == SshBackend.Python;
    /// <summary>远端工作进程报告的版本（连接时已与客户端期望版本核对，旧版本会触发重新上传）。</summary>
    internal string? WorkerVersion => session.WorkerVersion;
    public string FilePath => Target.DisplayPath;
    public long FileSize { get; private set; }
    public long LineCount { get; private set; }
    public long MemoryUsage => MemoryStatus?.ProcessBytes ?? 0;
    internal bool IsConnected => session.IsConnected;
    internal SshMemoryStatus? MemoryStatus => IsConnected ? session.MemoryStatus : null;
    internal Task RefreshMemoryStatusAsync() => session.RefreshMemoryStatusAsync();
    public LogTextEncoding EncodingKind { get; private set; }
    internal long MatchCount { get; private set; }
    internal int ReturnedCount { get; private set; }
    internal bool HasMoreSearchResults => _searchQuery is not null && ReturnedCount < MatchCount;
    private LogQuery? _searchQuery;
    private long _lastReturnedLine;
    private long _searchedThrough;
    private bool _lastLineMatched;

    internal static async Task<SshLogDocument> OpenAsync(SshTarget target, LogTextEncoding encoding, CancellationToken token = default)
    {
        // 连接层已处理 Native 启动失败时的 Python 回退；这里再处理 Native 已连接但打开失败的情况。
        // 回退文档仍保留原 Target（请求 Native），实际方案由会话的 ActualBackend 反映，重连时仍先试 Native。
        var session = await SshSession.ConnectAsync(target.ConfigPath, target.Host, token, target.Backend).ConfigureAwait(false);
        var document = new SshLogDocument(target, session);
        try
        {
            await document.OpenAsync(encoding, token).ConfigureAwait(false);
            return document;
        }
        catch (Exception) when (token.IsCancellationRequested) { document.Dispose(); throw; }
        catch (Exception) when (target.Backend == SshBackend.Native && session.Backend == SshBackend.Native)
        {
            document.Dispose();
            var fallbackSession = await SshSession.ConnectAsync(target.ConfigPath, target.Host, token, SshBackend.Python).ConfigureAwait(false);
            var fallback = new SshLogDocument(target, fallbackSession);
            try
            {
                await fallback.OpenAsync(encoding, token).ConfigureAwait(false);
                return fallback;
            }
            catch { fallback.Dispose(); throw; }
        }
        catch { document.Dispose(); throw; }
    }

    internal async Task OpenAsync(LogTextEncoding encoding, CancellationToken token)
    {
        var metadata = await session.RequestAsync("open", new { path = Target.Path, encoding = encoding == LogTextEncoding.Gbk ? "gbk" : "utf8" }, token).ConfigureAwait(false);
        Target = Target with { Path = metadata.GetProperty("path").GetString()! };
        FileSize = metadata.GetProperty("fileSize").GetInt64();
        LineCount = metadata.GetProperty("lineCount").GetInt64();
        EncodingKind = encoding;
    }

    public async Task<LogPage> ReadPageAsync(long startLineNumber, int maxLines, CancellationToken cancellationToken)
    {
        var page = await session.RequestAsync("read", new { startLine = startLineNumber, maxLines = Math.Clamp(maxLines, 1, 2000) }, cancellationToken).ConfigureAwait(false);
        return page.Deserialize<LogPage>(SshSession.JsonOptions)!;
    }

    public async Task<LogFileDocument.AppendResult> RefreshAsync()
    {
        var data = await session.RequestAsync("refresh", new { }).ConfigureAwait(false);
        var result = data.Deserialize<LogFileDocument.AppendResult>(SshSession.JsonOptions);
        if (!result.IsTruncated)
        {
            FileSize = result.NewFileSize;
            LineCount = result.NewLineCount;
        }
        else _searchQuery = null;
        return result;
    }

    private Task<JsonElement> RequestSearchAsync(LogQuery query, long startLine, int? maxResults, bool pageOnly,
        CancellationToken token, IProgress<LogSearchProgress>? progress = null, int before = 0, int after = 0,
        int maxReplyBytes = MaxSearchReplyBytes) =>
        session.RequestAsync("search", new
        {
            pattern = query.Pattern ?? "", query.UseRegex, query.CaseSensitive, includes = query.IncludeAny,
            query.IncludeAll, excludes = query.Exclude, startLine, query.EndLine, maxResults, maxReplyBytes,
            pageOnly, before, after
        }, token, progress);

    private static LogSearchResult[] ReadSearchResults(JsonElement data) =>
        data.GetProperty("results").EnumerateArray().Select(item => new LogSearchResult(
            item.GetProperty("lineNumber").GetInt64(), item.GetProperty("offset").GetInt64(), item.GetProperty("text").GetString()!)).ToArray();

    internal async Task<(long MatchCount, int ReturnedMatchCount, IReadOnlyList<LogQueryLine> Lines, bool ContextTruncated)> SearchWithContextAsync(
        LogQuery query, int maxResults, int before, int after, CancellationToken token)
    {
        var data = await RequestSearchAsync(query, query.StartLine, maxResults, pageOnly: false, token,
            before: before, after: after, maxReplyBytes: MaxMcpReplyBytes).ConfigureAwait(false);
        var results = ReadSearchResults(data);
        var lines = results.Select(result => new LogQueryLine(result.LineNumber, result.Text, IsMatch: true));
        if (data.TryGetProperty("context", out var context))
            lines = lines.Concat(context.Deserialize<LogQueryLine[]>(SshSession.JsonOptions)!).OrderBy(line => line.LineNumber);
        return (data.GetProperty("matchCount").GetInt64(), results.Length, lines.ToArray(),
            data.TryGetProperty("contextTruncated", out var limited) && limited.GetBoolean());
    }

    private void AdvanceSearchPage(LogSearchResult[] results)
    {
        ReturnedCount += results.Length;
        if (results.Length > 0) _lastReturnedLine = results[^1].LineNumber;
    }

    internal async Task<IReadOnlyList<LogSearchResult>> LoadNextSearchPageAsync(CancellationToken token)
    {
        if (_searchQuery is not { } query || !HasMoreSearchResults) return [];
        var data = await RequestSearchAsync(query, _lastReturnedLine + 1, maxResults: null, pageOnly: true, token).ConfigureAwait(false);
        var results = ReadSearchResults(data);
        if (results.Length == 0 || ReturnedCount + results.LongLength > MatchCount)
            throw new IOException(Loc.S.SshSearchChanged);
        AdvanceSearchPage(results);
        return results;
    }

    private async Task<LogSearchSummary> SearchCoreAsync(LogQuery query, long startLine,
        Action<IReadOnlyList<LogSearchResult>> onBatch, IProgress<LogSearchProgress>? progress, CancellationToken token, bool incremental = false)
    {
        if (!incremental)
        {
            _searchQuery = null;
            MatchCount = ReturnedCount = 0;
            _lastReturnedLine = 0;
        }

        // Keep the loaded results contiguous when live refresh finds matches beyond an unloaded page.
        int? maxResults = incremental && HasMoreSearchResults ? 0 : null;
        var data = await RequestSearchAsync(query, startLine, maxResults, pageOnly: false, token, progress).ConfigureAwait(false);
        var results = ReadSearchResults(data);
        if (incremental && _lastReturnedLine == startLine)
        {
            ReturnedCount--;
            _lastReturnedLine = startLine - 1;
        }
        MatchCount = (incremental && startLine == Math.Max(1, _searchedThrough) ? MatchCount - (_lastLineMatched ? 1 : 0) : 0)
            + data.GetProperty("matchCount").GetInt64();
        _searchedThrough = LineCount;
        _lastLineMatched = data.GetProperty("lastLineMatched").GetBoolean();
        _searchQuery = query;
        AdvanceSearchPage(results);
        onBatch(results);
        return new LogSearchSummary(MatchCount);
    }

    public Task<LogSearchSummary> SearchAsync(string pattern, bool useRegex, bool caseSensitive,
        Action<IReadOnlyList<LogSearchResult>> onBatch, IProgress<LogSearchProgress>? progress, CancellationToken cancellationToken) =>
        SearchCoreAsync(new LogQuery { Pattern = pattern, UseRegex = useRegex, CaseSensitive = caseSensitive }, 1, onBatch, progress, cancellationToken);

    public Task<LogSearchSummary> AdvancedSearchAsync(IReadOnlyList<string> includeTerms, IReadOnlyList<string> excludeTerms,
        bool caseSensitive, Action<IReadOnlyList<LogSearchResult>> onBatch, IProgress<LogSearchProgress>? progress, CancellationToken cancellationToken) =>
        SearchCoreAsync(new LogQuery { IncludeAny = includeTerms.ToArray(), Exclude = excludeTerms.ToArray(), CaseSensitive = caseSensitive },
            1, onBatch, progress, cancellationToken);

    public Task<LogSearchSummary> SearchLinesAsync(long firstLineNumber, string pattern, bool useRegex, bool caseSensitive,
        Action<IReadOnlyList<LogSearchResult>> onBatch, CancellationToken cancellationToken) =>
        SearchCoreAsync(new LogQuery { Pattern = pattern, UseRegex = useRegex, CaseSensitive = caseSensitive },
            firstLineNumber, onBatch, null, cancellationToken, incremental: true);

    public Task<LogSearchSummary> AdvancedSearchLinesAsync(long firstLineNumber, IReadOnlyList<string> includeTerms,
        IReadOnlyList<string> excludeTerms, bool caseSensitive, Action<IReadOnlyList<LogSearchResult>> onBatch, CancellationToken cancellationToken) =>
        SearchCoreAsync(new LogQuery { IncludeAny = includeTerms.ToArray(), Exclude = excludeTerms.ToArray(), CaseSensitive = caseSensitive },
            firstLineNumber, onBatch, null, cancellationToken, incremental: true);

    public void Dispose() => session.Dispose();
}
