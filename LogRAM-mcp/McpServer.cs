using System.Diagnostics;
using System.Text;
using System.Text.Json;
using LogRAM;

namespace LogRAM.Mcp;

internal sealed class McpServer(string? sshConfigPath = null) : IDisposable
{
    private const string LatestProtocolVersion = "2025-11-25";
    private const int MaxTerms = 32;
    private const int MaxTermLength = 8192;
    private readonly Dictionary<string, ILogDocument> _documents = new(StringComparer.Ordinal);
    private readonly JsonSerializerOptions _jsonOptions = new() { PropertyNamingPolicy = JsonNamingPolicy.CamelCase };

    private static readonly JsonElement Tools = JsonDocument.Parse(
        """
        {
          "tools": [
            {
              "name": "search_log",
              "title": "Search a large log",
              "description": "Searches a local or SSH log. The log is indexed on first use and remains cached for later calls. query is ANDed with include_any/include_all/exclude. Use small context and max_results first, then read_log for follow-up. SSH replies may include fewer lines due to the transfer budget.",
              "inputSchema": {
                "type": "object",
                "properties": {
                  "path": { "type": "string", "description": "Local log path or ssh://<OpenSSH host alias>/<absolute Linux path>." },
                  "query": { "type": "string", "description": "Plain text query, or a regex when regex=true." },
                  "include_any": { "type": "array", "items": { "type": "string" }, "maxItems": 32, "description": "At least one term must occur (OR)." },
                  "include_all": { "type": "array", "items": { "type": "string" }, "maxItems": 32, "description": "Every term must occur (AND)." },
                  "exclude": { "type": "array", "items": { "type": "string" }, "maxItems": 32, "description": "No term may occur (NOT)." },
                  "regex": { "type": "boolean", "default": false, "description": "Treat query as a regular expression." },
                  "case_sensitive": { "type": "boolean", "default": false },
                  "before": { "type": "integer", "minimum": 0, "maximum": 200, "default": 0, "description": "Context lines before each match." },
                  "after": { "type": "integer", "minimum": 0, "maximum": 200, "default": 0, "description": "Context lines after each match." },
                  "max_results": { "type": "integer", "minimum": 1, "maximum": 1000, "default": 100, "description": "Maximum matches returned; match_count still reports the total." },
                  "start_line": { "type": "integer", "minimum": 1, "default": 1 },
                  "end_line": { "type": "integer", "minimum": 1 },
                  "encoding": { "type": "string", "enum": ["utf8", "gbk"], "default": "utf8" },
                  "refresh": { "type": "boolean", "default": false, "description": "Read content appended since this path was cached." }
                },
                "required": ["path"],
                "additionalProperties": false
              },
              "annotations": { "readOnlyHint": true, "destructiveHint": false, "idempotentHint": true, "openWorldHint": true }
            },
            {
              "name": "read_log",
              "title": "Read log lines",
              "description": "Reads a bounded line range from a local or SSH log. If the SSH transfer budget is reached, continue at the line after the last returned line.",
              "inputSchema": {
                "type": "object",
                "properties": {
                  "path": { "type": "string", "description": "Local log path or ssh://<OpenSSH host alias>/<absolute Linux path>." },
                  "start_line": { "type": "integer", "minimum": 1 },
                  "line_count": { "type": "integer", "minimum": 1, "maximum": 2000, "default": 100 },
                  "encoding": { "type": "string", "enum": ["utf8", "gbk"], "default": "utf8" },
                  "refresh": { "type": "boolean", "default": false }
                },
                "required": ["path", "start_line"],
                "additionalProperties": false
              },
              "annotations": { "readOnlyHint": true, "destructiveHint": false, "idempotentHint": true, "openWorldHint": true }
            },
            {
              "name": "list_open_logs",
              "title": "List cached logs",
              "description": "Lists cached log paths and their memory usage. For an SSH log, its memory usage refers to the remote worker.",
              "inputSchema": { "type": "object", "additionalProperties": false },
              "annotations": { "readOnlyHint": true, "destructiveHint": false, "idempotentHint": true, "openWorldHint": false }
            },
            {
              "name": "close_log",
              "title": "Release cached log memory",
              "description": "Releases one cached log, or every cached log when path is omitted. This never changes the log file.",
              "inputSchema": {
                "type": "object",
                "properties": { "path": { "type": "string" } },
                "additionalProperties": false
              },
              "annotations": { "readOnlyHint": true, "destructiveHint": false, "idempotentHint": true, "openWorldHint": false }
            }
          ]
        }
        """).RootElement.Clone();

