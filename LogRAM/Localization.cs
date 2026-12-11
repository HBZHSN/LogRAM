using System;

namespace LogRAM;

public enum AppLanguage
{
    Chinese,
    English
}

public sealed class LocalizedStrings
{
    private readonly bool _en;

    private LocalizedStrings(bool english) => _en = english;

    public static readonly LocalizedStrings Chinese = new(false);
    public static readonly LocalizedStrings English = new(true);

    private string T(string zh, string en) => _en ? en : zh;

    public string OpenButton => T("打开", "Open");
    public string OpenButtonTip => T("打开日志文件", "Open log file");
    public string SshButtonTip => T("通过 SSH 在远程主机浏览和搜索日志", "Browse and search logs on a remote host over SSH");
    public string SshOpen => T("打开远程日志", "Open remote log");
    public string SshHost => T("SSH 主机", "SSH host");
    public string SshBackendLabel => T("SSH 方案", "SSH backend");
    public string SshBrowse => T("连接 / 浏览", "Connect / Browse");
    public string SshParent => T("上级目录", "Parent directory");
    public string SshHint => T(
        "默认使用 Native 工作进程，失败时自动回退 Python；选择 Python 方案需要远程 Linux 安装 Python 3.7+。需要 SSH 密钥或 ssh-agent 登录，首次连接请先在终端运行 ssh 主机名，核对主机指纹。向下滚动搜索结果会加载下一批，每批最多约 10 MiB，单行最多 16 KiB；二次搜索点击「全部」会先回传全部结果后再筛选。",
        "Native is used by default and falls back to Python automatically on failure; the Python backend requires Python 3.7+ on Linux. SSH key or ssh-agent authentication is required. First run ssh HOST in a terminal to verify its host key. Scroll down to load more matches, up to about 10 MiB per batch (16 KiB per line); clicking All in Find in results loads all remaining matches before filtering.");
    public string SshBackendStatus(SshBackend backend, bool fellBack, string? workerVersion = null)
    {
        var version = string.IsNullOrEmpty(workerVersion)
            ? (_en ? " · remote version unknown" : " · 远端版本未知")
            : (_en ? $" · remote v{workerVersion}" : $" · 远端 v{workerVersion}");
        return _en
            ? (fellBack ? $"SSH: {backend} (Native fallback){version}" : $"SSH: {backend}{version}")
            : (fellBack ? $"SSH：{backend}（Native 回退）{version}" : $"SSH：{backend}{version}");
    }
    public string SshBackendTip => T(
        "当前 SSH 文档实际使用的工作进程方案。Native 不可用时自动回退到 Python；在设置中选择 Python 可直接使用 Python。",
        "The SSH worker backend actually used by this document. Falls back to Python automatically when Native is unavailable; select Python in Settings to use Python directly.");
    public string SshDirectoryLimited => T("仅显示前 1000 项；可直接输入完整路径。", "Showing up to 1,000 entries; enter a full path to access other files.");
    public string SshExportTip => T("导出已加载的搜索结果", "Export loaded search results");
    public string SshLoadingResults => T("正在加载更多搜索结果…", "Loading more search results…");
    public string SshLoadingAllResults => T("正在回传全部搜索结果…", "Loading all search results…");
    public string SshSearchChanged => T("远程日志的匹配结果已变化，请刷新后重新搜索。", "Remote matches changed. Refresh the log and search again.");
    public string SshInvalidHost => T("请输入有效的 SSH 主机名。", "Enter a valid SSH host.");
    public string SshConnectionFailed(string error) => T("SSH 连接失败，请检查主机指纹、密钥/ssh-agent 和远程工作进程。\n", "SSH connection failed. Check the host key, key/ssh-agent authentication and remote worker.\n") + error;
    public string SshWorkerMissing(string name) => T($"此构建缺少 SSH 工作进程 {name}。", $"This build is missing the SSH worker {name}.");
    public string SshResultCount(long total, int returned) => _en
        ? $"Shown: {returned:n0} / Matches: {total:n0}"
        : $"已回传 {returned:n0} / 命中 {total:n0}";
    public string RefreshButton => T("刷新", "Refresh");
    public string RefreshButtonTip => T("重新读取当前文件", "Reload current file");
    public string LiveRefreshOff => T("实时", "Live");
    public string LiveRefreshOn => T("停止", "Stop");
    public string LiveRefreshOffTip => T("实时增量刷新当前文件", "Incrementally refresh the current file");
    public string LiveRefreshOnTip => T("停止实时刷新", "Stop live refresh");
    public string EncodingTip => T("编码", "Encoding");
    public string RecentButton => T("最近", "Recent");
    public string RecentButtonTip => T("打开最近文件", "Open recent file");
    public string CloseTabTip => T("关闭标签页", "Close tab");
    public string JumpLineButton => T("跳转", "Go");
    public string SettingsButton => T("设置", "Settings");
    public string SettingsButtonTip => T("调整字体、字号、语言与内存", "Adjust font, size, language and memory");

