# IS-002 SSH 远程日志打开、浏览和恢复

独立 GUI 与 NPP 插件自 1.4.0 支持 SSH。规范补记于 2026-11-24，2026-12-03 补充搜索结果分页，2026-12-07 增加本机 MCP 的 SSH 路径，2026-12-09 将桌面 SSH 搜索单批回传上限提升至约 10 MiB 并支持二次搜索「全部」自动回传全部结果。2026-12-11 增加 Native 方案、Python 搜索优化和工作进程缓存，搜索结果滚动条改为按命中总数规划。 [产品范围](../PRODUCT.md#范围与验收) · [领域规则](../DOMAIN.md#规则) · [ADR-001](../ADR/001-ssh-remote-worker.md)

## 流程

1. 独立 GUI 在设置中选择 SSH 方案，NPP 在 SSH 对话框中选择，默认 Native。文档目标记录请求方案（设置值），会话另记录实际运行方案：请求 Native 且连接或打开失败时自动改用 Python 回退，该文档之后重连仍先尝试 Native，除非设置已改为 Python。底部状态栏显示实际方案，发生回退时同时注明。重连和更换编码沿用请求方案。用新方案打开可重新选择同一路径。 [SSH 使用说明](../../README.zh-CN.md#ssh-远程日志) · [适配器](../../LogRAM/SshLogDocument.cs) · [会话](../../LogRAM/SshSession.cs)
2. 从 OpenSSH 配置选择主机，经 `ssh -F` 以批处理模式连接，沿用主机身份、认证和跳转配置。连接启动时远端返回所需工作进程类型，客户端提供配套程序的 SHA-256。远端在 `~/.cache/logram-ssh/` 校验已有文件，仅在缺失或不匹配时接收程序。每种类型使用独立锁，上传写入同目录临时文件，校验通过后原子替换。启动前固定已校验的文件描述符，以支持不同版本同时连接。 [会话](../../LogRAM/SshSession.cs) · [部署脚本](../../LogRAM/Remote/ssh_bootstrap.sh)
3. 用户浏览目录或输入路径。`list` 支持路径前缀，最多返回 1000 项。`open` 以登录用户权限只读打开普通文件，检查内存后建立索引。`SshLogDocument` 将元数据、页、结果和 `refresh` 状态适配到共用文档接口。 [适配器](../../LogRAM/SshLogDocument.cs) · [Python](../../LogRAM/Remote/ssh_agent.py) · [Native](../../LogRAM.SshWorker/RemoteLog.cs)
4. 原文读取使用行号，查询和追加索引在远端执行。客户端使用返回的匹配行号跳转原文。关闭标签或退出释放该 SSH 会话和远端文件，程序缓存供后续连接复用。 [文档接口](../../LogRAM.Core/ILogDocument.cs) · [领域规则](../DOMAIN.md#规则)

## 协议与数据

请求使用按行传输的 JSON，包含 `id`、`op` 和 `arguments`。同一会话串行处理操作，并按请求 ID 返回进度、结果、错误或取消。客户端发出取消后消费该请求的终止响应，后续请求可继续。 [会话协议](../../LogRAM/SshSession.cs) · [工作进程](../../LogRAM/Remote/ssh_agent.py)

| 操作 | 返回和边界 |
| --- | --- |
| `open` | 返回规范化路径、字节大小和行数。预留当时可用内存的 20% 或 64 MiB，取较大值。可用量受 Linux 内存和 cgroup v1/v2 剩余额度约束。 |
| `read` | 单次最多 2000 行，并使用约 1 MiB 回传预算。长行只回传前 16 KiB 的原始字节所对应文本，并标记截断。 |
| `search` | 初次查询返回命中总数和首批结果。桌面搜索结果滚动条按命中总数（而非已回传数量）规划滑块大小与位置；桌面滚动到末尾附近或拖动滚动条超出已回传范围时，文档适配器携带 `pageOnly: true` 和末条匹配之后的 `startLine` 逐批请求后续结果，直到目标位置可达或全部回传；桌面每批按约 10 MiB 回传预算返回（不再受 1000 条固定条数上限约束）。桌面结果内查找（`Ctrl+F`）点击「全部」时，若仍有未回传的远程匹配，会按单批不超过约 10 MiB 的方式连续回传全部剩余结果（可取消）后再完整筛选并展示于右侧栏。MCP 还可传入 `endLine`、`includeAll`、`before` 和 `after`，仍受 `max_results`（1–1000）与约 1 MiB 回传预算约束。匹配判断使用完整行。桌面导出使用已加载的结果。 |
| `refresh` | 原文件增长时更新索引并重新匹配原末行及新增行。文件标识变化或长度缩小进入截断分支。 |
| `memory` | 取得远端可用量和工作进程内存，供活动标签状态栏使用。 |

- Python 使用 16 MiB 读取块，在同一遍读取中建立行索引并记录最长行。大范围首次查询按完整行切块，资源允许时最多用四个进程并行扫描，按块顺序合并计数和有限的匹配行号。ASCII 明文可以直接匹配字节；含中文等无大小写字符的明文以最长无大小写子串的编码字节预筛选并解码验证候选行，组合条件逐行做锚点检查，其余 Unicode 大小写沿用解码匹配。正则使用 Python `re`，Linux 下每行限时 2 秒。 [Python 工作进程](../../LogRAM/Remote/ssh_agent.py)
- Native 在 Linux 运行 .NET Native AOT 编译的可执行文件，复用 `LogFileDocument`、`LogQueryEngine` 和本地编码实现。正文和行索引存于远端进程内存，沿用本地 SIMD、多核搜索以及 .NET 正则的 2 秒限时。打开和刷新用 Linux 文件标识判断轮转，追加失败恢复原索引与文件大小。 [Native 工作进程](../../LogRAM.SshWorker/RemoteLog.cs) · [本地引擎](../../LogRAM/LogFileDocument.cs)

后续页扫描到传输上限或文件末尾即返回，界面保留已加载行和滚动位置；滚动目标超出已加载范围时滑块停留在目标位置，逐批续传到达后跳转到该页，取消、失败或切换标签时回到实际已加载页且可以继续滚动重试。二次搜索点击「全部」在未全部回传时即使当前已加载批次暂无命中也允许触发，逐批回传期间支持取消并保留已回传结果（取消时不写入不完整的二次搜索结果栏）。实时刷新发现新增匹配时更新总数，遇到尚未加载的结果则由后续分页按原文顺序补齐。新查询重置分页位置，取消当前页后可以继续滚动重试。 [适配器](../../LogRAM/SshLogDocument.cs)

独立 GUI 跨页复制原文使用现有 `read` 分批读取选区，适用上表的回传边界。搜索结果和右侧栏按已回传的文本复制。 [选区行为](001-local-log.md#独立-gui-的跨页选区)

## 本机 MCP

`search_log` 与 `read_log` 接收 `ssh://主机别名/绝对路径`。MCP 默认 Native，Native 不可用时自动回退 Python；设置进程环境变量 `LOGRAM_SSH_BACKEND=python` 可直接使用 Python。远程文档的工具响应与 `list_open_logs` 条目以 `sshBackend` 返回实际方案（`native`/`python`，本地文档为 `null`）。MCP 按 URI 缓存会话，远端路径保留大小写。同一个 URI 后续可用于读取、显式刷新和 `close_log`。轮转、截断或会话退出后，MCP 在相应调用时重新打开。远程查询按原文行号合并重叠上下文，回传优先保留匹配行。预算不足时以 `truncated` 提示，客户端可通过 `read_log` 读取所需片段。 [服务实现](../../LogRAM-mcp/McpServer.cs) · [调用示例](../../LogRAM-mcp/README.md#read-a-remote-linux-log-through-ssh)

## 失败与恢复

- 主机验证失败、登录失败、缓存不可写或无法启动所选工作进程时连接报错。修正配置或选用该主机支持的方案后可重新打开。传输中断或 SHA-256 校验失败保留旧缓存。内存不足时拒绝本次工作，索引在构建成功后才生效。 [会话](../../LogRAM/SshSession.cs) · [部署脚本](../../LogRAM/Remote/ssh_bootstrap.sh)
- 请求 Native 时，部署/启动（`SshSession.ConnectAsync`）或随后打开文件（`SshLogDocument.OpenAsync`）失败均自动以 Python 新开连接重试同一路径与编码；两种方案都失败时返回合并的两次错误。用户取消（令牌已取消）不触发回退。回退只决定本次会话的实际方案，不改写设置中的请求方案，因此下一次新连接或重连仍先试 Native（设置明确为 Python 时除外，包括 MCP/CLI 环境变量 `LOGRAM_SSH_BACKEND=python`）。会话存续期间的后续失败不中途切换工作进程，关闭或重连后重新按请求方案尝试。 [连接](../../LogRAM/SshSession.cs) · [打开](../../LogRAM/SshLogDocument.cs)
- 断线后通过刷新重连并重新索引。独立 GUI 对实时截断尝试重开，NPP 暂停实时并提示刷新。已断开的远端内存状态显示为不可用。 [GUI](../../LogRAM/MainWindow.xaml.cs) · [NPP 查看器](../../LogRAM.Npp.Viewer/ViewerForm.cs)

## 验收

协议和端到端连接有独立的验收入口。用本机测试工作进程和适配层，用隔离 Linux 主机对两种方案核对真实 SSH 登录、按哈希复用、前缀筛选、翻页、追加、重连、导出上限与关闭释放。 [AC-04](../TEST_STYLE.md#ac-04-ssh-远程查看) · [AC-05](../TEST_STYLE.md#ac-05-本机-mcp-查询-ssh-日志)
