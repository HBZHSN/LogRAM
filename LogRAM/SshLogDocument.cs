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
    internal SshTarget Target { get; private set; } = target;
    public string FilePath => Target.DisplayPath;
    public long FileSize { get; private set; }
    public long LineCount { get; private set; }
    public long MemoryUsage => MemoryStatus?.ProcessBytes ?? 0;
    internal SshMemoryStatus? MemoryStatus => session.IsConnected ? session.MemoryStatus : null;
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
        var session = await SshSession.ConnectAsync(target.ConfigPath, target.Host, token).ConfigureAwait(false);
        var document = new SshLogDocument(target, session);
        try
        {
            await document.OpenAsync(encoding, token).ConfigureAwait(false);
            return document;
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
        var page = await session.RequestAsync("read", new { startLine = startLineNumber, maxLines = Math.Clamp(maxLines, 1, 500) }, cancellationToken).ConfigureAwait(false);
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

    private Task<JsonElement> RequestSearchAsync(LogQuery query, long startLine, int maxResults, bool pageOnly,
        CancellationToken token, IProgress<LogSearchProgress>? progress = null) =>
        session.RequestAsync("search", new
        {
            pattern = query.Pattern ?? "", query.UseRegex, query.CaseSensitive, includes = query.IncludeAny, excludes = query.Exclude,
            startLine, maxResults, pageOnly
        }, token, progress);

    private static LogSearchResult[] ReadSearchResults(JsonElement data) =>
        data.GetProperty("results").EnumerateArray().Select(item => new LogSearchResult(
            item.GetProperty("lineNumber").GetInt64(), item.GetProperty("offset").GetInt64(), item.GetProperty("text").GetString()!)).ToArray();

    private void AdvanceSearchPage(LogSearchResult[] results)
    {
        ReturnedCount += results.Length;
        if (results.Length > 0) _lastReturnedLine = results[^1].LineNumber;
    }

    internal async Task<IReadOnlyList<LogSearchResult>> LoadNextSearchPageAsync(CancellationToken token)
    {
        if (_searchQuery is not { } query || !HasMoreSearchResults) return [];
        var data = await RequestSearchAsync(query, _lastReturnedLine + 1, 1000, pageOnly: true, token).ConfigureAwait(false);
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
        var maxResults = incremental && HasMoreSearchResults ? 0 : 1000;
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
