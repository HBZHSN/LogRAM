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
- 待完成项：GitHub 官方 API 不支持直接上传自定义 Social Preview，需在仓库网页 `Settings → General → Social preview` 手动上传 `docs/images/social-preview.png`。
