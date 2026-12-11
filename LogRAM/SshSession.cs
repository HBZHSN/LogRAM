using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;

namespace LogRAM;

public enum SshBackend { Python, Native }

internal sealed record SshTarget(string ConfigPath, string Host, string Path, SshBackend Backend = SshBackend.Native)
{
    public string DisplayPath => $"ssh://{Host}{(Path.StartsWith('/') ? "" : "/")}{Path}";

    internal static bool TryParseUri(string value, out SshTarget target, bool allowWindowsPath = true)
    {
        target = default!;
        if (!value.StartsWith("ssh://", StringComparison.OrdinalIgnoreCase)) return false;
        var rest = value[6..];
        var slash = rest.IndexOf('/');
        if (slash <= 0 || slash >= rest.Length - 1) return false;
        var path = rest[slash..];
        if (allowWindowsPath && path.Length >= 3 && path[0] == '/' && path[2] == ':') path = path[1..];
        target = new SshTarget(SshConfig.DefaultPath, rest[..slash], path);
        return true;
    }
}

internal sealed record SshDirectoryEntry(string Name, string Path, bool IsDirectory, long Size)
{
    public string DisplayName => IsDirectory ? $"{Name}/" : $"{Name}  ({Size:n0} B)";
}

internal sealed record SshDirectory(string Path, string Parent, IReadOnlyList<SshDirectoryEntry> Entries, bool Limited, string Prefix);

internal sealed record SshMemoryStatus(long AvailableBytes, long ProcessBytes);

internal sealed class SshSession : IDisposable
{
    internal const string Bootstrap = "import base64,sys;exec(compile(base64.b64decode(sys.stdin.buffer.readline()),'<logram-ssh>','exec'))";
    internal static readonly JsonSerializerOptions JsonOptions = new() { PropertyNameCaseInsensitive = true, PropertyNamingPolicy = JsonNamingPolicy.CamelCase };
    private static readonly ConcurrentDictionary<string, string> WorkerHashes = new();
    private static readonly Lazy<string> DeploymentCommand = new(() =>
    {
        using var reader = new StreamReader(OpenResource("LogRAM.ssh_bootstrap.sh"));
        return "exec sh -c '" + reader.ReadToEnd().ReplaceLineEndings("\n").Replace("'", "'\\''") + "' logram ";
    });
    private readonly Process _process;
    private readonly SemaphoreSlim _requests = new(1, 1);
    private readonly SemaphoreSlim _writes = new(1, 1);
    private readonly CancellationTokenSource _closed = new();
    private readonly StringBuilder _errors = new();
    private long _nextId;
    private long _activeId;
    private int _disposed;
    private SshBackend _backend = SshBackend.Python;

    /// <summary>工作进程方案：Native 连接失败并回退成功时为 Python。</summary>
    internal SshBackend Backend => _backend;

    internal bool IsConnected
    {
        get
        {
            if (Volatile.Read(ref _disposed) != 0) return false;
            try { return !_process.HasExited; }
            catch (InvalidOperationException) { return false; }
        }
    }
    internal SshMemoryStatus? MemoryStatus { get; private set; }
    internal bool UploadedWorker { get; private set; }

    /// <summary>远端工作进程报告的版本；须与客户端 Core 程序集版本一致才算最新。</summary>
    internal string? WorkerVersion { get; private set; }

    internal static string ExpectedWorkerVersion =>
        typeof(SshSession).Assembly.GetName().Version?.ToString(3) ?? "unknown";

    internal async Task RefreshMemoryStatusAsync()
    {
        try { await RequestAsync("memory", new { }).ConfigureAwait(false); }
        catch { MemoryStatus = null; throw; }
    }

    private SshSession(ProcessStartInfo startInfo)
    {
        startInfo.UseShellExecute = false;
        startInfo.CreateNoWindow = true;
        startInfo.RedirectStandardInput = true;
        startInfo.RedirectStandardOutput = true;
        startInfo.RedirectStandardError = true;
        startInfo.StandardInputEncoding = new UTF8Encoding(false);
        startInfo.StandardOutputEncoding = Encoding.UTF8;
        startInfo.StandardErrorEncoding = Encoding.UTF8;
        _process = new Process { StartInfo = startInfo };
        _process.ErrorDataReceived += (_, e) =>
        {
            if (e.Data is null) return;
            lock (_errors)
            {
                _errors.AppendLine(e.Data);
                if (_errors.Length > 4096) _errors.Remove(0, _errors.Length - 4096);
            }
        };
        _process.Start();
        _process.BeginErrorReadLine();
    }