    public async Task<int> RunAsync()
    {
        Console.InputEncoding = Encoding.UTF8;
        Console.OutputEncoding = new UTF8Encoding(false);

        // ponytail: serial requests keep LogFileDocument refresh/search thread-safe; add per-document locks only if concurrent clients appear.
        while (await Console.In.ReadLineAsync() is { } line)
        {
            if (string.IsNullOrWhiteSpace(line))
            {
                continue;
            }

            await HandleMessageAsync(line);
        }

        return 0;
    }

    private async Task HandleMessageAsync(string message)
    {
        JsonElement id = default;
        var hasId = false;
        try
        {
            using var json = JsonDocument.Parse(message);
            var root = json.RootElement;
            if (root.ValueKind == JsonValueKind.Object)
            {
                hasId = root.TryGetProperty("id", out id);
            }

            if (root.ValueKind != JsonValueKind.Object ||
                !root.TryGetProperty("jsonrpc", out var jsonrpc) ||
                jsonrpc.GetString() != "2.0" ||
                !root.TryGetProperty("method", out var methodElement) ||
                methodElement.ValueKind != JsonValueKind.String)
            {
                throw new RpcException(-32600, "Invalid Request");
            }

            if (!hasId)
            {
                return;
            }

            var method = methodElement.GetString();
            object result = method switch
            {
                "initialize" => Initialize(root),
                "ping" => new { },
                "tools/list" => Tools,
                "tools/call" => await CallToolAsync(root),
                _ => throw new RpcException(-32601, $"Method not found: {method}")
            };
            await WriteAsync(new { jsonrpc = "2.0", id = id.Clone(), result });
        }
        catch (JsonException ex)
        {
            await WriteErrorAsync(hasId ? id.Clone() : null, -32700, ex.Message);
        }
        catch (RpcException ex)
        {
            await WriteErrorAsync(hasId ? id.Clone() : null, ex.Code, ex.Message);
        }
        catch (Exception ex)
        {
            await WriteErrorAsync(hasId ? id.Clone() : null, -32603, ex.Message);
        }
    }

    private static object Initialize(JsonElement request)
    {
        var requested = request.TryGetProperty("params", out var parameters) &&
                        parameters.TryGetProperty("protocolVersion", out var version) &&
                        version.ValueKind == JsonValueKind.String
            ? version.GetString()
            : null;
        var supported = requested is "2024-11-05" or "2025-03-26" or "2025-06-18" or LatestProtocolVersion
            ? requested
            : LatestProtocolVersion;

        return new
        {
            protocolVersion = supported,
            capabilities = new { tools = new { listChanged = false } },
            serverInfo = new
            {
                name = "logram",
                title = "LogRAM MCP",
                version = typeof(McpServer).Assembly.GetName().Version?.ToString(3) ?? "unknown",
                description = "Fast in-memory search and bounded reads for large local and SSH logs."
            },
            instructions = "search_log and read_log reuse cached local logs and SSH sessions. Use ssh://<host-alias>/<path> for a remote log. Prefer max_results <= 100 and narrow context. Call close_log when the log is no longer needed."
        };
    }

