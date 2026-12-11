using System.ComponentModel;
using System.Globalization;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;

namespace LogRAM;

internal static class LinuxLogFiles
{
    private const int NonBlocking = 0x800;
    private const int CloseOnExec = 0x80000;
    private const int CurrentDirectory = -100;
    private const int EmptyPath = 0x1000;
    private const uint BasicStats = 0x7ff;
    private const long MemoryReserve = 64 * 1024 * 1024;

    internal static string FullPath(string value)
    {
        if (string.IsNullOrEmpty(value) || value.Length > 32768) throw new ArgumentException("Invalid remote path");
        var home = Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
        if (value == "~") value = home;
        else if (value.StartsWith("~/", StringComparison.Ordinal)) value = Path.Join(home, value[2..]);
        return Path.TrimEndingDirectorySeparator(Path.GetFullPath(value));
    }

    internal static FileStream Open(string path, out FileStatus status)
    {
        var descriptor = OpenDescriptor(path, NonBlocking | CloseOnExec);
        if (descriptor < 0) throw FileError(path);
        var handle = new SafeFileHandle(descriptor, ownsHandle: true);
        try
        {
            if (Stat(descriptor, "", EmptyPath, BasicStats, out status) < 0) throw FileError(path);
            if (!status.IsRegular) throw new IOException("Only regular log files can be opened");
            return new FileStream(handle, FileAccess.Read, bufferSize: 1024 * 1024);
        }
        catch
        {
            handle.Dispose();
            throw;
        }
    }

    internal static bool TryStat(string path, out FileStatus status) => Stat(CurrentDirectory, path, 0, BasicStats, out status) == 0;

    private static IOException FileError(string path) =>
        new($"{path}: {new Win32Exception(Marshal.GetLastPInvokeError()).Message}");

    // statx uses the same fixed layout on Linux x64 and arm64.
    [StructLayout(LayoutKind.Explicit, Size = 256)]
    internal readonly struct FileStatus
    {
        [FieldOffset(28)] private readonly ushort _mode;
        [FieldOffset(32)] private readonly ulong _inode;
        [FieldOffset(40)] internal readonly long Size;
        [FieldOffset(136)] private readonly uint _deviceMajor;
        [FieldOffset(140)] private readonly uint _deviceMinor;

        internal bool IsRegular => (_mode & 0xf000) == 0x8000;
        internal bool IsDirectory => (_mode & 0xf000) == 0x4000;
        internal bool SameFile(FileStatus other) =>
            _inode == other._inode && _deviceMajor == other._deviceMajor && _deviceMinor == other._deviceMinor;
    }

    [DllImport("libc", EntryPoint = "open", SetLastError = true)]
    private static extern int OpenDescriptor([MarshalAs(UnmanagedType.LPUTF8Str)] string path, int flags);

    [DllImport("libc", EntryPoint = "statx", SetLastError = true)]
    private static extern int Stat(int descriptor, [MarshalAs(UnmanagedType.LPUTF8Str)] string path, int flags,
        uint mask, out FileStatus status);

    internal static SshMemoryStatus MemoryStatus() => new(AvailableMemory(), ReadKib("/proc/self/status", "VmRSS:"));

    internal static bool CanAllocate(long bytes)
    {
        var available = AvailableMemory();
        return bytes <= Math.Max(0, Math.Min(available * 4 / 5, available - MemoryReserve));
    }

    private static long AvailableMemory()
    {
        var available = ReadKib("/proc/meminfo", "MemAvailable:");
        foreach (var row in File.ReadLines("/proc/self/cgroup"))
        {
            var parts = row.Split(':', 3);
            var unified = parts[1].Length == 0;
            if (!unified && !parts[1].Split(',').Contains("memory")) continue;
            var root = unified ? "/sys/fs/cgroup" : "/sys/fs/cgroup/memory";
            var limit = unified ? "memory.max" : "memory.limit_in_bytes";
            var usage = unified ? "memory.current" : "memory.usage_in_bytes";
            var directory = Path.TrimEndingDirectorySeparator(Path.GetFullPath(Path.Join(root, parts[2].TrimStart('/'))));
            if (directory != root && !directory.StartsWith(root + "/", StringComparison.Ordinal)) directory = root;
            while (true)
            {
                var limitText = ReadOptional(Path.Combine(directory, limit));
                if (limitText is not (null or "max"))
                {
                    var used = long.Parse(File.ReadAllText(Path.Combine(directory, usage)), CultureInfo.InvariantCulture);
                    available = Math.Min(available, Math.Max(0, long.Parse(limitText, CultureInfo.InvariantCulture) - used));
                }
                if (directory == root) break;
                directory = Path.GetDirectoryName(directory)!;
            }
        }
        return available;
    }

    private static string? ReadOptional(string path)
    {
        try { return File.ReadAllText(path).Trim(); }
        catch (IOException ex) when (ex is FileNotFoundException or DirectoryNotFoundException) { return null; }
    }

    private static long ReadKib(string path, string key)
    {
        foreach (var line in File.ReadLines(path))
        {
            if (!line.StartsWith(key, StringComparison.Ordinal)) continue;
            var value = line.AsSpan(key.Length).Trim();
            return long.Parse(value[..value.IndexOf(' ')], CultureInfo.InvariantCulture) * 1024;
        }
        throw new IOException($"Cannot determine remote memory from {path}");
    }
}
