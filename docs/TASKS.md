# LogRAM 任务

### T-001

补记 1.4.0 已发布能力。基线对应提交 `dd14e04`，文档补记日期为 2026-11-24。

| 工作 | 状态 | 依据 |
| --- | --- | --- |
| 确认基线范围 | 已确认 | [Q-01](INTAKE.md#q-01) · [Q-02](INTAKE.md#q-02) |
| 补记产品、领域规则和验收 | 已完成 | [产品](PRODUCT.md) · [领域规则](DOMAIN.md) · [复验](TEST_STYLE.md) |
| 补记架构、主要取舍和实现规格 | 已完成 | [架构](ARCHITECTURE.md) · [ADR-001](ADR/001-ssh-remote-worker.md) · [ADR-002](ADR/002-notepad-host-worker.md) · [本地规格](impl-spec/001-local-log.md) · [远程规格](impl-spec/002-ssh-log.md) |
| 建立维护与界面导航 | 已完成 | [维护指南](../AGENTS.md) · [界面规范](FRONTEND_STYLE.md) · [组件索引](COMPONENTS.md) |
| 校验文档与验收追踪 | 已通过 | 核对 21 份 Markdown 中的 219 个相对链接和图片，检查锚点、README 可达性及 P-01 至 P-05 的验收映射。 |

### 本次复验

2026-11-24 在 Windows 执行，目标框架为 `net8.0-windows`。使用 .NET SDK 11.0.100-rc.1.26425.128、.NET Desktop Runtime 8.0.29 和 Python 3.14.3。 [命令](TEST_STYLE.md#已有自检命令)

| 验证 | 结果 |
| --- | --- |
| 解决方案 Release x64 构建 | 五个托管项目构建通过，0 错误，0 警告。 |
| Python 工作进程测试 | 11 项通过。 |
| CLI SSH 自检 | 本机工作进程的配置、启动、分页、搜索、追加、限制、取消和错误恢复通过。 |
| NPP 查看器引擎自检 | 通过编码、查询、SSH 会话、取消、追加、导出与截断检查。 |
| MCP 自检 | 通过组合查询、上下文、缓存与追加刷新检查。 |
| 五行样例，AC-02 与 AC-03 | 实际 CLI JSON 和 MCP stdio 返回一致，命中第 2、4 行。进一步确认按行读取、缓存命中、关闭释放及源文件字节一致。 |

### 历史证据与复验范围

- 1.4.0 的 NPP 宿主、界面与原生包证据来自 2026-11-09 的 Notepad++ 8.9.8.1 x64/x86 便携版记录。约 3 GB 的对照计数与性能来自 1.3.3。 [插件验证](../LogRAM.Npp/VALIDATION.md)
- 桌面界面、真实 NPP 宿主、真实 OpenSSH 连接和大日志实测本次未重跑。对应环境与步骤见复验指南。 [界面与真实环境](TEST_STYLE.md#界面与真实环境)
- ADR 的备选方案按代码和历史记录补记。原始决策方及当时的方案比较待核实，已实施的行为以 1.4.0 为据。 [SSH 决策](ADR/001-ssh-remote-worker.md) · [宿主决策](ADR/002-notepad-host-worker.md)

### T-002

优化独立 GUI 与 Notepad++ 插件端的高级搜索与搜索结果交互（日期：2026-11-24）。

| 工作 | 状态 | 依据 |
| --- | --- | --- |
| 修复 WPF 输入框左侧重复内边距空白 | 已完成 | [App.xaml](../LogRAM/App.xaml) · [MainWindow.xaml](../LogRAM/MainWindow.xaml) |
| 修复高级搜索不区分大小写时无字母关键词失效 | 已完成 | [LogFileDocument.cs](../LogRAM/LogFileDocument.cs) · [LogSearchResult.cs](../LogRAM/LogSearchResult.cs) |
| 新增搜索结果行号固定（右侧按行号升序持久化） | 已完成 | [MainWindow.SearchPane.cs](../LogRAM/MainWindow.SearchPane.cs) · [ViewerForm.SearchPane.cs](../LogRAM.Npp.Viewer/ViewerForm.SearchPane.cs) |
| 新增搜索结果栏 `Ctrl+F` 浮动查找、全部展示与右侧 Tab 切换 | 已完成 | [MainWindow.SearchPane.cs](../LogRAM/MainWindow.SearchPane.cs) · [LogSession.cs](../LogRAM.Npp.Viewer/LogSession.cs) · [ViewerForm.SearchPane.cs](../LogRAM.Npp.Viewer/ViewerForm.SearchPane.cs) |
| Notepad++ 端同步高级搜索弹窗、固定与二次搜索 | 已完成 | [AdvancedSearchForm.cs](../LogRAM.Npp.Viewer/AdvancedSearchForm.cs) · [ViewerForm.cs](../LogRAM.Npp.Viewer/ViewerForm.cs) |
| 写入完成后按变更内容依次提交规范 | 已完成 | [维护指南](../AGENTS.md) |

#### 本次复验（T-002）

2026-11-24 在 Windows 执行，环境：.NET SDK `11.0.100-rc.1.26425.128`（目标 `net8.0-windows`）、.NET Desktop Runtime `8.0.29`、Python `3.14.3`。

| 命令 | 结果 |
| --- | --- |
| `dotnet build LogRAM.slnx -c Release -p:Platform=x64` | 全部 5 个托管项目通过，0 错误，0 警告。 |
| `python -B scripts/test_ssh_agent.py` | 11 项通过。 |
| `dotnet run --project LogRAM-cli/LogRAM-cli.csproj -c Release --no-build -- --ssh-self-test` | 通过。 |
| `dotnet run --project LogRAM.Npp.Viewer/LogRAM.Npp.Viewer.csproj -c Release --no-build -- --self-test` | 通过（含高级搜索不区分大小写多场景、固定排序与持久、二次搜索与远程会话回归）。 |
| `dotnet run --project LogRAM.Npp.Viewer/LogRAM.Npp.Viewer.csproj -c Release --no-build -- --ui-self-test` | 通过（含工具栏 5 组/8 图标、高级搜索对话框、固定、`Ctrl+F` 查找、右侧双 Tab 与会话隔离）。 |
| `dotnet run --project LogRAM-mcp/LogRAM-mcp.csproj -c Release --no-build -- --self-test` | 通过。 |
| `LogRAM.exe --ssh-ui-self-test <tmp>` | 通过（含输入框首字符偏移断言、高级搜索、固定、浮动查找、双 Tab 及深浅色/820px 截图核验）。 |
| `scripts/test-npp.ps1`（便携版 NPP 8.9.8.1 x64 `-AutoLog` / x86 `-AutoLog -Dark`） | 均从 `1.5.0-*-plugin-admin.zip` 解压后通过实机加载、自动接管、编码菜单、搜索、实时追加、跳转、多标签、导出、缩放、重启与退出检查。 |

- 待验证项：真实远程 OpenSSH 主机端到端联调本次未执行，按 [复验步骤](TEST_STYLE.md#界面与真实环境) 安排。

### T-003

执行项目可见性 P0 优化（日期：2026-12-01）。

| 工作 | 状态 | 依据 |
| --- | --- | --- |
| 更新 GitHub 仓库 Description 与 20 个精准 Topics | 已完成 | `gh repo edit` / `PUT repos/HBZHSN/LogRAM/topics` 实测生效 |
| 同步 Notepad++ 官方插件列表收录状态（PR #1220 & PR #1301）并置顶 Plugins Admin 入口 | 已完成 | [README.md](../README.md) · [README.zh-CN.md](../README.zh-CN.md) · [插件说明](../LogRAM.Npp/README.md) |
| 将英文升为默认 `README.md`，中文迁至 `README.zh-CN.md`，补齐徽章、3 GB 实测摘要、竞品对比与 FAQ | 已完成 | [README.md](../README.md) · [README.zh-CN.md](../README.zh-CN.md) |
| 迁移全仓库中文文档至 `README.zh-CN.md` 锚点并移除旧版 `README.en.md`、`dark.png`、`light.png` | 已完成 | [维护指南](../AGENTS.md) · `docs/` |
| 生成 1280×640 GitHub Social Preview 卡片 | 已生成（待网页上传） | [social-preview.png](images/social-preview.png) |

#### 本次复验（T-003）

2026-12-01 在 Windows 环境执行，使用 `gh` CLI 与 Python 3.14.3（Pillow 12.2.0）：

- `gh repo view HBZHSN/LogRAM --json description,repositoryTopics,usesCustomOpenGraphImage`：确认新 Description 与 20/20 Topics 已生效。
- 全仓库 Markdown 相对链接、图片路径与标题锚点脚本校验通过（核对 21 份 Markdown、236 个相对链接与 10 处 HTML 图片，0 断链、0 失效锚点）。
- 待完成项：GitHub 官方 API 不支持直接上传自定义 Social Preview，需在仓库网页 `Settings → General → Social preview` 手动上传 `docs/images/social-preview.png`。（已由维护者于 2026-12-01 上传并实测 `usesCustomOpenGraphImage: true`。）

### T-004

执行项目可见性 P1 优化（日期：2026-12-01）。

| 工作 | 状态 | 依据 |
| --- | --- | --- |
| 将 `LogRAM.Core`、`LogRAM-cli`、`LogRAM-mcp` 升级为跨平台 `net8.0` 并解耦 CLI 的 WPF 依赖 | 已完成 | [LogRAM.Core.csproj](../LogRAM.Core/LogRAM.Core.csproj) · [LogRAM-cli.csproj](../LogRAM-cli/LogRAM-cli.csproj) · [LogRAM-mcp.csproj](../LogRAM-mcp/LogRAM-mcp.csproj) |
| 建立公开可复现基准测试套件并实测 100 MB / 1 GB / 5 GB（含 100x 重复检索、MCP 缓存与 `ripgrep 15.2.0` 对照） | 已完成 | [run-benchmark.ps1](../benchmarks/run-benchmark.ps1) · [RESULTS.md](../benchmarks/RESULTS.md) · [BenchmarkRunner.cs](../LogRAM-cli/BenchmarkRunner.cs) |
| 配置 `LogRAM.Mcp` NuGet .NET Tool 与官方 MCP Registry `server.json`（`2025-12-11` schema）并本地打包安装自检 | 代码与打包就绪（待推送 NuGet / Registry） | [LogRAM-mcp.csproj](../LogRAM-mcp/LogRAM-mcp.csproj) · [server.json](../LogRAM-mcp/.mcp/server.json) · [LogRAM-mcp/README.md](../LogRAM-mcp/README.md) |
| 创建并通过 `winget validate` 校验的 WinGet 清单与 Scoop 清单 | 清单就绪（待向上游提 PR） | [packaging/README.md](../packaging/README.md) · [Scoop 清单](../packaging/scoop/logram.json) |
| 搭建 22 页中英双语 SEO 静态官网（含 `sitemap.xml`、`robots.txt`、`llms.txt`、JSON-LD）并配置 GitHub Pages 工作流与仓库 Homepage | 已构建并开启 Pages（待 push 触发首次部署） | [site/build.py](../site/build.py) · [pages.yml](../.github/workflows/pages.yml) |

#### 本次复验（T-004）

2026-12-01 在 Windows 11（Intel Core Ultra 7 270K Plus 24C/24T，63.4 GiB RAM）执行，.NET SDK `11.0.100-rc.1.26425.128`、Python `3.14.3`、`ripgrep 15.2.0`、`winget`：

- `dotnet build LogRAM.slnx -c Release -p:Platform=x64`：全部 5 个项目构建通过，0 错误。
- 自检回归：`scripts/test_ssh_agent.py`、`LogRAM-cli --ssh-self-test`、`LogRAM.Npp.Viewer --self-test`、`LogRAM-mcp --self-test` 全部通过。
- `benchmarks/run-benchmark.ps1 -Sizes '100MB','1GB','5GB'`：100 MB / 1 GB / 5 GB 全部运行通过，与 `ripgrep 15.2.0` 命中数 100% 一致（1 GB 100 次检索吞吐 36.4 GB/s，5 GB 35.7 GB/s，MCP 缓存态 `search_log` 27–85.7 ms、`read_log` 0.15–0.22 ms）。
- `dotnet pack LogRAM-mcp/LogRAM-mcp.csproj -c Release`：生成 `LogRAM.Mcp.1.5.0.nupkg`（136.6 KB，含 `.mcp/server.json`、`README.md`、`icon.png`），本地 `dotnet tool install` 后执行 `logram-mcp --self-test` 通过。
- `dotnet publish LogRAM-cli/LogRAM-cli.csproj -c Release -p:PublishProfile=win-x64`：解耦 WPF 后单文件体积由 69.51 MB 降至 33.53 MB。
- `winget validate --manifest packaging\winget\manifests\h\HBZHSN\LogRAM\1.5.0`：返回 `Manifest validation succeeded.`；Scoop JSON 校验通过。
- `python site/build.py` + 站点校验脚本：22 个 HTML 页面、22 组唯一标题与描述、22 条 `sitemap.xml` URL、全部内链/图片/JSON-LD 零错误；全仓 Markdown 相对链接与锚点校验通过。
- 2026-12-03 依据 Bing Webmaster Tools Live URL 检查（`Title too long` / `Meta Description too long or too short`）收紧全部 22 页标题（英文 47–53 字符、中文 27–32 字符）与描述（英文 137–152 字符、中文 76–107 字符），并在 `site/build.py` 内置长度与去重断言；同时在 `HBZHSN/HBZHSN.github.io` 根目录补充 `robots.txt` 指向 `https://hbzhsn.github.io/LogRAM/sitemap.xml`。
- 待外部账号操作项：`git push origin master` 触发 GitHub Pages 首次部署（已清除账号级旧自定义域名，`https://hbzhsn.github.io/LogRAM/` 且 `https_enforced: true`）、在 Google Search Console / Bing Webmaster Tools 提交 `sitemap.xml`、执行 `dotnet nuget push` + `mcp-publisher publish`、向 `microsoft/winget-pkgs` 与 Scoop 提交清单。

### T-005

2026-12-03 修复独立 GUI 和 Notepad++ 的 SSH 搜索结果只能浏览首批的问题。向下滚动自动请求后续批次，按原文顺序显示至最后一条。 [协议及恢复](impl-spec/002-ssh-log.md) · [验收](TEST_STYLE.md#ac-04-ssh-远程查看)

验证环境为 Windows 11、.NET SDK `11.0.100-rc.1.26425.128`、Python `3.14.3`、Notepad++ `8.9.8.1` x64/x86 专用便携目录，以及通过 Docker 在环回地址启动的 Debian / Python 3.11 OpenSSH 容器。

| 命令 | 结果 |
| --- | --- |
| `dotnet build LogRAM.slnx -c Release -p:Platform=x64` | 5 个项目构建通过，0 错误、0 警告。 |
| `python -B scripts/test_ssh_agent.py` | Windows 与隔离 Linux 各 11 项通过。覆盖每批 1000 条、长行触发字节上限及多批行号连续。 |
| `dotnet LogRAM-cli/bin/Release/net8.0/LogRAM-cli.dll --ssh-self-test` | 本机进程覆盖命中总数、分页取消重试和实时追加。在配置 `LOGRAM_SSH_TEST_*` 后，经真实 OpenSSH 传输验证 60 万行样例的搜索续页。 |
| `LogRAM.exe --ssh-ui-self-test <输出目录>` 和 `dotnet LogRAM.Npp.Viewer/bin/Release/net8.0-windows/LogRAM.Npp.Viewer.dll --ui-self-test` | 均从 1000 条滚动加载到 2105 条，行号顺序与原文一致。WPF 还验证了滚动条、滚轮和修改输入框后沿用已提交查询。 |
| `LogRAM.Npp.Viewer --self-test`、`LogRAM-mcp --self-test` | 均通过。 |
| `scripts/test-npp.ps1 -NotepadDirectory <便携目录> -AutoLog` | x64 浅色与 x86 深色通过。用更新后的查看器和 Core 程序集复验原生宿主，便携目录使用自带简体中文本地化。 |
| `python -B site/build.py` | 生成 22 个页面并通过站点构建断言。 |

独立版使用 `dotnet publish LogRAM/LogRAM.csproj -c Release -r win-x64 --self-contained true`，按 `program-files` 的单文件参数构建本地 `1.5.1`。发布包和 `C:\Program Files\LogRAM\LogRAM.exe` 的 SHA-256 一致，两处运行 SSH 界面自检均通过。保留 1.5.0 可执行文件备份和当前 SSH 窗口。下次启动独立版时加载更新后的程序。本机部署范围为独立版，Notepad++ 宿主复验使用便携目录。

### T-006

2026-12-07 增加本机 MCP 对 `ssh://` 日志的搜索、按行读取、缓存与关闭。远端沿用现有 OpenSSH 和 Python 工作进程。 [调用示例](../LogRAM-mcp/README.md#read-a-remote-linux-log-through-ssh) · [AC-05](TEST_STYLE.md#ac-05-本机-mcp-查询-ssh-日志)

验证环境为 Windows 11、.NET SDK `11.0.100-rc.1.26425.128`、Python 3.14.3，以及环回地址上的隔离 Debian OpenSSH 容器与 Python 3.11。

| 命令或测试 | 结果 |
| --- | --- |
| `dotnet build LogRAM.slnx -c Release -p:Platform=x64` | 5 个项目通过，0 错误、0 警告。 |
| `python -B scripts/test_ssh_agent.py` | Windows 与隔离 Linux 各 12 项通过，覆盖组合条件、行范围、上下文合并、16 KiB 长行和约 1 MiB 回传预算。 |
| `dotnet LogRAM-mcp/bin/Release/net8.0/LogRAM-mcp.dll --self-test` | 本地查询通过。设置 `LOGRAM_SSH_TEST_*` 后，经真实 OpenSSH 验证搜索、命中与上下文、缓存、重连和关闭。 |
| 同一隔离主机的 MCP 工具调用 | 同时打开两个大小写不同的文件。显式刷新读到追加，轮转后重新打开，批量关闭释放两个会话。 |
| CLI `--ssh-self-test`、NPP 查看器 `--self-test` 和 `--ui-self-test`、独立版 `--ssh-ui-self-test` | 现有本机工作进程、查询和滚动分页回归通过。 |
| `dotnet publish LogRAM-mcp/LogRAM-mcp.csproj -c Release -p:PublishProfile=win-x64 -p:Version=1.5.1` | 本地 x64 单文件构建通过。包内自检验证真实 SSH。stdio 调用验证工具发现、本地查询、非法别名校验和关闭。 |

将本地 1.5.1 更新到已配置的 `%LOCALAPPDATA%\Programs\LogRAM\LogRAM-mcp.exe`。安装文件与发布包 SHA-256 一致，从安装路径重新运行 SSH 自检及 `tools/list` 通过。原文件已备份，正在运行的旧 MCP 进程保留到客户端退出。验证用的 Linux 文件均来自隔离样例。

### T-007

2026-12-09 优化桌面端（独立 GUI 与 Notepad++ 查看器）SSH 搜索回传上限与二次搜索「全部」行为：单批搜索结果回传上限提升至约 10 MiB（不再受固定 1000 条限制，MCP 仍保持 `max_results` 与 1 MiB 约束）；结果区 `Ctrl+F` 二次搜索点击「全部」时，若仍有未回传的远程匹配，先按每批不超过约 10 MiB 连续回传全部剩余结果（支持取消与进度显示，且首批无命中时仍允许点击「全部」），再执行完整筛选并展示于右侧栏。 [SSH 规格](impl-spec/002-ssh-log.md) · [领域规则](DOMAIN.md#规则) · [AC-04](TEST_STYLE.md#ac-04-ssh-远程查看)

验证环境为 Windows、.NET SDK `11.0.100-rc.1.26425.128`（目标 `net8.0` / `net8.0-windows`）、Python `3.14.3`。

| 命令或测试 | 结果 |
| --- | --- |
| `dotnet build LogRAM.slnx -c Release -p:Platform=x64` | 5 个项目通过，0 错误、0 警告。 |
| `python -B scripts/test_ssh_agent.py` | 12 项通过，覆盖超过 1000 条短行单批回传、12 MiB 按 10 MiB 分批边界、16 KiB 单行截断、`maxReplyBytes` 校验及 MCP 1 MiB 上下文截断。 |
| `dotnet LogRAM-cli/bin/Release/net8.0/LogRAM-cli.dll --ssh-self-test` | 通过，覆盖 30 万行按 10 MiB 分批、追加计数、取消重试及完整翻页。 |
| `dotnet LogRAM.Npp.Viewer/bin/Release/net8.0-windows/LogRAM.Npp.Viewer.dll --self-test` | 通过。 |
| `dotnet LogRAM.Npp.Viewer/bin/Release/net8.0-windows/LogRAM.Npp.Viewer.dll --ui-self-test` | 通过，覆盖约 22 MiB 三批滚动加载，以及二次搜索「全部」在首批 0 命中和横跨三批时自动回传全部 2300 条并完整展示。 |
| `dotnet LogRAM-mcp/bin/Release/net8.0/LogRAM-mcp.dll --self-test` | 通过。 |
| `LogRAM.exe --ssh-ui-self-test <输出目录>`（同步等待退出码 0） | 通过，覆盖 10 MiB 提示文案、约 22 MiB 三批滚动/滚轮加载，以及二次搜索「全部」在首批 0 命中和横跨三批时自动回传全部 2300 条并完整展示。 |
| `python -B site/build.py` | 生成 22 个页面并通过站点构建校验。 |

- 按后续授权完成本机 GUI、MCP 与 CLI 的 `win-x64` 单文件 `1.5.1`（`ef6b4e8`）构建与备份替换，发布包与安装目标 SHA-256 一致，且从安装路径复跑自检全部通过：
  - GUI：`C:\Program Files\LogRAM\LogRAM.exe`（原版本备份为 `LogRAM-1.5.1-20261209-103851.exe.bak`），`--ssh-ui-self-test` 退出码 0 通过。
  - MCP：`%LOCALAPPDATA%\Programs\LogRAM\LogRAM-mcp.exe`（原版本备份为 `LogRAM-mcp-1.5.1-20261209-103851.exe.bak`，运行中的旧 MCP 进程保留到客户端重启），`--self-test` 通过。
  - CLI：`%USERPROFILE%\.local\bin\LogRAM-cli.exe` 与 `C:\Program Files\LogRAM\LogRAM-cli.exe`（原 1.5.0 均已备份为 `LogRAM-cli-1.5.0-20261209-103851.exe.bak`），两处 `--ssh-self-test` 均通过。
- 待验证项：真实远程 Linux OpenSSH 主机端到端联调与 Notepad++ 便携宿主集成回归本次未执行，可按 [复验指南](TEST_STYLE.md#界面与真实环境) 安排。

### T-008

2026-12-11 修复独立 GUI 原文、搜索结果和右侧栏因滚动换页而丢失选区的问题。拖选起点随原文行号或结果位置保留，滚出视野的内容仍可复制。 [选区规格](impl-spec/001-local-log.md#独立-gui-的跨页选区) · [AC-01](TEST_STYLE.md#ac-01-本地桌面查看)

验证环境为 Windows 11、.NET SDK `11.0.100-rc.1.26425.128`、.NET Desktop Runtime `8.0.29` 和 Python `3.14.3`。

| 命令 | 结果 |
| --- | --- |
| `dotnet build LogRAM.slnx -c Release -p:Platform=x64 --no-restore` | 5 个项目通过，0 错误、0 警告。 |
| `LogRAM/bin/x64/Release/net8.0-windows/LogRAM.exe --ssh-ui-self-test <输出目录>` | 通过。用本机 Python 工作进程和程序化滚轮事件核对向上及向下跨页拖选，比较三栏选区离屏后的复制文本，并核对复制命令的目标。 |
| `dotnet LogRAM.Npp.Viewer/bin/Release/net8.0-windows/LogRAM.Npp.Viewer.dll --ui-self-test` | 查看器现有交互回归通过。 |

待验证项包括实体鼠标、系统剪贴板和真实 OpenSSH。当前提交用于独立 GUI，本机安装版尚未更新。

### T-009

2026-12-11 增加 SSH Python 和 Native 方案。默认 Python，独立 GUI 在设置中选择，Notepad++ 在 SSH 对话框选择，MCP 可用 `LOGRAM_SSH_BACKEND=native`。Native 复用本地日志引擎。Python 改为 16 MiB 读取块、单遍索引、ASCII 字节匹配及最多四进程搜索。两种方案按 SHA-256 复用远端缓存。 [用户需求](INTAKE.md#2026-12-11-ssh-方案) · [实现规格](impl-spec/002-ssh-log.md) · [使用说明](GUIDE.zh-CN.md#ssh-远程日志)

验证环境为 Windows 11、.NET SDK `11.0.100-rc.1.26425.128`、Python 3.14.3、Notepad++ 8.9.8.1 x64/x86 专用便携目录，以及 WSL2 Ubuntu 24.04 隔离 OpenSSH 9.6p1、Python 3.12.3、.NET SDK 8.0.422 和 Clang 18。

| 命令或测试 | 结果 |
| --- | --- |
| `dotnet build LogRAM.slnx -c Release -p:Platform=x64 --no-restore` | 6 个项目通过，0 错误、0 警告。 |
| `python -B scripts/test_ssh_agent.py` | Windows 14 项通过，跳过 Linux 多进程项。Linux 15 项通过，含单遍读取、Unicode/GBK、分页和实际子进程搜索。 |
| `sh scripts/build-ssh-worker.sh linux-x64` 与 `linux-arm64` | 生成对应架构的 ELF，两个二进制的最高 glibc 符号版本为 2.34。arm64 在 QEMU 复验启动、内存状态、GBK、正则和增量读取。 |
| Windows CLI `--ssh-self-test` 和 MCP `--self-test` | 分别选 Python、Native，经真实 OpenSSH 验证路径前缀、60 万行样例的查询与续页、MCP 上下文、缓存重连和关闭。 |
| 隔离 OpenSSH 程序缓存 | 并发两次连接时恰有一次上传，后续连接核对原文件 inode、修改时间和 SHA-256。两种方案均能修复损坏缓存，错误上传保留原文件。另验证 Native GBK 搜索、追加原末行与轮转识别。 |
| WPF `--ssh-ui-self-test`、NPP 查看器 `--self-test` 和 `--ui-self-test` | 通过。核对两个方案可选、Python 默认，以及设置控件渲染。 |
| `scripts/test-npp.ps1 -NotepadDirectory <便携目录> -AutoLog` | x64 浅色、x86 深色通过原生宿主加载、编码、查询、追加、导出、重启与关闭。 |
| `dotnet publish LogRAM/LogRAM.csproj -c Release -r win-x64 --self-contained true`（单文件参数） | 生成含两种架构工作进程的独立 Windows x64 便携包，Native 真实 SSH 自检和 WPF 界面自检均通过。 |
| `python -B site/build.py` | 生成 22 个页面并通过构建校验。 |

同一台 Intel Core Ultra 7 270K Plus 的 WSL2 Linux 上使用同一份 514.7 MiB 合成 ASCII 日志。文件系统缓存已预热，各方案精确命中 183 行。搜索耗时为 8 次重复查询中的后 6 次中位数，测量工作进程 stdio 请求往返。

| 运行方式 | 打开 | 暖态明文搜索 |
| --- | ---: | ---: |
| 改动前 Python | 1418.7 ms | 2868.6 ms |
| 改动后 Python | 635.3 ms | 219.8 ms |
| Native AOT | 401.6 ms | 60.6 ms |
| 同引擎 .NET JIT 对照 | 343.9 ms | 59.2 ms |

待验证项为真实 Linux arm64 主机上的 SSH 联调，以及其他 CPU、编码和匹配密度的性能。

#### 本机部署

2026-12-11 将 `441ee00` 构建为 Windows x64 自包含单文件 `1.5.1`，保留现有安装路径与用户配置。使用 Windows .NET SDK `11.0.100-rc.1.26425.128`，CLI/MCP 沿用 `win-x64` 发布配置，GUI 使用原有单文件兼容打包参数。四处安装文件的 SHA-256 均与发布包一致，原文件在各自目录备份为 `*-1.5.1-20261211-124412.exe.bak`。

| 安装位置 | 从安装路径复验 |
| --- | --- |
| `C:\Program Files\LogRAM\LogRAM.exe` | `--ssh-ui-self-test` 和 Native `--ssh-self-test` 均通过。 |
| `%USERPROFILE%\.local\bin\LogRAM-cli.exe` 与 `C:\Program Files\LogRAM\LogRAM-cli.exe` | PATH 命中用户目录。PATH 入口的 Python 和 Native `--ssh-self-test` 均通过，Program Files 入口的 Native 自检通过。 |
| `%LOCALAPPDATA%\Programs\LogRAM\LogRAM-mcp.exe` | Python 和 Native `--self-test` 均通过。另以 stdio 验证 `initialize`、`tools/list`、搜索、缓存读取和关闭。 `codex mcp get logram` 确认仍指向该安装位置。 |

真实 SSH 复验使用 WSL2 Ubuntu 24.04 的隔离 OpenSSH 与测试样例。部署时已经运行的 Codex 会话保留原 MCP 进程，后续启动将读取新安装文件。

### T-010

2026-12-11 SSH 默认改为 Native 并增加失败回退：未明确设置为 Python 时每次连接先试 Native，部署/启动或打开失败自动以 Python 重开同一路径（下次连接仍先试 Native）；独立 GUI 底部状态栏与 NPP 底部状态条显示当前实际方案，回退时注明“Native 回退”，MCP 远程响应新增 `sshBackend` 字段。版本升级到 1.6.0（五个托管项目、Notepad++ 插件 `Version.rc` 与 MCP `server.json`，对齐 1.5.0 先例），并更新本机 GUI、CLI 与 MCP 安装文件。 [用户需求](INTAKE.md#2026-12-11-ssh-默认方案调整) · [实现规格](impl-spec/002-ssh-log.md) · [ADR-001](ADR/001-ssh-remote-worker.md#2026-12-11-native-默认与-python-回退)

验证环境为 Windows 11、.NET SDK `11.0.100-rc.1.26425.128`、Python 3.14.3，以及 Docker Desktop 中的隔离容器（`python:3.11-slim`，Debian Linux x86_64、OpenSSH、Python 3.11.18，经回环端口映射访问；60 万行样例含三行尾部样例，末行 `ERROR last`）。WSL 隔离 SSH 因其网络命名空间仅回环可用而放弃，改用该容器方案，验证后已移除测试容器与镜像。

| 命令或测试 | 结果 |
| --- | --- |
| `dotnet build LogRAM.slnx -c Release -p:Platform=x64` | 6 个项目通过，0 错误、0 警告。 |
| `python -B scripts/test_ssh_agent.py` | 15 项通过，跳过 1 项 Linux 多进程项。 |
| CLI `--ssh-self-test`、MCP `--self-test`、NPP 查看器 `--self-test` 与 `--ui-self-test`（本机构建） | 均通过，含 Native 默认与底部方案显示断言。 |
| GUI `--ssh-ui-self-test <临时目录>` | 通过。截图核对底部在 1100px 与 820px 宽度下实际方案完整可见（本机 Python 工作进程冒充 Native 回退后的文档显示 `SSH：Python（Native 回退）`）。 |
| Docker 真实 SSH，CLI 未设置 `LOGRAM_SSH_BACKEND` | 报告 `Native worker cache` 并通过配置、分页、搜索续页与缓存复用检查。 |
| Docker 真实 SSH，CLI `LOGRAM_SSH_BACKEND=python` | 报告 `Python worker cache` 并通过同一套检查，确认设置 Python 时不尝试 Native。 |
| Docker 真实 SSH，把远端 Native 缓存程序路径替换为非空目录后未设置环境变量运行 CLI 与 MCP 自检 | CLI 报告 `Python worker cache (Native fallback)` 并通过；MCP 搜索、上下文、缓存、重连与关闭通过（自检同时断言 `sshBackend` 为实际方案）。 |
| 恢复远端 Native 缓存后再次未设置环境变量运行 CLI 与 MCP 自检 | 均再次报告/使用 Native 并通过，确认每次连接先试 Native。 |

#### 本机部署

2026-12-11 将当前检出构建为 1.6.0（设置页与文件版本均为 1.6.0.0）：CLI、MCP 使用既有 `win-x64` 发布配置，GUI 使用单文件兼容参数，产物文件版本均为 `1.6.0.0`。四处安装文件与各自发布包 SHA-256 一致，原文件在各自目录备份为 `*-1.5.1-20261211-133039.exe.bak`（MCP 经 `scripts/install-mcp.ps1` 安装，先把运行中的旧文件移为备份，旧 MCP 进程保留到客户端重启，后续启动读取新文件）。

| 安装位置 | 从安装路径复验 |
| --- | --- |
| `C:\Program Files\LogRAM\LogRAM.exe` | `--ssh-self-test` 与 `--ssh-ui-self-test <临时目录>` 退出码均为 0。 |
| `%USERPROFILE%\.local\bin\LogRAM-cli.exe` 与 `C:\Program Files\LogRAM\LogRAM-cli.exe` | 两处 `--ssh-self-test` 均通过，PATH 入口为用户目录。 |
| `%LOCALAPPDATA%\Programs\LogRAM\LogRAM-mcp.exe` | `--self-test` 通过；stdio `initialize` 返回版本 `1.6.0`，`tools/list` 含四个工具；`codex mcp get logram` 仍指向该安装位置。 |

已保存的 SSH 方案设置保持不变（显式选 Python 的用户仍直接使用 Python），未保存该字段的设置在本次升级后默认为 Native。待验证项：Notepad++ 便携宿主集成回归、真实 Linux arm64 主机，以及 Native 已连接但打开阶段才失败的回退路径（本次真实 SSH 验证覆盖连接/部署阶段回退，打开阶段回退与连接层共用同一重试路径）。GitHub 1.6.0 发布资产、NuGet/官方 MCP Registry、winget/Scoop 清单与官网下载版本本次未更新，仍指向已发布的 1.5.0。

### T-011

2026-12-11 让中文关键词在不区分大小写时走快速搜索：普通搜索按统一规划选择精确字节或 ASCII 忽略大小写字节搜索，含非 ASCII 大小写字符的查询走无大小写锚点预筛选后解码验证，GBK 查询统一验证候选行；高级搜索、行范围搜索与结果二次查找复用同一规划，正则先提取顶层析取分支的强制字面量预筛选；SSH Python 工作进程同步字节锚点扫描与逐行锚点检查，Native 经本地引擎同步受益。版本升级到 1.6.1，并用 `scripts/update-local.ps1 -Version 1.6.1` 更新本机 GUI、CLI 与 MCP。 [搜索策略](impl-spec/001-local-log.md#搜索策略) · [需求记录](INTAKE.md#2026-12-11-中文快速搜索)

验证环境为 Windows 11（Intel Core Ultra 7 270K Plus）、.NET SDK `11.0.100-rc.1.26425.128`（目标 `net8.0` / `net8.0-windows`）和本机 Python。

| 命令或测试 | 结果 |
| --- | --- |
| `dotnet build LogRAM.slnx -c Release -p:Platform=x64` | 6 个项目通过，0 错误、0 警告。 |
| `python -B scripts/test_ssh_agent.py` | 16 项通过，跳过 1 项 Linux 多进程项。新增中文、混合大小写、Emoji 与 GBK 字节路径用例。 |
| `dotnet LogRAM.Npp.Viewer/bin/Release/net8.0-windows/LogRAM.Npp.Viewer.dll --self-test` | 通过。覆盖中文忽略大小写精确字节、ASCII 与中文混合、Emoji/数字、含非 ASCII 大小写字符的锚点候选、无锚点时回退解码的 `Москва` 语义、GBK 候选验证与第二字节误命中防护、高级搜索、正则字面量预筛选、行范围搜索和二次查找。 |
| NPP 查看器 `--ui-self-test`、MCP `--self-test`、CLI `--ssh-self-test`、`LogRAM.exe --ssh-ui-self-test <临时目录>` | 均通过。 |
| 本机打开文档纯搜索计时（199,089,468 字节、2,200,000 行合成中文日志，暖态重复搜索） | 不区分大小写搜索 `委托失败` 约 24 ms（22 条），对照 `ERROR` 约 40 ms（44 条）；正则 `委托失败\|资金不足` 约 44 ms（44 条）。 |

#### 本机部署

2026-12-11 以 `scripts/update-local.ps1 -Version 1.6.1` 将四个托管项目与 NPP 查看器、`Version.rc`、`server.json`、MCP 版本回退值和 MCP README 示例版本同步到 1.6.1，发布并安装 GUI、CLI 与 MCP。四处安装文件的文件版本均为 `1.6.1.0`，CLI 与 MCP 的 SHA-256 与发布产物一致（CLI `3DAB1660…`、MCP `C9213095…`、GUI `F723DEF6…`）。旧文件备份为同目录 `*-1.6.0-20261211-135717.exe.bak`。脚本的安装后自检（两个 CLI 路径的 `--ssh-self-test`、MCP `--self-test` 与 stdio `initialize`/`tools/list`、GUI `--ssh-self-test` 与 `--ssh-ui-self-test`）全部通过。运行中的旧 GUI/MCP 进程在替换时已改名备份，下次启动读取新文件。安装路径 CLI 对同一合成样例以 `-s 委托失败 --count-only` 端到端（含载入）返回 22 条，约 282 ms。

待验证项：真实远程 Linux OpenSSH 主机上的 Python 中文搜索与 Notepad++ 便携宿主集成回归本次未执行；GitHub 1.6.1 发布资产、NuGet/官方 MCP Registry、winget/Scoop 清单与官网下载版本本次未更新，仍指向已发布的 1.5.0。

### T-012

2026-12-11 将产品版本号收敛为单一来源：根目录新增 `Directory.Build.props` 作为唯一版本源（当前 1.6.2），删除五个托管项目各自的 `<Version>`（`LogRAM.SshWorker` 也随之统一）。构建时派生：全部程序集版本由 MSBuild 自动导入；SSH Python 工作进程改为模板文件，`LogRAM.Core` 构建时将 `__LOGRAM_VERSION__` 替换为该版本后嵌入（源文件不再写死版本，`scripts/test_ssh_agent.py` 改为校验模板占位符与唯一版本源）；NPP 插件由 CMake 读取该版本生成 `Version.rc`（模板 `Version.rc.in`，`-DLOGRAM_VERSION` 可覆盖），`Plugin.cpp` 的 About 文本改由同一变量编译期注入（原写死 1.4.0）；MCP `.mcp/server.json` 由新增的 `scripts/bump-version.ps1` 同步（程序集版本回退值改 `unknown`，MCP README 示例改用不带版本与通配符），`LogRAM-mcp` 构建时校验 `server.json` 与唯一版本源一致。`scripts/build-npp.ps1`、`benchmarks/run-benchmark.ps1` 改从唯一版本源/构建产物取版本；官网 `site/build.py` 默认跟随唯一版本源、可用 `LOGRAM_RELEASE_VERSION` 覆盖，页面中写死的 1.5.0 改为模板变量，Pages 工作流新增“发布 Release 时触发构建并自动取最新正式 Release 版本”。本地个人脚本 `scripts/update-local.ps1`（gitignore，不入仓）改为委托 `bump-version.ps1`。工作区原有未提交的 SSH 工作进程版本核对改动保持原样，提交时仅纳入本任务的版本相关变更。 [维护指南](../AGENTS.md#版本维护) · [复验命令](TEST_STYLE.md#已有自检命令)

验证环境为 Windows 11、.NET SDK `11.0.100-rc.1.26425.128`、Python `3.14.3`、CMake `3.29.2` 与 MinGW-w64 g++ `13.2.0`（仓库路径含 `#`，MinGW 构建在无 `#` 的临时副本目录验证）。

| 命令 | 结果 |
| --- | --- |
| `dotnet build LogRAM.slnx -c Release -p:Platform=x64` | 6 个项目通过，0 错误、0 警告；六个程序集文件版本均为 `1.6.2.0`，Core 中间目录生成的 `ssh_agent.py` 为 `WORKER_VERSION = "1.6.2"`。 |
| `.\scripts\bump-version.ps1 -CheckOnly` | 通过；人为把 `server.json` 改为 `0.0.0` 后被检出漂移，再以 `-Version 1.6.2` 修复并复验通过。 |
| `dotnet build LogRAM-mcp/LogRAM-mcp.csproj -c Release -p:Version=9.9.9` | 按预期被 `server.json` 一致性校验拦截并报错。 |
| `python -B scripts/test_ssh_agent.py` | 17 项通过，跳过 1 项 Linux 多进程项。 |
| CLI `--ssh-self-test`、MCP `--self-test`、NPP 查看器 `--self-test` 与 `--ui-self-test`、GUI `--ssh-ui-self-test <临时目录>` | 均通过（含嵌入生成的工作进程版本核对）。 |
| CMake MinGW 构建 `LogRAM.Npp`（临时副本目录） | `LogRAM.Npp.dll` 文件版本与产品版本均为 `1.6.2`，路由自检通过；`-DLOGRAM_VERSION=9.9.9` 时生成资源为 `9,9,9,0`。 |
| `dotnet pack LogRAM-mcp/LogRAM-mcp.csproj -c Release -o artifacts/nuget` | 生成 `LogRAM.Mcp.1.6.2.nupkg`，包内 `.mcp/server.json` 两个版本字段均为 `1.6.2`。 |
| `python -B site/build.py`（默认与 `LOGRAM_RELEASE_VERSION=1.5.0`） | 均生成 22 页；默认跟随 `1.6.2` 且生成 HTML 无残留 `1.5.0`，设环境变量时跟随指定已发布版本。 |
| `.\scripts\update-local.ps1 -VersionOnly -Version 1.6.2`、各改动脚本语法解析 | 通过（0 解析错误）；基准脚本版本派生取构建程序集 `1.6.2`。 |

待验证项：NPP 便携宿主实机回归（`scripts/test-npp.ps1`）与 MSVC 生成器构建（x86/arm64）本次未执行，真实远程 Linux OpenSSH 主机上的生成工作进程联调沿用此前隔离容器方案后续复验；GitHub Pages 工作流的“最新 Release”解析未在 Actions 实跑（本地以环境变量覆盖同等路径验证）；README 与 winget/Scoop 清单仍指向已发布的 1.5.0，正式发布 1.6.2 时再更新（见 T-010/T-011 待验证项）。

### T-013

2026-12-11 高级搜索取消 ASCII 限制，关键词支持任意字符：删除独立 GUI 弹窗运行与搜索框直接输入的 ASCII 校验、NPP 弹窗的 ASCII 校验和双语相关提示。底层本地、Native 与 Python SSH 此前已按 [T-011](TASKS.md#t-011) 以精确字节、ASCII 忽略大小写字节、无大小写锚点预筛选加解码验证或逐行解码支持 Unicode，本次放开界面层后，中文、中英文混合、Emoji、西里尔等非 ASCII 大小写字符和全角标点均可作包含/排除关键词，区分大小写保持精确语义。同时给 `in(...);notin(...)` 语法增加反斜杠转义（`\`、`,`、`;`、`(`、`)`）：弹窗收集的任意关键词经 `AdvancedSearchQuery.Format` 生成文本、`TryParse` 解析往返不被分隔符拆错，手写转义同样有效，无特殊字符的旧查询格式与解析不变。本任务随在途的 1.6.2（[T-012](TASKS.md#t-012) 唯一版本源），未再升版，本机安装未更新。 [需求记录](INTAKE.md#2026-12-11-高级搜索全字符支持) · [搜索策略](impl-spec/001-local-log.md#搜索策略) · [领域规则](DOMAIN.md#规则)

验证环境为 Windows 11、.NET SDK `11.0.100-rc.1.26425.128`（目标 `net8.0` / `net8.0-windows`）和本机 Python。

| 命令或测试 | 结果 |
| --- | --- |
| `dotnet build LogRAM.slnx -c Release -p:Platform=x64` | 6 个项目通过，0 错误、0 警告（含本次全部改动的编译）。 |
| `python -B scripts/test_ssh_agent.py` | 17 项通过，跳过 1 项 Linux 多进程项。新增西里尔字母与 Emoji 组合词条、含 `,` / `;` 与全角标点的词条断言。 |
| `dotnet LogRAM.Npp.Viewer/bin/Release/net8.0-windows/LogRAM.Npp.Viewer.dll --self-test` | 通过。新增中文、西里尔字母、Emoji、全角标点高级搜索，以及含 `, ; ( ) \` 的词条经 `Format` 往返、转义手写查询和 `Format`/`TryParse` 全词条往返断言。 |
| 同程序 `--ui-self-test` | 通过。新增 WinForms 高级搜索弹窗提交非 ASCII 与转义分隔符关键词的断言。 |
| `dotnet LogRAM-cli/bin/Release/net8.0/LogRAM-cli.dll --ssh-self-test`、`dotnet LogRAM-mcp/bin/Release/net8.0/LogRAM-mcp.dll --self-test` | 均通过。 |
| CLI 端到端样例（转义、非 ASCII 大小写、中文 `--any`） | `in(值a\,b,中文错误);notin(失败)` 命中第 1 行，`in(москва)` 命中西里尔行，`--any 委托失败` 的 JSON `matchCount` 为 1，均为预期。 |
| `.\scripts\bump-version.ps1 -CheckOnly` | 通过，当前版本 1.6.2 与唯一版本源一致。 |

待验证项：独立 GUI `--ssh-ui-self-test <临时目录>` 本次在提交前混合工作区快照上复跑时失败于另一在途搜索滚动条改动的新增断言，且其后该改动一度处于编译中间状态（与本任务无关的 `RenderPinMarkers` 重载错误）；其后同一混合工作区复跑已通过（含本任务断言）。本任务三批提交（`be2109c`、`3306b3f`、`c0bd9b9`）完成后，将 HEAD 归档到干净目录构建并复跑全部自检：解决方案构建、Python 协议测试、Viewer `--self-test` 与 `--ui-self-test`、CLI/MCP 自检和 GUI `--ssh-ui-self-test`（含本任务新增的中文高级搜索直搜与弹窗提交断言）均通过。NPP 便携宿主集成回归与真实远程 Linux OpenSSH 主机联调本次未执行（SSH 协议未变，Python 工作进程匹配器由本地协议测试覆盖）。

### T-014

2026-12-11 优化独立 GUI 与 Notepad++ 查看器的 SSH 搜索结果纵向滚动条：滑块大小和位置改按远端命中总数规划，不再只按已回传数量绘制。拖动滚动条或滚轮超出已回传范围时，界面停留在已加载末页显示、滑块停留在目标位置，逐批续传后续批次（每批约 10 MiB）直到目标位置可达或全部回传；拖到底部一次即显示最后一页，无需反复拖动。取消、失败或切换标签时回到实际已加载页，之后可继续滚动重试；本地文档滚动条按已有结果计数，行为不变。 [SSH 规格](impl-spec/002-ssh-log.md) · [验收](TEST_STYLE.md#ac-04-ssh-远程查看)

验证环境为 Windows 11、.NET SDK `11.0.100-rc.1.26425.128` 与本机 Python 工作进程。

| 命令 | 结果 |
| --- | --- |
| `dotnet build LogRAM.slnx -c Release -p:Platform=x64 --no-restore` | 通过，0 错误、0 警告。 |
| `LogRAM.exe --ssh-ui-self-test <临时目录>` | 通过（含新增断言：拖到底部时滑块按总数停在轨道底部且等待期间不回弹，一次拖到底逐批加载至 2300 条并显示 `PAGE 2300` 所在页；滚轮滚动 1500 行只续传到目标可达，第二次滚轮到达最后一页）。 |
| `dotnet LogRAM.Npp.Viewer/bin/Release/net8.0-windows/LogRAM.Npp.Viewer.dll --ui-self-test` | 通过（含新增断言：从首批一次滚动到 2300 抵达末条；滚动到首批条数附近只续传到第二批）。 |
| `dotnet LogRAM.Npp.Viewer/bin/Release/net8.0-windows/LogRAM.Npp.Viewer.dll --self-test`、`dotnet LogRAM-cli/bin/Release/net8.0/LogRAM-cli.dll --ssh-self-test` | 均通过。 |
| `python -B scripts/test_ssh_agent.py` | 17 项通过，跳过 1 项 Linux 多进程项。 |

待验证项：真实远程 Linux OpenSSH 主机上的拖动到底部、实体鼠标滚轮与 Notepad++ 便携宿主集成回归本次未执行，后续按 [AC-04](TEST_STYLE.md#ac-04-ssh-远程查看) 复跑。期间工作区并行在途改动（T-013 及原文固定功能）一度处于编译中间状态导致 NPP 项目暂不可编译，待其补齐后全量构建（0 错误、0 警告）与上述 UI/引擎自检已在最终工作区复跑通过。

### T-015

2026-12-11 优化桌面端固定功能：独立 GUI 与 NPP 查看器的原文（顶部日志）行号现在也可点击固定或取消固定，不再仅限于搜索结果区；原文右键菜单提供相同的固定或取消固定入口。原文、搜索结果和右侧栏共用同一份按原始行号升序、跨搜索保留的固定集合，三处行号列同步渲染固定标记（从右侧栏或搜索区取消固定时原文标记同样刷新）。原文入口取当前页实际行文本，因此不要求该行是当前搜索命中；远程文档只允许固定文本已回传的当前页行，避免空快照。 [用户需求](INTAKE.md#2026-12-11-原文行号固定) · [领域规则](DOMAIN.md#规则) · [桌面固定行](impl-spec/001-local-log.md#桌面固定行) · [AC-01](TEST_STYLE.md#ac-01-本地桌面查看)

验证环境为 Windows、.NET SDK `11.0.100-rc.1.26425.128`（目标 `net8.0` / `net8.0-windows`）和本机 Python 工作进程。

| 命令 | 结果 |
| --- | --- |
| `dotnet build LogRAM.slnx -c Release -p:Platform=x64 --no-restore` | 6 个项目通过，0 错误、0 警告。 |
| `dotnet LogRAM.Npp.Viewer/bin/Release/net8.0-windows/LogRAM.Npp.Viewer.dll --self-test` | 通过。 |
| `dotnet LogRAM.Npp.Viewer/bin/Release/net8.0-windows/LogRAM.Npp.Viewer.dll --ui-self-test` | 通过。新增断言：点击原文行号固定或取消固定与搜索区来源合并为同一升序时间线；原文右键菜单生成固定入口并可切换；远程原文行号点击只固定已回传页文本（第 2 行 `ERROR remote`），点击原文文本不固定。 |
| `LogRAM/bin/x64/Release/net8.0-windows/LogRAM.exe --ssh-ui-self-test <临时目录>` | 通过（退出码 0）。新增断言：原文行号栏为手型光标并显示固定提示；点击原文第 3 行行号将其固定（该行不是当前 `in(404)` 命中）并与搜索区固定行合并升序显示，原文行号列出现固定标记（截图放大核对第 2、3、5 行的标记条与底纹）；再次点击取消固定；原文右键菜单入口可固定或取消固定第 6 行。 |
| `dotnet LogRAM-cli/bin/Release/net8.0/LogRAM-cli.dll --ssh-self-test`、`dotnet LogRAM-mcp/bin/Release/net8.0/LogRAM-mcp.dll --self-test` | 均通过。 |
| `python -B scripts/test_ssh_agent.py` | 17 项通过，跳过 1 项 Linux 多进程项。 |

待验证项：实体鼠标在原文行号列上的点击定位（自检以 WPF 的 `TogglePinLogLine` 与 NPP 的 `HandleSourceCellClick` 入口验证切换逻辑，WPF 的行号坐标换算与搜索区共用同一处理）与 NPP 便携宿主集成回归（`scripts/test-npp.ps1`）本次未执行；提交时 T-014 滚动条改动先行落入版本库，本任务在其上叠加，提交后在干净检出上复跑上述自检。

### T-016

2026-12-11 修正 SSH Native 中文搜索慢的部署遗漏并增加远端版本显示：1.6.1 本机安装嵌入的仍是此前构建的旧 Native 二进制（`artifacts/ssh-worker/` 没有随本地引擎改动重建，远端哈希核对命中旧缓存，中文不区分大小写继续逐行解码）。两个工作进程在就绪消息中报告版本（Python 模板由构建替换 `__LOGRAM_VERSION__`，Native 报告 Core 程序集版本），客户端连接时核对期望版本，不一致（含无版本字段的旧二进制）即重新连接并强制上传当前构建，下一轮再核对；独立 GUI 底部状态与 NPP 状态条在方案旁显示远端版本（如 `SSH：Native · 远端 v1.6.2`，无版本时显示未知），MCP 远程响应新增 `sshWorkerVersion` 字段。在 Docker（`mcr.microsoft.com/dotnet/sdk:8.0` + Clang 与 aarch64 交叉工具链，`objcopy`/`strip` 用交叉版垫片）重建 linux-x64/arm64 工作进程，并以 `scripts/update-local.ps1 -SkipVersionUpdate` 发布安装当前 1.6.2（[T-012](TASKS.md#t-012) 唯一版本源）。 [SSH 规格](impl-spec/002-ssh-log.md) · [T-011](TASKS.md#t-011)

验证环境为 Windows 11、.NET SDK `11.0.100-rc.1.26425.128`（目标 `net8.0` / `net8.0-windows`）、本机 Python 与 Docker SDK 8.0 容器。

| 命令或测试 | 结果 |
| --- | --- |
| `.\scripts\bump-version.ps1 -CheckOnly` | 通过，当前版本 1.6.2 与唯一版本源一致。 |
| `dotnet build LogRAM.slnx -c Release -p:Platform=x64` 与 Python、NPP 查看器、CLI、MCP、GUI 自检 | 均通过（Python 17 项含工作进程版本模板与就绪版本断言；GUI/NPP 界面自检含底部远端版本断言）。 |
| Docker 中对同一 199,089,182 字节中文样例的新旧 Native 二进制协议直测 | 旧二进制就绪消息无版本字段，搜索 `委托失败` 约 0.47 秒（22 条）；新二进制报告 `1.6.2`，搜索约 0.02 秒（22 条）。 |
| `scripts/build-ssh-worker.sh linux-x64/linux-arm64`（Docker 容器内） | 双架构 ELF 重建成功（x64 与 arm64 架构字节核对无误）；`ssh_bootstrap.sh` 语法检查通过。 |
| `.\scripts\update-local.ps1 -SkipVersionUpdate` | 1.6.2 发布并安装完成，安装后自检全部通过；旧安装备份为同目录 `*-1.6.2-20261211-143341.exe.bak`。 |

待验证项：真实远程 Linux OpenSSH 主机复测需重启本机 GUI 后重新连接（客户端按哈希上传新二进制，底部应显示 `SSH：Native · 远端 v1.6.2`）；Notepad++ 便携宿主集成回归本次未执行。

### T-017

2026-12-11 AI Agent 配对性能实测与文档同步：先以 Muse Ember 1.1 Free（max）与 DeepSeek V4.1 Flash（max）各跑 MCP / 基线四组六题全量考卷（同一约 1.43 GB / 9,779,455 行真实日志），建立计数锚点并向用户报告实测值；再把 LogRAM MCP 以 `opencode mcp add logram --global` 注册到本机 OpenCode，并以 Darwin 180B（`local/darwin-180b#xhigh`，本机 vLLM）跑配对实验：原定 30 轮、每轮同一套紧凑四题由 MCP 组（仅 LogRAM）与基线组（禁用 LogRAM、shell `rg` + 小范围读行）并发作答、轮间串行，按预定早停规则在第 10 轮判定停测。统计由本机 OpenCode 会话数据库只读复算（token 列、工具 `ran → completed` 并集、assistant 步数），不采用子代理自报；总墙钟不作指标（本地模型速度不稳定）。结果：工具时长 MCP 每轮中位数 5.02 秒对基线 58.01 秒（10/10 轮 MCP 更快，配对中位比值 12.7×）；累计新鲜 tokens 4,330,273 对 5,647,079（−23.3%）；费用（输入 ¥0.80/M、输出及推理 ¥2.70/M、缓存 ¥0.10/M；本地接口上报 cache_read 为 0）¥3.76 对 ¥4.98（−24.5%）；步数 135 对 153。tokens/费用逐轮 7/10 占优、前后半中位比翻转；第 6 轮基线 347.4 秒为一条误用 `rg` 输出约 251 MB 被截断的离群值，不改变方向。同步 [RESULTS.md §4](../benchmarks/RESULTS.md)、[benchmarks/README.md](../benchmarks/README.md)、双语 README 性能章节与 site 双语 benchmarks 页，原始逐会话数据存 [agent-benchmark-2026-12-11.json](../benchmarks/agent-benchmark-2026-12-11.json)；未改版本号与发行下载指针（仍为已发布版本指针，正式发布时再更新）。

验证环境为 Windows 11、本机 OpenCode 与本机 vLLM（Darwin 180B）；四组锚点核验另经 OpenRouter 的 Muse Ember 1.1 Free 与 DeepSeek V4.1 Flash（均 max）。

| 命令或测试 | 结果 |
| --- | --- |
| `opencode mcp add logram --global -- "<本机安装路径>\LogRAM-mcp.exe"` | 注册成功；本会话工具目录即时出现 `logram` 的 `search_log` / `read_log` / `list_open_logs` / `close_log`，实测搜索、缓存列表与关闭均正常。 |
| 10 轮配对子代理（`local/darwin-180b#xhigh`，每轮 MCP/基线并发、轮间串行，共 20 会话） | 全部正常结束（`succeeded`），无报错步；仅第 1 轮 MCP 组 1 次 3 ms 级 execute 空错误。注册表存于本机临时目录 `logram_bench_30/results.jsonl`。 |
| 只读统计脚本复算会话数据库（token / 工具时长并集 / 步数）→ `benchmarks/agent-benchmark-2026-12-11.json` | 20 会话逐项复算完成；逐轮配对、胜出轮数与前后半中位比按脚本输出写入 RESULTS §4；JSON 合法性校验通过。 |
| `python -B site/build.py` | 双语站点生成通过；新增 Agent 配对章节出现在 benchmarks 页（构建输出已核对）。 |

待验证项：tokens/费用逐轮波动较大（7/10 且前后半翻转），如需更稳的结论可续跑第 11–30 轮（协议与统计方法已存于临时目录，入仓数据可作前 10 轮基线）；冷页缓存/冷盘条件下未测（本次为热 OS 页缓存，MCP 每轮 `close_log` 后重载约 1.5 GB 的时间已含在工具时长内）；官网 Pages 待推送后由工作流按最新 Release 重新生成。

### T-018

2026-12-11 发布 1.6.3：版本号在此前工作中已改至 1.6.3（`Directory.Build.props` 与 MCP `server.json` 同步），本次按 [发布 skill](../.agents/skills/logram-release/SKILL.md) 全流程执行——`update-local.ps1 -SkipVersionUpdate` 完成解决方案构建、CLI/MCP/GUI 发布安装与安装后自检；分批提交（benchmark 文档、T-017 记录、升版、`.gitignore`）并推送；GUI 按 `win-x64` profile（含 `WrapAsSingleExe` 目标）与 `win-x64-fd` profile 分别发布自包含与框架依赖资产并逐个运行 `--ssh-self-test`；`build-npp.ps1` 完成 x64/x86 插件构建（x86 清除指向旧盘符的 CMake 缓存后通过，路由测试与查看器自检通过）；更新 README、Scoop、WinGet 新清单（`1.6.3/` 并通过 `winget validate`）、官网下载表的版本号指针与哈希（fd 资产因 Core 内嵌两个 Linux SSH 工作进程由约 1.6 MB 增至约 14 MB，相关“小于 2 MB”表述同步改掉）并推送。发布方式变更：自本版起主程序与 Notepad++ 插件合并到同一个 GitHub Release（不再单独建 `npp-<版本>` Release），[LogRAM 1.6.3](https://github.com/HBZHSN/LogRAM/releases/tag/1.6.3) 含 8 个资产：`LogRAM-win-x64.exe`（78,956,032 字节）、`LogRAM-win-x64-fd.exe`（13,696,057）、`LogRAM-cli.exe`（40,920,432）、`LogRAM-mcp.exe`（40,939,161）、`LogRAM.Npp-1.6.3-x64.zip` / `-x64-plugin-admin.zip` / `-x86.zip` / `-x86-plugin-admin.zip`。官网 Pages 环境原仅允许 `master` 部署导致 Release 事件运行被拒，本次已补 `*` tag 策略（线上站点由合并指针推送后的 master 运行成功部署，未重跑旧 tag 运行以免覆盖）。官方插件列表更新已提交 PR [notepad-plus-plus/nppPluginList#1329](https://github.com/notepad-plus-plus/nppPluginList/pull/1329)（x64/x86 条目改为 1.6.3，下载路径指向主 Release，`id` 为对应 plugin-admin zip 的 SHA-256）。

验证环境为 Windows 11、.NET SDK `11.0.100-rc.1.26425.128`（本机发布）与 `10.0.302`（GUI 两个发布 profile 资产）、CMake + VS2022/MinGW（NPP）、本机 vLLM。

| 命令或测试 | 结果 |
| --- | --- |
| `scripts\bump-version.ps1 -CheckOnly` | 通过，1.6.3 与唯一版本源一致。 |
| `scripts\update-local.ps1 -SkipVersionUpdate` | 构建 0 错误；GUI/CLI/MCP 发布并安装至本机路径（旧版已备份）；CLI 两处 `--ssh-self-test`、MCP `--self-test` 与 stdio 版本核对、GUI `--ssh-self-test` / `--ssh-ui-self-test` 均通过。 |
| GUI 双 profile 发布与资产自检 | `win-x64`（自带封装目标，图标须用 `LogRAM.ico`）与 `win-x64-fd` 资产的 `--ssh-self-test` 退出码均为 0，文件版本 1.6.3.0。 |
| `scripts\build-npp.ps1`（x64）与 `-Architecture x86` | 均通过路由自检与查看器 `--self-test` / `--ui-self-test`，四个 zip 生成；x86 首次因旧 CMake 缓存指向旧盘符失败，清缓存后通过。 |
| `winget validate --manifest packaging\winget\manifests\h\HBZHSN\LogRAM\1.6.3`、`python -B site/build.py` | 均通过（官网构建需注意英文描述长度上限，已缩短）。 |
| `gh release view 1.6.3 --json assets` | 8 个资产大小与 digest 与本地 SHA-256 逐一一致。 |
| `gh pr create`（nppPluginList #1329） | PR 已创建（提交时状态为 open，待上游合并）。 |

待验证项：官方插件列表 PR 合并前，Plugins Admin 中仍显示 1.5.0（手动包已可安装 1.6.3）；`microsoft/winget-pkgs` 提交与 NuGet（`LogRAM.Mcp`）推送本次未做（仓内清单已备、README 的 dnx 示例仍指 1.5.0，正式推送时再同步）；正在运行的 GUI 与本会话 MCP 进程仍是旧进程，重启后生效（磁盘上的本机安装已是 1.6.3）。

### T-019

2026-12-11 全面重构 LogRAM 双语官网、`README.md` 与 `README.zh-CN.md`：中英文统一品牌 Slogan `FAST IS EVERYTHING`；新增单一数据源 SVG 图表生成器 `site/charts.py`，由 `benchmarks/results.json` 与 `benchmarks/agent-benchmark-2026-12-11.json` 自动产出 8 张深浅色双语 GitHub 兼容 SVG 图表（`docs/images/charts/`）供官网与 README 复用，同步扩展 `.github/workflows/pages.yml` 路径触发为 `benchmarks/*.json` 并刷新 `docs/images/social-preview.png`（1280×640，移除过时版本号标签）；重构 22 页静态官网为深浅双主题与响应式布局（首页含真实产品舞台切换、100 MB / 1 GB / 5 GB 交互式检索竞赛组件、AI Agent 10 轮配对实测卡片、Bento 核心能力可视化与四入口选项卡，子页同步更新至 1.6.3 真实能力含 SSH Native AOT + Python 回退、MCP `ssh://`、中文快搜与三栏行号固定，保留全部 URL、`sitemap.xml`、`robots.txt`、`llms.txt` 与 JSON-LD 并修正 `llms.txt` 旧 `npp-` tag 链接）；将中英文 README 精简至视觉优先的 ~113 行项目门面，详细操作、快捷键、SSH/CLI/MCP 说明、竞品对比、FAQ 与构建自检迁移至 [docs/GUIDE.md](GUIDE.md) 与 [docs/GUIDE.zh-CN.md](GUIDE.zh-CN.md)，并同步更新仓内文档相对锚点链接。本次未修改软件业务逻辑。

验证环境为 Windows 11、Python `3.14.3`、Node.js `v22.20.0`、Google Chrome `159.0.8154.58`（headless CDP）。

| 命令或测试 | 结果 |
| --- | --- |
| `python -B site/build.py` | 通过：生成 22 页 HTML + 8 张共享 SVG + `sitemap.xml` / `robots.txt` / `llms.txt`，全部 SEO 标题/描述长度与去重断言通过。 |
| `.\scripts\bump-version.ps1 -CheckOnly` | 通过：`1.6.3` 与唯一版本源一致。 |
| 静态站完整性校验脚本 | 通过：22 页 HTML、22 条 Sitemap URL、全部 JSON-LD、内部链接与静态资源 0 错误，无残留 `npp-` 旧发布链接。 |
| 全仓 Markdown 链接与锚点校验脚本 | 通过：27 份 `.md`、364 处相对链接/锚点、32 处 HTML 媒体引用 0 断链、0 失效锚点。 |
| Headless Chrome CDP 渲染与交互回归 | 通过：1440px 桌面（EN/ZH、深/浅色）与 390px 移动端（EN/ZH）均 0 横向溢出、0 控制台错误、0 网络请求失败；实测 NPP 舞台切换、5 GB 竞赛回放（`16.97 s` / `~226.22 s` / `DONE · 13.3× faster`）、MCP 选项卡、主题切换及 README 深浅色模拟渲染均通过视觉核验。 |

待验证项：推送后核对 GitHub Pages 工作流自动部署线上站点效果；如希望仓库 Social Preview 同步为新版无版本号卡片，需在 GitHub 仓库网页 `Settings → General → Social preview` 手动重新上传 `docs/images/social-preview.png`。