    private async Task<object> CallToolAsync(JsonElement request)
    {
        if (!request.TryGetProperty("params", out var parameters) ||
            !parameters.TryGetProperty("name", out var nameElement) ||
            nameElement.ValueKind != JsonValueKind.String)
        {
            throw new RpcException(-32602, "tools/call requires params.name.");
        }

        var name = nameElement.GetString()!;
        var arguments = parameters.TryGetProperty("arguments", out var value) && value.ValueKind == JsonValueKind.Object
            ? value
            : default;

        try
        {
            object data = name switch
            {
                "search_log" => await SearchLogAsync(arguments),
                "read_log" => await ReadLogAsync(arguments),
                "list_open_logs" => ListOpenLogs(),
                "close_log" => CloseLog(arguments),
                _ => throw new RpcException(-32602, $"Unknown tool: {name}")
            };
            var text = JsonSerializer.Serialize(data, _jsonOptions);
            return new { content = new[] { new { type = "text", text } }, isError = false };
        }
        catch (RpcException)
        {
            throw;
        }
        catch (Exception ex)
        {
            return new
            {
                content = new[] { new { type = "text", text = ex.Message } },
                isError = true
            };
        }
    }

    private async Task<object> SearchLogAsync(JsonElement arguments)
    {
        var path = RequiredString(arguments, "path", 32767);
        var encoding = GetEncoding(arguments);
        var query = new LogQuery
        {
            Pattern = OptionalString(arguments, "query", MaxTermLength),
            IncludeAny = GetStrings(arguments, "include_any"),
            IncludeAll = GetStrings(arguments, "include_all"),
            Exclude = GetStrings(arguments, "exclude"),
            UseRegex = GetBool(arguments, "regex"),
            CaseSensitive = GetBool(arguments, "case_sensitive"),
            StartLine = GetLong(arguments, "start_line", 1, 1, long.MaxValue),
            EndLine = GetNullableLong(arguments, "end_line", 1, long.MaxValue)
        };
        if (query.UseRegex && query.Pattern is null)
        {
            throw new ArgumentException("regex=true requires query.");
        }
        if (query.Pattern is null && query.IncludeAny.Count == 0 && query.IncludeAll.Count == 0 && query.Exclude.Count == 0)
        {
            throw new ArgumentException("At least one query, include, or exclude term is required.");
        }
        if (query.EndLine < query.StartLine)
        {
            throw new ArgumentException("end_line must be at least start_line.");
        }

        var before = GetInt(arguments, "before", 0, 0, 200);
        var after = GetInt(arguments, "after", 0, 0, 200);
        var maxResults = GetInt(arguments, "max_results", 100, 1, 1000);
        var (document, resolvedPath, cacheHit, refreshed) = await GetDocumentAsync(path, encoding, GetBool(arguments, "refresh"));
        var stopwatch = Stopwatch.StartNew();
        long matchCount;
        int returnedMatchCount;
        IReadOnlyList<LogQueryLine> lines;
        var contextTruncated = false;
        if (document is SshLogDocument remote)
        {
            (matchCount, returnedMatchCount, lines, contextTruncated) = await remote.SearchWithContextAsync(query, maxResults, before, after, default);
            stopwatch.Stop();
        }
        else
        {
            var local = (LogFileDocument)document;
            var matchLines = new List<long>(maxResults);
            matchCount = await LogQueryEngine.SearchAsync(local, query, result =>
            {
                if (matchLines.Count < maxResults)
                {
                    matchLines.Add(result.LineNumber);
                }
            }, CancellationToken.None);
            stopwatch.Stop();
            returnedMatchCount = matchLines.Count;
            lines = LogQueryEngine.ReadContext(local, matchLines, before, after);
        }

        return new
        {
            path = resolvedPath,
            encoding = EncodingName(document.EncodingKind),
            sshBackend = document is SshLogDocument sshDocument ? sshDocument.ActualBackend.ToString().ToLowerInvariant() : null,
            sshWorkerVersion = document is SshLogDocument remoteDocument ? remoteDocument.WorkerVersion : null,
            document.FileSize,
            document.LineCount,
            cacheHit,
            refreshed,
            elapsedMs = stopwatch.ElapsedMilliseconds,
            matchCount,
            returnedMatchCount,
            truncated = matchCount > returnedMatchCount || contextTruncated,
            lines
        };
    }

