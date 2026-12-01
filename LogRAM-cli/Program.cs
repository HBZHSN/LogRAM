using LogRAM;

if (args.Length > 0 && args[0] == "--benchmark")
{
    return await BenchmarkRunner.RunAsync(args[1..]);
}

return await CliRunner.RunAsync(args);
