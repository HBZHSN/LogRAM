using System.Text;
using System.Text.Encodings.Web;
using System.Text.Json;
using System.Text.Json.Serialization;
using System.Threading.Channels;

namespace LogRAM;

internal static class Program
{
    private sealed record Request(long Id, string? Operation, JsonElement Arguments, CancellationTokenSource Cancellation);

    private static async Task Main()
    {
        Console.OutputEncoding = new UTF8Encoding(false);
        using var log = new RemoteLog();
        using var closed = new CancellationTokenSource();
        var requests = Channel.CreateUnbounded<Request>();
        var cancellations = new Dictionary<long, CancellationTokenSource>();

        async Task ReceiveAsync()
        {
            using var input = new StreamReader(Console.OpenStandardInput(), Encoding.UTF8);
            try
            {
                while (await input.ReadLineAsync() is { } line)
                {
                    using var json = JsonDocument.Parse(line);
                    var root = json.RootElement;
                    var id = root.GetProperty("id").GetInt64();
                    var operation = root.GetProperty("op").GetString();
                    lock (cancellations)
                    {
                        if (operation == "cancel")
                        {
                            if (cancellations.TryGetValue(id, out var active)) active.Cancel();
                            continue;
                        }
                        var cancellation = CancellationTokenSource.CreateLinkedTokenSource(closed.Token);
                        cancellations.Add(id, cancellation);
                        var arguments = root.TryGetProperty("arguments", out var value) ? value : root;
                        requests.Writer.TryWrite(new Request(id, operation, arguments.Clone(), cancellation));
                    }
                }
            }
            finally
            {
                closed.Cancel();
                requests.Writer.TryComplete();
            }
        }

        var workerVersion = typeof(LogFileDocument).Assembly.GetName().Version?.ToString(3) ?? "unknown";
        Console.WriteLine("{\"ready\":1,\"version\":\"" + workerVersion + "\"}");
        var receiver = Task.Run(ReceiveAsync);
        await foreach (var request in requests.Reader.ReadAllAsync())
        {
            try
            {
                request.Cancellation.Token.ThrowIfCancellationRequested();
                var result = await log.DispatchAsync(request.Operation, request.Arguments, new SearchProgress(request.Id),
                    request.Cancellation.Token);
                Emit(new WorkerReply(request.Id, Result: result, Memory: LinuxLogFiles.MemoryStatus()));
            }
            catch (OperationCanceledException) when (request.Cancellation.IsCancellationRequested)
            {
                if (!closed.IsCancellationRequested) Emit(new WorkerReply(request.Id, Cancelled: true));
            }
            catch (Exception error)
            {
                Emit(new WorkerReply(request.Id, Error: error.Message));
            }
            finally
            {
                lock (cancellations)
                {
                    cancellations.Remove(request.Id);
                    request.Cancellation.Dispose();
                }
            }
        }
        await receiver;
    }

    private static void Emit(WorkerReply message) => Console.WriteLine(JsonSerializer.Serialize(message, WorkerJson.Types.WorkerReply));

    private sealed class SearchProgress(long id) : IProgress<LogSearchProgress>
    {
        private readonly object _gate = new();
        private long _lastReport;

        public void Report(LogSearchProgress value)
        {
            lock (_gate)
            {
                var now = Environment.TickCount64;
                if (now - _lastReport < 250) return;
                _lastReport = now;
                Emit(new WorkerReply(id, Progress: value, Memory: LinuxLogFiles.MemoryStatus()));
            }
        }
    }
}

internal sealed record WorkerReply(long Id, object? Result = null, SshMemoryStatus? Memory = null,
    LogSearchProgress? Progress = null, bool? Cancelled = null, string? Error = null);

[JsonSerializable(typeof(WorkerReply))]
[JsonSerializable(typeof(OpenedLog))]
[JsonSerializable(typeof(SshDirectory))]
[JsonSerializable(typeof(LogPage))]
[JsonSerializable(typeof(RemoteSearch))]
[JsonSerializable(typeof(LogFileDocument.AppendResult))]
[JsonSerializable(typeof(string[]))]
internal sealed partial class WorkerJson : JsonSerializerContext
{
    internal static readonly WorkerJson Types = new(new JsonSerializerOptions
    {
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
        DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull,
        Encoder = JavaScriptEncoder.UnsafeRelaxedJsonEscaping
    });
}