    public string FontLabel => T("字体", "Font");
    public string FontSizeLabel => T("字号", "Font size");
    public string LanguageLabel => T("语言", "Language");
    public string InactiveMemoryReleaseLabel => T("失焦释放内存（分钟）", "Release memory when inactive (minutes)");
    public string Never => T("永不", "Never");

    public string FileAssocLabel => T("文件类型绑定", "File associations");
    public string FileAssocHint => T(
        "绑定后可通过右键或双击直接使用 LogRAM 打开以下类型文件",
        "After binding, you can open these file types with LogRAM via right-click or double-click");
    public string ApplyAssocButton => T("应用绑定", "Apply");
    public string ApplyAssocButtonTip => T("将选中的文件类型绑定到 LogRAM", "Associate the selected file types with LogRAM");

    public string ThemeDark => T("深色", "Dark");
    public string ThemeLight => T("浅色", "Light");
    public string ThemeTipDark => T("当前深色模式，点击切换浅色模式", "Dark mode, click to switch to light");
    public string ThemeTipLight => T("当前浅色模式，点击切换深色模式", "Light mode, click to switch to dark");

    public string CaseSensitiveTip => T("区分大小写", "Match case");
    public string RegexTip => T("正则表达式", "Regular expression");
    public string AdvancedButton => T("高级", "Advanced");
    public string AdvancedButtonTip => T("高级搜索：自定义包含/排除关键词", "Advanced search: custom include/exclude keywords");

    public string AdvancedTitle => T("高级搜索", "Advanced search");
    public string AdvancedHint => T(
        "命中条件：包含任一“包含”关键词，且不包含任何“排除”关键词。",
        "Match rule: contains any \"include\" keyword and none of the \"exclude\" keywords.");
    public string IncludeLabel => T("包含任一（OR）", "Include any (OR)");
    public string AddIncludeButton => T("+ 添加包含", "+ Add include");
    public string ExcludeLabel => T("排除任一（NOT）", "Exclude any (NOT)");
    public string AddExcludeButton => T("+ 添加排除", "+ Add exclude");
    public string CloseButton => T("关闭", "Close");
    public string RemoveKeywordTip => T("删除该关键词", "Remove this keyword");

    public string SearchButton => T("搜索", "Search");
    public string SearchButtonTip => T("开始搜索", "Start search");
    public string SearchTextBoxTip => T("搜索文本或正则", "Search text or regex");
    public string SearchHistoryTip => T("搜索历史", "Search history");
    public string PreviousResultTip => T("上一个搜索结果（Shift+F3）", "Previous result (Shift+F3)");
    public string NextResultTip => T("下一个搜索结果（F3）", "Next result (F3)");
    public string CancelButton => T("取消", "Cancel");
    public string CancelButtonTip => T("取消搜索", "Cancel search");

    public string ExportButton => T("导出", "Export");
    public string ExportButtonTip => T("导出搜索结果", "Export search results");
    public string ExportFilter => T("日志文件 (*.log)|*.log|文本文件 (*.txt)|*.txt|所有文件 (*.*)|*.*", "Log files (*.log)|*.log|Text files (*.txt)|*.txt|All files (*.*)|*.*");

    public string MenuCopy => T("复制", "Copy");
    public string MenuSelectAll => T("全选", "Select all");

    public string OpenDialogFilter => T("所有文件 (*.*)|*.*", "All files (*.*)|*.*");
    public string OpenDialogTitle => T("打开日志文件", "Open log file");

    public string Loading => T("加载中", "Loading");
    public string ReloadingAfterInactivity(int percent) => _en
        ? $"Reloading logs, please wait… {percent}%"
        : $"正在重新加载日志，请稍候… {percent}%";
    public string Searching => T("搜索中", "Searching");
    public string Ready => T("就绪", "Ready");
    public string NoFileOpen => T("未打开文件", "No file opened");

    public string OpenFailedTitle => T("打开失败", "Open failed");
    public string ReadFailedTitle => T("读取失败", "Read failed");
    public string CopyFailedTitle => T("复制失败", "Copy failed");
    public string CopyLogChanged => T("日志已变化，请重新选择内容。", "The log changed. Select the text again.");
    public string SearchFailedTitle => T("搜索失败", "Search failed");
    public string CannotSearchTitle => T("无法搜索", "Cannot search");
    public string CannotJumpTitle => T("无法跳转", "Cannot jump");
    public string AssocDoneTitle => T("绑定完成", "Done");
    public string AssocFailedTitle => T("绑定失败", "Binding failed");

    public string CannotSearchEmpty => T("请输入搜索条件。", "Please enter a search query.");
    public string CannotSearchNoKeyword => T("请至少填写一个包含或排除关键词。", "Please add at least one include or exclude keyword.");
    public string CannotJumpLine => T("请输入有效行号。", "Please enter a valid line number.");

    public string AssocNone => T("无", "None");
    public string AssocSeparator => T("、", ", ");

    public string DescribeFileNotFound => T("文件不存在。", "The file does not exist.");
    public string DescribeUnauthorized => T("没有权限访问该文件。", "You do not have permission to access this file.");
    public string DescribeOutOfMemory => T("内存不足，无法构造日志索引。", "Out of memory while building the log index.");
    public string DescribeEmptyPattern => T("搜索条件不能为空。", "The search query cannot be empty.");