    private async Task<object> ReadLogAsync(JsonElement arguments)
    {
        var path = RequiredString(arguments, "path", 32767);
        var startLine = RequiredLong(arguments, "start_line", 1, long.MaxValue);
        var lineCount = GetInt(arguments, "line_count", 100, 1, 2000);
        var (document, resolvedPath, cacheHit, refreshed) = await GetDocumentAsync(path, GetEncoding(arguments), GetBool(arguments, "refresh"));
        var page = await document.ReadPageAsync(startLine, lineCount, default);
        return new
        {
            path = resolvedPath,
            encoding = EncodingName(document.EncodingKind),
            sshBackend = document is SshLogDocument sshDocument ? sshDocument.ActualBackend.ToString().ToLowerInvariant() : null,
            sshWorkerVersion = document is SshLogDocument remoteDocument ? remoteDocument.WorkerVersion : null,
            document.FileSize,
            document.LineCount,
            cacheHit,
            refreshed,
            requestedStartLine = startLine,
            lines = page.Lines
        };
    }

    private object ListOpenLogs()
    {
        return new
        {
            count = _documents.Count,
            memoryUsage = _documents.Values.OfType<LogFileDocument>().Sum(document => document.MemoryUsage),
            logs = _documents.Select(entry => new
            {
                path = entry.Value is SshLogDocument ? entry.Key : entry.Value.FilePath,
                encoding = EncodingName(entry.Value.EncodingKind),
                sshBackend = entry.Value is SshLogDocument sshDocument ? sshDocument.ActualBackend.ToString().ToLowerInvariant() : null,
                sshWorkerVersion = entry.Value is SshLogDocument remoteDocument ? remoteDocument.WorkerVersion : null,
                entry.Value.FileSize,
                entry.Value.LineCount,
                entry.Value.MemoryUsage
            }).ToArray()
        };
    }

    private object CloseLog(JsonElement arguments)
    {
        var path = OptionalString(arguments, "path", 32767);
        if (path is null)
        {
            var count = _documents.Count;
            foreach (var document in _documents.Values)
            {
                document.Dispose();
            }

            _documents.Clear();
            return new { closed = count };
        }

        var (key, _, _) = ResolvePath(path);
        if (!_documents.Remove(key, out var removed))
        {
            return new { closed = 0 };
        }

        removed.Dispose();
        return new { closed = 1 };
    }

    private async Task<(ILogDocument Document, string Path, bool CacheHit, bool Refreshed)> GetDocumentAsync(
        string path,
        LogTextEncoding encoding,
        bool refresh)
    {
        var (key, fullPath, target) = ResolvePath(path);
        if (_documents.TryGetValue(key, out var document))
        {
            if (document.EncodingKind == encoding && document is not SshLogDocument { IsConnected: false })
            {
                var resultPath = target is null ? document.FilePath : fullPath;
                if (!refresh)
                {
                    return (document, resultPath, true, false);
                }

                try
                {
                    var append = await document.RefreshAsync();
                    if (!append.IsTruncated)
                    {
                        return (document, resultPath, true, append.HasNewContent);
                    }
                }
                catch (IOException) when (document is SshLogDocument { IsConnected: false }) { }
            }

            document.Dispose();
            _documents.Remove(key);
        }

        document = target is null
            ? LogFileDocument.Open(fullPath, encoding)
            : await SshLogDocument.OpenAsync(target, encoding);
        _documents.Add(key, document);
        return (document, target is null ? document.FilePath : fullPath, false, refresh);
    }

