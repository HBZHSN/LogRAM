# LogRAM 复验指南

复验从固定本地样例开始。涉及 SSH 协议、真实主机或宿主集成时执行对应层的检查，并在任务中记录实际环境。历史大日志的耗时与容量使用原记录中的版本和机器条件。 [产品验收](PRODUCT.md#范围与验收) · [验证证据](TASKS.md#t-001) · [历史大日志](../LogRAM.Npp/VALIDATION.md#真实大日志)

## 共用样例

将以下五行以 UTF-8 保存为专用临时目录中的 `sample.log`，末行保留换行。复验开始和结束可用 `Get-FileHash` 比对源文件。导出到同一临时目录的另一个文件。

```text
INFO ready
ERROR first
error retry
WARNING review
INFO end
```

### AC-01 本地桌面查看

1. 在独立 GUI 的打开对话框、专用便携 NPP 的文件打开对话框中分别打开同一 `sample.log`。选择 UTF-8。
2. 关闭“区分大小写”选项，在搜索框输入 `in(error,warning);notin(retry)`。预期命中第 2、4 行。
3. 点击第 4 行结果，原文定位到 `WARNING review`，可看到相邻的第 3、5 行。导出应包含对应行号及文本。
4. 关闭日志标签，再打开文件并搜索，仍得到相同结果。NPP 可以切回普通编辑区，关闭标签释放对应的查看器会话。 [插件行为](../LogRAM.Npp/README.md) · [IS-001](impl-spec/001-local-log.md)
5. 独立 GUI 打开超过一屏、每行文字各不相同的日志。从一行中间按住左键，向下滚动并拖至另一行中间，再松开。用 `Ctrl+C` 或右键复制，核对首尾字符和中间各行。反向拖选复验，并在松开后把选区滚出视野再复制。搜索结果及右侧栏也按此复验，核对复制顺序与所在栏一致。 [选区规格](impl-spec/001-local-log.md#独立-gui-的跨页选区)
6. 不依赖当前搜索命中，在原文（顶部日志）点击第 4 行行号，预期第 4 行进入右侧固定栏（按行号升序），且原文与结果区行号列同步出现固定标记；再次点击原文第 4 行行号取消固定，标记同步消失。右键原文任一行也应能固定或取消固定该行。SSH 文档的原文行号固定只对已显示的当前页行生效。 [固定规则](DOMAIN.md#规则) · [IS-001](impl-spec/001-local-log.md#桌面固定行)

### AC-02 CLI 查询

构建后以 Windows 可读的样例路径执行下列查询。

```powershell
dotnet run --project LogRAM-cli/LogRAM-cli.csproj -c Release --no-build -- 'C:\path\sample.log' --any error --any warning --exclude retry --context 1 --json
```

预期退出码为 0。JSON 的 `matchCount` 和 `returnedMatchCount` 均为 2，`lines` 包含第 1 至 5 行，仅第 2、4 行的 `isMatch` 为真。 [CLI 用法](../README.zh-CN.md#命令行) · [IS-001](impl-spec/001-local-log.md)

### AC-03 MCP 查询与缓存

在新开的测试 MCP 进程中，给以下调用使用同一样例的绝对路径。`path` 用实际路径替换。

| 步骤 | 参数 | 预期 |
| --- | --- | --- |
| `search_log` | `path`、`include_any: ["error","warning"]`、`exclude: ["retry"]`、`before: 1`、`after: 1` | 命中与 CLI 一致，首次 `cacheHit` 为假。 |
| `read_log` | `path`、`start_line: 4`、`line_count: 2` | 返回 `WARNING review` 和 `INFO end`，`cacheHit` 为真。 |
| `list_open_logs` | `{}` | 样例路径已缓存。 |
| `close_log`，再调用 `list_open_logs` | 关闭时给 `path`，列出时给 `{}` | `closed` 为 1，列表为空，源文件哈希一致。 |

安装方式与工具参数以 README 和服务契约为准。 [MCP 配置](../README.zh-CN.md#mcp-服务) · [工具契约](../LogRAM-mcp/McpServer.cs)

### AC-04 SSH 远程查看

1. 在独立 GUI 和 NPP 选择 Python 或 Native，在隔离 Linux 主机上准备可读的五行样例。在 SSH 入口选择测试别名，用路径前缀定位并打开。切换方案后重新打开，核对两种方案，并确认重连沿用文档的选择。方案未设置为 Python 时默认请求 Native，底部状态栏应显示实际方案（`SSH：Native`）。使 Native 在隔离主机上不可用（例如把远端缓存中的 Native 程序路径替换为非空目录）：再次打开应自动回退 Python 且状态栏显示 `SSH：Python（Native 回退）`；恢复缓存后重新打开应再优先使用 Native。设置为 Python 时不尝试 Native，状态栏仅显示 `SSH：Python`。
2. 使用 AC-01 的查询，预期得到同样的行号和上下文，状态区显示远端可用内存与工作进程占用。开启实时后从测试主机给样例追加 `ERROR appended` 一行，预期新增第 6 行命中。
3. 模拟断线后点击刷新，确认能重新打开并查到三个匹配行。关闭标签，确认对应连接和远端工作进程退出。
4. 用总回传体量超过 20 MiB（例如 2300 条各约 9.5 KiB 的匹配行，并在首、中、末批各放不同二次搜索标记）的隔离样例搜索。预期首批返回约 10 MiB（超过 1000 条但未达总数）、总数 2300。搜索结果滚动条按 2300 条总数规划滑块大小和位置，首批时滑块不占满轨道；一次将滚动条拖到底部，滑块停留在轨道底部，逐批续传完成后直接显示包含 `PAGE 2300` 的最后一页，无需反复拖动。用滚轮或滚动条向下滚动，检查后续批次每批不超过约 10 MiB 并依次显示全部 2300 条，且行号连续、无重复。重新搜索回到首批后，在结果区按 `Ctrl+F` 搜索仅位于末批或横跨多批的关键词，点击「全部」，检查自动回传全部 2300 条结果并在右侧二次搜索栏展示完整命中。导出应覆盖当时已加载的结果。用超过单行 16 KiB 上限的匹配重复验证截断与分页。 [使用前提](../README.zh-CN.md#ssh-远程日志) · [IS-002](impl-spec/002-ssh-log.md)
5. 用独立 SSH 账号或测试用的 `HOME` 确认首次创建 `~/.cache/logram-ssh/` 中对应文件，第二次连接时文件哈希和修改时间一致。替换该环境的缓存文件后重连，核对上传恢复。CLI 实际 SSH 自检使用 `sample.log` 和 `sample-other.log`，其中 `sample.log` 含 60 万行 INFO 与三行尾部样例，末行是 `ERROR last`，共两行包含 ERROR。设置 `LOGRAM_SSH_TEST_CONFIG`、`LOGRAM_SSH_TEST_HOST` 和 `LOGRAM_SSH_TEST_PATH` 指向该样例，再分别在未设置 `LOGRAM_SSH_BACKEND`（默认 Native）、`LOGRAM_SSH_BACKEND=python` 时运行 `--ssh-self-test`；把 Native 缓存程序路径替换为非空目录后，未设置环境变量的运行应报告 Python 回退并仍通过，恢复后再次报告 Native。

### AC-05 本机 MCP 查询 SSH 日志

1. 在隔离 Linux OpenSSH 环境准备以下日志，让本机测试 SSH 配置中的别名能读到该文件。

   ```text
   ERROR id=42 code=500
   ERROR id=42 code=500
   ERROR id=42 code=500 retry
   warning id=42 code=500
   ERROR id=7 code=500
   ERROR id=42 code=500
   ```

2. 给 `LOGRAM_SSH_TEST_CONFIG`、`LOGRAM_SSH_TEST_HOST`、`LOGRAM_SSH_TEST_PATH` 分别设置隔离配置文件、测试别名和 Linux 文件的绝对路径。分别在未设置 `LOGRAM_SSH_BACKEND`（默认 Native 并在不可用时回退 Python）和 `LOGRAM_SSH_BACKEND=python`（直连 Python）时执行 `dotnet LogRAM-mcp/bin/Release/net8.0/LogRAM-mcp.dll --self-test`，并核对远程响应的 `sshBackend` 字段为实际方案。
3. 自检调用 `search_log` 搜索第 2 至 5 行，检查过滤后总数为 2、返回第 2 行且附带第 1、3 行上下文。随后用 `read_log` 读第 4 行，检查复用连接。断开会话后再次读应重连。用 `list_open_logs` 和 `close_log` 确认关闭前可见、关闭后释放。 [调用示例](../LogRAM-mcp/README.md#read-a-remote-linux-log-through-ssh)

## 构建 Native SSH 工作进程

在 Linux x64 或 arm64 构建机上准备 .NET 8 SDK、Clang、链接器和 zlib 开发包。使用与目标主机兼容的 glibc 构建，各执行所需的目标架构。 [Native AOT 编译要求](https://learn.microsoft.com/dotnet/core/deploying/native-aot/)

```sh
sh scripts/build-ssh-worker.sh linux-x64
sh scripts/build-ssh-worker.sh linux-arm64
```

工作进程输出到 `artifacts/ssh-worker/`。Windows 构建前将生成的文件放在同一检出目录的该路径下，`LogRAM.Core` 会将它们嵌入 GUI、Notepad++ 查看器和 MCP 构建。只需要 Python 的构建可直接使用 `dotnet build`。Linux 工作进程不依赖远端 .NET 或 Python，缓存目录需允许执行。

## 已有自检命令

桌面目标为 Windows .NET 8，共用引擎和 Native 工作进程目标为跨平台 .NET 8。解决方案构建采用能读取 `LogRAM.slnx` 的 SDK，本机协议自检需要 Python。默认本机自检使用临时样例。`LOGRAM_SSH_TEST_CONFIG` 未设置时，CLI 的 SSH 自检在本机启动 Python 工作进程并验证协议。

```powershell
.\scripts\bump-version.ps1 -CheckOnly
dotnet build LogRAM.slnx -c Release -p:Platform=x64
python -B scripts/test_ssh_agent.py
dotnet run --project LogRAM-cli/LogRAM-cli.csproj -c Release --no-build -- --ssh-self-test
dotnet run --project LogRAM.Npp.Viewer/LogRAM.Npp.Viewer.csproj -c Release --no-build -- --self-test
dotnet run --project LogRAM-mcp/LogRAM-mcp.csproj -c Release --no-build -- --self-test
```

引擎自检覆盖 UTF-8/GBK、查询、取消、追加末行、截断和导出，并覆盖中文、混合大小写、Emoji、GBK 边界字节、正则字面量预筛选、无锚点 Unicode 回退的快速路径，以及高级搜索的任意字符关键词（含中文、西里尔字母、Emoji、全角标点与 `, ; ( ) \` 分隔符转义往返）和弹窗非 ASCII 提交。协议自检覆盖 SSH 配置、启动、分页、回传上限与错误恢复。MCP 自检覆盖 Unicode 组合查询、上下文、缓存和刷新。 [引擎自检](../LogRAM.Npp.Viewer/SelfTest.cs) · [SSH 自检](../LogRAM/SshSelfTest.cs) · [协议测试](../scripts/test_ssh_agent.py) · [MCP 自检](../LogRAM-mcp/McpServer.cs)

## 界面与真实环境

- 界面自检在 Windows 桌面运行。独立 GUI 使用 `--ssh-ui-self-test` 和输出目录，WinForms 查看器使用 `--ui-self-test`。覆盖工作区布局、快捷键、远程分页和关闭释放等交互，实际命令见现有说明。 [GUI 自检](../README.zh-CN.md#从源码构建) · [NPP 自检](../LogRAM.Npp/README.md#从源码构建)
- NPP 宿主回归使用已安装匹配插件的专用便携目录，按 x64/x86 分别执行 `scripts/test-npp.ps1`。`-AutoLog` 验证自动接管，普通模式验证打开已保存文档。脚本会调整该目录的主题、窗口位置和文件检测设置。 [原生构建](../scripts/build-npp.ps1) · [宿主验证](../LogRAM.Npp/VALIDATION.md#复验)
- 真实 SSH 复验遵循 AC-04。实际登录、程序上传及复用、主机权限和重连在隔离 OpenSSH 环境验证。 [SSH 自检](../LogRAM/SshSelfTest.cs)