    public string VersionText(string version) => _en ? $"Version {version}" : $"版本 {version}";

    public string SearchResultCount(long count) => _en
        ? $"Results: {count:n0}"
        : $"搜索结果：{count:n0} 条";

    public string LoadDone(double seconds) => _en
        ? $"Loaded in {seconds:0.00}s"
        : $"加载完成：{seconds:0.00}s";

    public string SearchDone(long count, double seconds) => _en
        ? $"Done: {count:n0}  {seconds:0.00}s"
        : $"完成：{count:n0} 条  {seconds:0.00}s";

    public string SearchCancelled(long count) => _en
        ? $"Cancelled: {count:n0}"
        : $"已取消：{count:n0} 条";

    public string SearchingCount(long count) => _en
        ? $"Searching: {count:n0}"
        : $"搜索中：{count:n0} 条";

    public string MemoryIdle(string available, string max) => _en
        ? $"Free memory: {available} · Max openable: {max}"
        : $"剩余内存：{available} · 可打开上限：{max}";

    public string MemoryActive(string available, string used) => _en
        ? $"Free memory: {available} · In use: {used}"
        : $"剩余内存：{available} · 当前占用：{used}";
    public string SshMemoryUnavailable(string host) => _en ? $"{host} · Memory unavailable" : $"{host} · 无法获取远程内存";
    public string SshMemoryTip => T("显示当前远程主机的可用内存（受容器限额约束），以及此日志处理进程的实际物理内存占用；空闲时每 2 秒刷新。", "Available memory on the selected remote host (subject to container limits), and physical memory used by this log's worker; refreshed every 2 seconds while idle.");
    public string LocalMemoryTip => T("显示本机可用物理内存，以及包含日志、索引和界面在内的整个客户端物理内存占用。", "Available physical memory on this computer, and the entire client's physical memory usage, including logs, indexes and UI.");

    public string DocStatus(string size, long lineCount, long currentLine) => _en
        ? $"{size}  {lineCount:n0} lines  at {currentLine:n0}"
        : $"{size}  {lineCount:n0} 行  当前 {currentLine:n0}";

    public string AssocUpdated(string boundList) => _en
        ? $"File associations updated.\n\nCurrent defaults: {boundList}\nDouble-clicking these file types will open them with LogRAM."
        : $"文件类型绑定已更新。\n\n当前默认绑定：{boundList}\n双击这些类型的文件将自动使用 LogRAM 打开。";

    public string FriendlyTypeName(string extension) => _en
        ? $"LogRAM {extension} log file"
        : $"LogRAM {extension} 日志文件";

    public string AdvancedButtonShort => T("高级", "Adv");
    public string PinLineMenu => T("固定此行", "Pin line");
    public string UnpinLineMenu => T("取消固定", "Unpin line");
    public string PinLineNumberTip => T("点击行号固定或取消固定该行", "Click line number to pin or unpin");
    public string UnpinLineNumberTip => T("点击行号取消固定该行", "Click line number to unpin");
    public string PinnedTab(int count) => _en ? $"Pinned ({count:n0})" : $"固定 ({count:n0})";
    public string SecondarySearchTab(int count) => _en ? $"Find ({count:n0})" : $"二次搜索 ({count:n0})";
    public string ClearButton => T("清空", "Clear");
    public string ClearPinnedTip => T("清空所有固定行", "Clear all pinned lines");
    public string ClearSecondaryTip => T("清空二次搜索结果", "Clear secondary search results");
    public string ResultFindPlaceholder => T("在搜索结果中查找", "Find in results");
    public string ResultFindPrevTip => T("上一个匹配（Shift+Enter）", "Previous match (Shift+Enter)");
    public string ResultFindNextTip => T("下一个匹配（Enter）", "Next match (Enter)");
    public string ResultFindAllButton => T("全部", "All");
    public string ResultFindAllTip => T("在右侧显示全部匹配行", "Show all matches in right pane");
    public string ResultFindCloseTip => T("关闭查找（Esc）", "Close find (Esc)");
    public string ResultFindNoMatches => T("无结果", "No results");
    public string ResultFindMatchCount(int current, int total) => total == 0
        ? ResultFindNoMatches
        : $"{current:n0}/{total:n0}";

    public string DescribeMemoryLimit(string max) => _en
        ? $"The log file exceeds the current available memory limit (about {max})."
        : $"日志文件超过了当前可用内存上限（约 {max}）。";
}

public static class Loc
{
    public static AppLanguage Current { get; private set; } = AppLanguage.Chinese;

    public static LocalizedStrings S { get; private set; } = LocalizedStrings.Chinese;

    public static void SetLanguage(AppLanguage language)
    {
        Current = language;
        S = language == AppLanguage.English ? LocalizedStrings.English : LocalizedStrings.Chinese;
    }

    public static AppLanguage Parse(string? code) =>
        string.Equals(code, "en", StringComparison.OrdinalIgnoreCase)
            ? AppLanguage.English
            : AppLanguage.Chinese;

    public static string ToCode(AppLanguage language) =>
        language == AppLanguage.English ? "en" : "zh";
}