    private (string Key, string Path, SshTarget? Target) ResolvePath(string path)
    {
        if (!path.StartsWith("ssh://", StringComparison.OrdinalIgnoreCase))
        {
            var fullPath = Path.GetFullPath(Environment.ExpandEnvironmentVariables(path));
            return (fullPath.ToUpperInvariant(), fullPath, null);
        }

        if (!SshTarget.TryParseUri(path, out var target, allowWindowsPath: false) || target.Host.StartsWith('-') ||
            target.Host.Any(ch => !char.IsAsciiLetterOrDigit(ch) && ch is not ('.' or '-' or '_')) || target.Path.Contains('\0'))
        {
            throw new ArgumentException("Use ssh://<host-alias>/<absolute Linux path> with an OpenSSH alias using letters, digits, '.', '-' or '_'.");
        }

        // The returned URI is also the lookup key. Linux file names are case-sensitive.
        return (target.DisplayPath, target.DisplayPath, target with
        {
            ConfigPath = sshConfigPath ?? target.ConfigPath,
            Backend = SshConfig.BackendFromEnvironment
        });
    }

    private static string RequiredString(JsonElement arguments, string name, int maxLength)
    {
        return OptionalString(arguments, name, maxLength) ?? throw new ArgumentException($"{name} is required.");
    }

    private static string? OptionalString(JsonElement arguments, string name, int maxLength)
    {
        if (arguments.ValueKind != JsonValueKind.Object || !arguments.TryGetProperty(name, out var value) || value.ValueKind == JsonValueKind.Null)
        {
            return null;
        }

        if (value.ValueKind != JsonValueKind.String || string.IsNullOrWhiteSpace(value.GetString()))
        {
            throw new ArgumentException($"{name} must be a non-empty string.");
        }

        var text = value.GetString()!;
        if (text.Length > maxLength)
        {
            throw new ArgumentException($"{name} is too long (maximum {maxLength} characters).");
        }

        return text;
    }

    private static string[] GetStrings(JsonElement arguments, string name)
    {
        if (arguments.ValueKind != JsonValueKind.Object || !arguments.TryGetProperty(name, out var value))
        {
            return Array.Empty<string>();
        }

        if (value.ValueKind != JsonValueKind.Array || value.GetArrayLength() > MaxTerms)
        {
            throw new ArgumentException($"{name} must be an array with at most {MaxTerms} strings.");
        }

        return value.EnumerateArray().Select(item =>
        {
            if (item.ValueKind != JsonValueKind.String || string.IsNullOrWhiteSpace(item.GetString()) || item.GetString()!.Length > MaxTermLength)
            {
                throw new ArgumentException($"Each {name} item must be a non-empty string up to {MaxTermLength} characters.");
            }

            return item.GetString()!;
        }).ToArray();
    }

    private static bool GetBool(JsonElement arguments, string name)
    {
        if (arguments.ValueKind != JsonValueKind.Object || !arguments.TryGetProperty(name, out var value))
        {
            return false;
        }

        return value.ValueKind switch
        {
            JsonValueKind.True => true,
            JsonValueKind.False => false,
            _ => throw new ArgumentException($"{name} must be a boolean.")
        };
    }

    private static int GetInt(JsonElement arguments, string name, int defaultValue, int minimum, int maximum)
    {
        if (arguments.ValueKind != JsonValueKind.Object || !arguments.TryGetProperty(name, out var value))
        {
            return defaultValue;
        }

        if (!value.TryGetInt32(out var result) || result < minimum || result > maximum)
        {
            throw new ArgumentException($"{name} must be between {minimum} and {maximum}.");
        }

        return result;
    }

    private static long GetLong(JsonElement arguments, string name, long defaultValue, long minimum, long maximum)
    {
        if (arguments.ValueKind != JsonValueKind.Object || !arguments.TryGetProperty(name, out var value))
        {
            return defaultValue;
        }

        if (!value.TryGetInt64(out var result) || result < minimum || result > maximum)
        {
            throw new ArgumentException($"{name} must be between {minimum} and {maximum}.");
        }

        return result;
    }