    internal static async Task<SshSession> ConnectAsync(string configPath, string host, CancellationToken token,
        SshBackend backend = SshBackend.Native)
    {
        if (string.IsNullOrWhiteSpace(host) || host.StartsWith('-') || host.IndexOfAny([' ', '\t', '\r', '\n', '\0']) >= 0)
            throw new ArgumentException(Loc.S.SshInvalidHost);
        if (backend == SshBackend.Python)
            return await ConnectOnceAsync(configPath, host, token, backend).ConfigureAwait(false);
        try
        {
            return await ConnectOnceAsync(configPath, host, token, backend).ConfigureAwait(false);
        }
        catch (Exception) when (token.IsCancellationRequested) { throw; }
        catch (Exception nativeError)
        {
            // Native 不可用（架构/glibc/缓存/启动失败等）时自动回退 Python；下次连接仍先试 Native。
            try
            {
                return await ConnectOnceAsync(configPath, host, token, SshBackend.Python).ConfigureAwait(false);
            }
            catch (Exception) when (token.IsCancellationRequested) { throw; }
            catch (Exception pythonError)
            {
                throw new IOException(Loc.S.SshConnectionFailed($"{nativeError.Message}\n{pythonError.Message}"), pythonError);
            }
        }

        static Task<SshSession> ConnectOnceAsync(string configPath, string host, CancellationToken token, SshBackend backend)
        {
            var startInfo = new ProcessStartInfo(OperatingSystem.IsWindows() ? "ssh.exe" : "ssh");
            foreach (var argument in new[] { "-T", "-F", System.IO.Path.GetFullPath(configPath),
                         "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "-o", "ServerAliveInterval=15",
                         "-o", "ServerAliveCountMax=2", "--", host,
                         DeploymentCommand.Value + (backend == SshBackend.Native ? "native" : "python") })
                startInfo.ArgumentList.Add(argument);
            return StartAsync(startInfo, token, backend);
        }
    }

    internal static async Task<SshSession> StartAsync(ProcessStartInfo startInfo, CancellationToken token, SshBackend? deployment = null)
    {
        var expected = ExpectedWorkerVersion;
        for (var attempt = 0; ; attempt++)
        {
            var session = await StartOnceAsync(startInfo, token, deployment, forceUpload: attempt > 0).ConfigureAwait(false);
            if (session.WorkerVersion == expected)
            {
                return session;
            }

            var staleVersion = session.WorkerVersion;
            session.Dispose();
            if (deployment is null || attempt >= 1)
            {
                throw new IOException($"Remote SSH worker version {staleVersion ?? "unknown"} is outdated; expected {expected}.");
            }

            // 远端缓存仍是旧工作进程（哈希核对后被替换或旧构建无版本报告）：重新连接并强制上传当前构建，下一轮再核对版本。
        }
    }

    private static async Task<SshSession> StartOnceAsync(ProcessStartInfo startInfo, CancellationToken token, SshBackend? deployment, bool forceUpload)
    {
        var session = new SshSession(startInfo) { _backend = deployment ?? SshBackend.Python };
        try
        {
            using var startup = CancellationTokenSource.CreateLinkedTokenSource(token, session._closed.Token);
            startup.CancelAfter(TimeSpan.FromSeconds(25));
            if (deployment is { } backend)
            {
                await session.DeployWorkerAsync(backend, startup, forceUpload).ConfigureAwait(false);
            }
            else
            {
                using var script = OpenResource("LogRAM.ssh_agent.py");
                using var bytes = new MemoryStream();
                await script.CopyToAsync(bytes, startup.Token).ConfigureAwait(false);
                await session.WriteStartupLineAsync(Convert.ToBase64String(bytes.ToArray()), startup.Token).ConfigureAwait(false);
            }
            var hello = await session.ReadAsync(startup.Token).ConfigureAwait(false);
            if (!hello.TryGetProperty("ready", out var ready) || ready.GetInt32() != 1)
                throw new IOException("Unsupported SSH worker response.");
            session.WorkerVersion = hello.TryGetProperty("version", out var version) && version.ValueKind == JsonValueKind.String
                ? version.GetString()
                : null;
            return session;
        }
        catch (Exception ex)
        {
            session.Dispose();
            if (token.IsCancellationRequested) throw new OperationCanceledException(token);
            throw new IOException(Loc.S.SshConnectionFailed(session.ErrorText(ex.Message)), ex);
        }
    }

    private async Task DeployWorkerAsync(SshBackend backend, CancellationTokenSource startup, bool forceUpload)
    {
        var token = startup.Token;
        var worker = await ReadLineAsync(token).ConfigureAwait(false);
        var resource = (backend, worker) switch
        {
            (SshBackend.Python, "python") => "LogRAM.ssh_agent.py",
            (SshBackend.Native, "linux-x64" or "linux-arm64") => "LogRAM.logram-ssh-" + worker,
            _ => throw new IOException("Unsupported SSH worker platform.")
        };
        var hash = WorkerHashes.GetOrAdd(resource, name =>
        {
            using var payload = OpenResource(name);
            return Convert.ToHexString(SHA256.HashData(payload)).ToLowerInvariant();
        });
        await WriteStartupLineAsync(forceUpload ? hash + " force" : hash, token).ConfigureAwait(false);
        switch (await ReadLineAsync(token).ConfigureAwait(false))
        {
            case "cached":
                return;
            case "upload":
                startup.CancelAfter(TimeSpan.FromMinutes(2));
                using (var payload = OpenResource(resource))
                {
                    await WriteStartupLineAsync(payload.Length.ToString(CultureInfo.InvariantCulture), token).ConfigureAwait(false);
                    var input = _process.StandardInput.BaseStream;
                    await payload.CopyToAsync(input, token).ConfigureAwait(false);
                    await input.FlushAsync(token).ConfigureAwait(false);
                }
                UploadedWorker = true;
                return;
            default:
                throw new IOException("Unsupported SSH worker deployment response.");
        }
    }

