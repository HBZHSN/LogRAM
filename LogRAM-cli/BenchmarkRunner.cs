using System.Diagnostics;
using System.Text;
using System.Text.Json;

namespace LogRAM;

internal static class BenchmarkRunner
{
    private static readonly JsonSerializerOptions JsonOptions = new()
    {
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
        WriteIndented = true
    };

    public static async Task<int> RunAsync(string[] args)
    {
        string? filePath = null;
        var pattern = "SendOrder";
        var ciPattern = "error";
        var regexPattern = @"ERROR.*orderId=\d+";
        var repeatCount = 100;
        var verifyBaseline = true;
        var jsonOutput = false;

        for (var i = 0; i < args.Length; i++)
        {
            switch (args[i])
            {
                case "--pattern" when i + 1 < args.Length:
                    pattern = args[++i];
                    break;
                case "--ci-pattern" when i + 1 < args.Length:
                    ciPattern = args[++i];
                    break;
                case "--regex" when i + 1 < args.Length:
                    regexPattern = args[++i];
                    break;
                case "--repeat" when i + 1 < args.Length && int.TryParse(args[++i], out var r) && r > 0:
                    repeatCount = r;
                    break;
                case "--no-baseline":
                    verifyBaseline = false;
                    break;
                case "--json":
                    jsonOutput = true;
                    break;
                default:
                    if (!args[i].StartsWith('-') && filePath is null)
                    {
                        filePath = args[i];
                    }
                    else
                    {
                        Console.Error.WriteLine($"Unknown benchmark option: {args[i]}");
                        return 1;
                    }
                    break;
            }
        }

        if (string.IsNullOrWhiteSpace(filePath))
        {
            Console.Error.WriteLine("Usage: LogRAM-cli --benchmark <file> [--pattern <text>] [--ci-pattern <text>] [--regex <expr>] [--repeat 100] [--no-baseline] [--json]");
            return 1;
        }

        filePath = Path.GetFullPath(filePath);
        if (!File.Exists(filePath))
        {
            Console.Error.WriteLine($"File not found: {filePath}");
            return 1;
        }

        var watch = Stopwatch.StartNew();
        using var doc = LogFileDocument.Open(filePath, LogTextEncoding.Utf8);
        var loadMs = watch.Elapsed.TotalMilliseconds;

        using var proc = Process.GetCurrentProcess();
        proc.Refresh();
        var workingSetBytes = proc.WorkingSet64;
        var privateBytes = proc.PrivateMemorySize64;
        var indexedBytes = doc.MemoryUsage;

        // 1. Single case-sensitive plain-text search
        watch.Restart();
        var plainMatches = await LogQueryEngine.SearchAsync(
            doc,
            new LogQuery { Pattern = pattern, CaseSensitive = true },
            _ => { },
            CancellationToken.None);
        var singlePlainMs = watch.Elapsed.TotalMilliseconds;

        // 2. Single case-insensitive plain-text search
        watch.Restart();
        var ciMatches = await LogQueryEngine.SearchAsync(
            doc,
            new LogQuery { Pattern = ciPattern, CaseSensitive = false },
            _ => { },
            CancellationToken.None);
        var singleCiMs = watch.Elapsed.TotalMilliseconds;

        // 3. Repeated searches (in-memory repeated interactive query workload)
        var repeatSamples = new double[repeatCount];
        var totalWatch = Stopwatch.StartNew();
        for (var i = 0; i < repeatCount; i++)
        {
            var q = (i & 1) == 0
                ? new LogQuery { Pattern = pattern, CaseSensitive = true }
                : new LogQuery { Pattern = ciPattern, CaseSensitive = false };
            watch.Restart();
            await LogQueryEngine.SearchAsync(doc, q, _ => { }, CancellationToken.None);
            repeatSamples[i] = watch.Elapsed.TotalMilliseconds;
        }
        var repeatTotalMs = totalWatch.Elapsed.TotalMilliseconds;
        Array.Sort(repeatSamples);
        var repeatMedianMs = repeatSamples[repeatCount / 2];
        var repeatMeanMs = repeatTotalMs / repeatCount;

        // 4. Regex search
        watch.Restart();
        var regexMatches = await LogQueryEngine.SearchAsync(
            doc,
            new LogQuery { Pattern = regexPattern, UseRegex = true, CaseSensitive = true },
            _ => { },
            CancellationToken.None);
        var regexMs = watch.Elapsed.TotalMilliseconds;

        proc.Refresh();
        var peakWorkingSetBytes = Math.Max(workingSetBytes, proc.PeakWorkingSet64);

        // 5. Optional independent streaming baseline for exactness & single-pass reference
        double? streamBaselineMs = null;
        if (verifyBaseline)
        {
            long expectedPlain = 0;
            long expectedCi = 0;
            long expectedLines = 0;
            watch.Restart();
            using var reader = new StreamReader(
                new FileStream(filePath, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete, 1 << 20),
                Encoding.UTF8);
            while (await reader.ReadLineAsync() is { } line)
            {
                expectedLines++;
                if (line.Contains(pattern, StringComparison.Ordinal)) expectedPlain++;
                if (line.Contains(ciPattern, StringComparison.OrdinalIgnoreCase)) expectedCi++;
            }
            streamBaselineMs = watch.Elapsed.TotalMilliseconds;
            if (expectedLines != doc.LineCount || expectedPlain != plainMatches || expectedCi != ciMatches)
            {
                Console.Error.WriteLine($"Baseline mismatch: lines {expectedLines}/{doc.LineCount}, plain {expectedPlain}/{plainMatches}, ci {expectedCi}/{ciMatches}");
                return 2;
            }
        }

        var sizeGb = doc.FileSize / 1_000_000_000.0;
        var plainThroughputGBps = singlePlainMs > 0 ? sizeGb / (singlePlainMs / 1000.0) : 0;
        var repeatThroughputGBps = repeatMeanMs > 0 ? sizeGb / (repeatMeanMs / 1000.0) : 0;
        var regexThroughputGBps = regexMs > 0 ? sizeGb / (regexMs / 1000.0) : 0;

        var result = new
        {
            filePath,
            fileBytes = doc.FileSize,
            lineCount = doc.LineCount,
            loadMs = Math.Round(loadMs, 2),
            pattern,
            plainMatches,
            singlePlainMs = Math.Round(singlePlainMs, 2),
            plainThroughputGBps = Math.Round(plainThroughputGBps, 2),
            ciPattern,
            ciMatches,
            singleCiMs = Math.Round(singleCiMs, 2),
            repeatCount,
            repeatTotalMs = Math.Round(repeatTotalMs, 2),
            repeatMeanMs = Math.Round(repeatMeanMs, 2),
            repeatMedianMs = Math.Round(repeatMedianMs, 2),
            repeatThroughputGBps = Math.Round(repeatThroughputGBps, 2),
            regexPattern,
            regexMatches,
            regexMs = Math.Round(regexMs, 2),
            regexThroughputGBps = Math.Round(regexThroughputGBps, 2),
            indexedMiB = Math.Round(indexedBytes / 1048576.0, 1),
            workingSetMiB = Math.Round(workingSetBytes / 1048576.0, 1),
            peakWorkingSetMiB = Math.Round(peakWorkingSetBytes / 1048576.0, 1),
            privateMiB = Math.Round(privateBytes / 1048576.0, 1),
            streamBaselineMs = streamBaselineMs.HasValue ? Math.Round(streamBaselineMs.Value, 2) : (double?)null
        };

        if (jsonOutput)
        {
            Console.Out.WriteLine(JsonSerializer.Serialize(result, JsonOptions));
        }
        else
        {
            Console.Out.WriteLine(
                $"File: {doc.FileSize:N0} bytes ({doc.LineCount:N0} lines) | Load: {loadMs:F1} ms | " +
                $"Plain '{pattern}': {plainMatches:N0} hits in {singlePlainMs:F1} ms ({plainThroughputGBps:F2} GB/s) | " +
                $"CI '{ciPattern}': {ciMatches:N0} hits in {singleCiMs:F1} ms | " +
                $"{repeatCount}x Repeat: {repeatTotalMs:F1} ms total (median {repeatMedianMs:F1} ms, {repeatThroughputGBps:F2} GB/s) | " +
                $"Regex: {regexMatches:N0} hits in {regexMs:F1} ms | " +
                $"RSS: {workingSetBytes / 1048576.0:F1} MiB (peak {peakWorkingSetBytes / 1048576.0:F1} MiB)");
        }

        return 0;
    }
}