    private static long RequiredLong(JsonElement arguments, string name, long minimum, long maximum)
    {
        if (arguments.ValueKind != JsonValueKind.Object || !arguments.TryGetProperty(name, out _))
        {
            throw new ArgumentException($"{name} is required.");
        }

        return GetLong(arguments, name, minimum, minimum, maximum);
    }

    private static long? GetNullableLong(JsonElement arguments, string name, long minimum, long maximum)
    {
        return arguments.ValueKind == JsonValueKind.Object && arguments.TryGetProperty(name, out _)
            ? GetLong(arguments, name, minimum, minimum, maximum)
            : null;
    }

    private static LogTextEncoding GetEncoding(JsonElement arguments)
    {
        var value = OptionalString(arguments, "encoding", 8)?.ToLowerInvariant();
        return value switch
        {
            null or "utf8" or "utf-8" => LogTextEncoding.Utf8,
            "gbk" or "gb2312" or "gb18030" => LogTextEncoding.Gbk,
            _ => throw new ArgumentException("encoding must be utf8 or gbk.")
        };
    }

    private static string EncodingName(LogTextEncoding encoding) => encoding == LogTextEncoding.Gbk ? "gbk" : "utf8";

    private async Task WriteAsync(object message)
    {
        await Console.Out.WriteLineAsync(JsonSerializer.Serialize(message, _jsonOptions));
        await Console.Out.FlushAsync();
    }

    private Task WriteErrorAsync(JsonElement? id, int code, string message)
    {
        return WriteAsync(new { jsonrpc = "2.0", id, error = new { code, message } });
    }

    public void Dispose()
    {
        foreach (var document in _documents.Values)
        {
            document.Dispose();
        }

        _documents.Clear();
    }

    internal static async Task<int> SelfTestAsync()
    {
        var path = Path.Combine(Path.GetTempPath(), $"logram-mcp-{Guid.NewGuid():N}.log");
        try
        {
            await File.WriteAllLinesAsync(path,
            [
                "starting request id=42",
                "warning request id=42 retry=1",
                "error request id=42 code=500",
                "错误 request id=42 code=501",
                "error request id=7 ignored"
            ], new UTF8Encoding(false));

            {
                using var document = LogFileDocument.Open(path, LogTextEncoding.Utf8);
                var matches = new List<long>();
                var count = await LogQueryEngine.SearchAsync(document, new LogQuery
                {
                    IncludeAny = ["error", "warning"],
                    IncludeAll = ["id=42"],
                    Exclude = ["retry"]
                }, result => matches.Add(result.LineNumber), CancellationToken.None);
                var context = LogQueryEngine.ReadContext(document, matches, 1, 0);
                if (count != 1 || matches is not [3] || context.Count != 2 || !context[^1].IsMatch)
                {
                    throw new InvalidOperationException("Query/context self-test failed.");
                }

                var unicodeMatches = new List<long>();
                var unicodeCount = await LogQueryEngine.SearchAsync(document, new LogQuery
                {
                    IncludeAny = ["错误", "warning"],
                    IncludeAll = ["id=42"],
                    Exclude = ["retry"]
                }, result => unicodeMatches.Add(result.LineNumber), CancellationToken.None);
                if (unicodeCount != 1 || unicodeMatches is not [4])
                {
                    throw new InvalidOperationException("Unicode multi-term self-test failed.");
                }
            }

            using var server = new McpServer();
            var first = await server.GetDocumentAsync(path, LogTextEncoding.Utf8, refresh: false);
            await File.AppendAllTextAsync(path, "appended line\n", new UTF8Encoding(false));
            var second = await server.GetDocumentAsync(path, LogTextEncoding.Utf8, refresh: true);
            if (first.CacheHit || !second.CacheHit || !second.Refreshed || !ReferenceEquals(first.Document, second.Document) || second.Document.LineCount != 6)
            {
                throw new InvalidOperationException("Persistent cache/refresh self-test failed.");
            }

            if (Environment.GetEnvironmentVariable("LOGRAM_SSH_TEST_CONFIG") is { } config)
            {
                var host = Environment.GetEnvironmentVariable("LOGRAM_SSH_TEST_HOST")!;
                var remotePath = Environment.GetEnvironmentVariable("LOGRAM_SSH_TEST_PATH")!;
                await SshSelfTestAsync(config, $"ssh://{host}{remotePath}");
            }

            Console.WriteLine("LogRAM MCP self-test passed.");
            return 0;
        }
        finally
        {
            File.Delete(path);
        }
    }