    private static Stream OpenResource(string name) =>
        typeof(SshSession).Assembly.GetManifestResourceStream(name)
        ?? throw new IOException(Loc.S.SshWorkerMissing(name));

    private async Task WriteStartupLineAsync(string value, CancellationToken token)
    {
        await _process.StandardInput.WriteAsync((value + "\n").AsMemory(), token).ConfigureAwait(false);
        await _process.StandardInput.FlushAsync(token).ConfigureAwait(false);
    }

    internal async Task<JsonElement> RequestAsync(string operation, object arguments, CancellationToken token = default,
        IProgress<LogSearchProgress>? progress = null)
    {
        using var linked = CancellationTokenSource.CreateLinkedTokenSource(token, _closed.Token);
        await _requests.WaitAsync(linked.Token).ConfigureAwait(false);
        var id = Interlocked.Increment(ref _nextId);
        Interlocked.Exchange(ref _activeId, id);
        try
        {
            await WriteAsync(new { id, op = operation, arguments }).ConfigureAwait(false);
            using var registration = token.Register(() => _ = CancelAsync(id));
            while (true)
            {
                var response = await ReadAsync(_closed.Token).ConfigureAwait(false);
                if (response.GetProperty("id").GetInt64() != id) throw new IOException("Unexpected SSH response ID.");
                if (response.TryGetProperty("memory", out var memory))
                    MemoryStatus = memory.Deserialize<SshMemoryStatus>(JsonOptions);
                if (response.TryGetProperty("progress", out var update))
                {
                    progress?.Report(update.Deserialize<LogSearchProgress>(JsonOptions)!);
                    continue;
                }
                if (response.TryGetProperty("cancelled", out _)) throw new OperationCanceledException(token);
                if (response.TryGetProperty("error", out var error)) throw new IOException(error.GetString());
                token.ThrowIfCancellationRequested();
                return response.GetProperty("result");
            }
        }
        catch (Exception ex) when (ex is EndOfStreamException || ex is JsonException)
        {
            Dispose();
            throw new IOException(Loc.S.SshConnectionFailed(ErrorText(ex.Message)), ex);
        }
        finally
        {
            Interlocked.Exchange(ref _activeId, 0);
            _requests.Release();
        }
    }

    private async Task WriteAsync(object value)
    {
        await _writes.WaitAsync(_closed.Token).ConfigureAwait(false);
        try
        {
            await _process.StandardInput.WriteLineAsync(JsonSerializer.Serialize(value, JsonOptions)).ConfigureAwait(false);
            await _process.StandardInput.FlushAsync(_closed.Token).ConfigureAwait(false);
        }
        finally { _writes.Release(); }
    }

    private async Task<JsonElement> ReadAsync(CancellationToken token)
    {
        using var document = JsonDocument.Parse(await ReadLineAsync(token).ConfigureAwait(false));
        return document.RootElement.Clone();
    }

    private async Task<string> ReadLineAsync(CancellationToken token)
    {
        var line = await _process.StandardOutput.ReadLineAsync(token).ConfigureAwait(false);
        if (line is null)
        {
            await _process.WaitForExitAsync(token).ConfigureAwait(false);
            throw new EndOfStreamException(ErrorText("SSH connection closed."));
        }
        return line;
    }

    private async Task CancelAsync(long id)
    {
        try
        {
            await WriteAsync(new { id, op = "cancel" }).ConfigureAwait(false);
            await Task.Delay(TimeSpan.FromSeconds(5), _closed.Token).ConfigureAwait(false);
            if (Interlocked.Read(ref _activeId) == id) Dispose();
        }
        catch (Exception ex) when (ex is IOException or OperationCanceledException or ObjectDisposedException or InvalidOperationException) { }
    }

    private string ErrorText(string fallback)
    {
        lock (_errors) return _errors.Length == 0 ? fallback : _errors.ToString().Trim();
    }

    public void Dispose()
    {
        if (Interlocked.Exchange(ref _disposed, 1) != 0) return;
        MemoryStatus = null;
        _closed.Cancel();
        try
        {
            _process.StandardInput.Close();
            if (!_process.HasExited) _process.Kill(entireProcessTree: true);
        }
        catch (Exception ex) when (ex is InvalidOperationException or System.ComponentModel.Win32Exception or IOException) { }
        _process.Dispose();
    }
}