    private static async Task SshSelfTestAsync(string config, string path)
    {
        using var server = new McpServer(config);

        async Task<JsonElement> CallAsync(string name, object arguments)
        {
            var request = JsonSerializer.SerializeToElement(new { @params = new { name, arguments } });
            var response = JsonSerializer.SerializeToElement(await server.CallToolAsync(request));
            var text = response.GetProperty("content")[0].GetProperty("text").GetString()!;
            if (response.GetProperty("isError").GetBoolean()) throw new InvalidOperationException(text);
            return JsonSerializer.Deserialize<JsonElement>(text);
        }

        var search = await CallAsync("search_log", new
        {
            path, query = "^(error|warning)", regex = true, include_all = new[] { "id=42", "code=500" },
            exclude = new[] { "retry" }, start_line = 2, end_line = 5, max_results = 1, before = 1, after = 1
        });
        var lines = search.GetProperty("lines");
        if (search.GetProperty("path").GetString() != path ||
            search.GetProperty("sshBackend").GetString() is not ("native" or "python") ||
            search.GetProperty("sshWorkerVersion").GetString() != SshSession.ExpectedWorkerVersion ||
            search.GetProperty("cacheHit").GetBoolean() ||
            search.GetProperty("matchCount").GetInt64() != 2 || search.GetProperty("returnedMatchCount").GetInt32() != 1 ||
            !search.GetProperty("truncated").GetBoolean() || lines.GetArrayLength() != 3 ||
            lines[0].GetProperty("lineNumber").GetInt64() != 1 || lines[0].GetProperty("isMatch").GetBoolean() ||
            lines[1].GetProperty("lineNumber").GetInt64() != 2 || !lines[1].GetProperty("isMatch").GetBoolean() ||
            lines[2].GetProperty("lineNumber").GetInt64() != 3 || lines[2].GetProperty("isMatch").GetBoolean())
        {
            throw new InvalidOperationException("SSH MCP search and context self-test failed.");
        }

        var read = await CallAsync("read_log", new { path, start_line = 4, line_count = 1, refresh = true });
        if (!read.GetProperty("cacheHit").GetBoolean() || read.GetProperty("refreshed").GetBoolean() ||
            read.GetProperty("lines")[0].GetProperty("text").GetString() != "warning id=42 code=500")
        {
            throw new InvalidOperationException("SSH MCP read and cache self-test failed.");
        }

        ((SshLogDocument)server._documents[path]).Dispose();
        var reopened = await CallAsync("read_log", new { path, start_line = 4, line_count = 1 });
        var listed = await CallAsync("list_open_logs", new { });
        var active = (SshLogDocument)server._documents[path];
        if (reopened.GetProperty("cacheHit").GetBoolean() || listed.GetProperty("count").GetInt32() != 1 ||
            listed.GetProperty("logs")[0].GetProperty("path").GetString() != path || !active.IsConnected)
        {
            throw new InvalidOperationException("SSH MCP reconnection and listing self-test failed.");
        }

        var closed = await CallAsync("close_log", new { path });
        if (closed.GetProperty("closed").GetInt32() != 1 || active.IsConnected || server._documents.Count != 0)
        {
            throw new InvalidOperationException("SSH MCP session cleanup self-test failed.");
        }

        Console.WriteLine("PASS: MCP SSH search, context, cache, reconnect and cleanup over OpenSSH.");
    }

    private sealed class RpcException(int code, string message) : Exception(message)
    {
        public int Code { get; } = code;
    }
}
