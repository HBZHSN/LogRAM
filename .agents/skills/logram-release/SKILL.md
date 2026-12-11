---
name: logram-release
description: LogRAM 完整发布流程——升版、构建验证、本地安装更新、GitHub Release（主程序与 Notepad++ 插件同一 Release 发布）、README/Scoop/WinGet/官网下载指针更新。只要用户提到“发布新版本”“更新版本”“发版”“提交推送并发布”“更新 GitHub Release”“更新 NPP 插件”“更新本地 MCP/CLI/桌面程序版本”“官网下载更新”等任一环节（哪怕只说其中一项），都应使用本技能完成全套流程；不要只做被点名的那一步而漏掉其余环节。
compatibility: Windows + PowerShell、.NET SDK、CMake/MinGW 或 VS2022、gh CLI（已登录且有 repo/workflow 权限）、ripgrep（仅基线构建时可选）。
---

# LogRAM 发布流程

按顺序执行以下步骤，每一步失败先停下修复并验证，不要跳步。所有数字结论以实际命令输出为准；不要编造已完成的环节。

## 0. 盘点（只读）

1. 读 `AGENTS.md` 的“版本维护”一节（版本号唯一来源是根目录 `Directory.Build.props` 的 `<Version>`）。
2. `git status --short` + `git diff`：看清工作区已有改动，区分“本次任务的改动”和“用户在途改动”。在途改动先看懂内容再决定归入哪一批提交，绝不覆盖、绝不混入无关文件；测试日志（通常在仓库外）不得加入 git，任何统计 JSON 里不得写入本机绝对路径或日志文件名，只写体积/行数描述。
3. 确认 `gh auth status` 已登录；看最近正式版：`gh release list -L 5`（主程序与插件自 1.6.3 起合并为一个 Release）。
4. 确认目标版本号：若 `Directory.Build.props` 已被手工改到新版本，先跑 `scripts\bump-version.ps1 -CheckOnly` 校验一致（它同时核对 MCP `server.json`）；没有预改时用升版脚本改版（见第 1 步），不要散改多处。

## 1. 升版

- 默认只递增 Patch：`.\scripts\bump-version.ps1`；次版本：`-Minor`；指定版本：`-Version x.y.z`。
- 已手工改版时不要再跑会递增的命令，只跑 `-CheckOnly`。
- 升版只应改动 `Directory.Build.props` 与 `LogRAM-mcp/.mcp/server.json`（构建时其余版本号全部派生：程序集、SSH Python 工作进程脚本模板、NPP `Version.rc`）。

## 2. 本机发布即验证（先于提交推送）

运行个人脚本（已 gitignore，仅本机有效）：

```powershell
.\scripts\update-local.ps1 -SkipVersionUpdate
```

它会构建解决方案、发布 CLI/MCP（各自 win-x64 profile）和桌面 GUI 单文件、备份旧安装并替换到：`C:\Program Files\LogRAM\LogRAM.exe`、`%USERPROFILE%\.local\bin\LogRAM-cli.exe`、`C:\Program Files\LogRAM\LogRAM-cli.exe`、`%LOCALAPPDATA%\Programs\LogRAM\LogRAM-mcp.exe`，随后从安装路径自检（CLI `--ssh-self-test`、MCP `--self-test` 与 stdio `initialize` 版本核对+`tools/list`、GUI `--ssh-self-test` 与 `--ssh-ui-self-test`）。全部通过才继续；记录脚本输出的版本与备份文件名。

## 3. 分批提交并推送

按变更内容依次提交，不要一条大提交、不要用 `git add .`：

1. 功能/文档批次（如 `docs(benchmarks): ...`、`feat(...): ...`），逐个点名文件；
2. `docs/TASKS.md` 任务记录批次；
3. 升版批次：`chore(release): bump version to x.y.z`（只含 props 与 server.json）；
4. 零散 chore（如 `.gitignore`）单批。

确认 `git status` 后 `git push origin master`。提交后工作区应只剩用户在途改动（逐一向用户说明）。

## 4. 构建 Release 资产（暂存到 `artifacts/release-<版本>/`，该目录被 gitignore）

主程序 4 个 exe：

- `LogRAM-cli.exe` / `LogRAM-mcp.exe`：直接用第 2 步 profile 发布产物（`LogRAM-cli\bin\Release\net8.0\win-x64\publish\`、`LogRAM-mcp\bin\Release\net8.0\win-x64\publish\`）拷入暂存目录。
- GUI 自包含 `LogRAM-win-x64.exe`：`dotnet publish LogRAM\LogRAM.csproj -c Release -p:PublishProfile=win-x64`（profile 自带 `WrapAsSingleExe` 目标，用 `LogRAM\LogRAM.ico` 调 `scripts\wrap-single-exe.ps1`）。注意图标必须是 `.ico` 不是 PNG；脚本会删除 payload 文件，禁止把已安装路径的 exe 当作 payload 传入。
- GUI 框架依赖 `LogRAM-win-x64-fd.exe`：`dotnet publish LogRAM\LogRAM.csproj -c Release -p:PublishProfile=win-x64-fd` 后把 `publish-fd\LogRAM.exe` 改名为 `LogRAM-win-x64-fd.exe`。不要手工加 `EnableCompressionInSingleFile`（fd 模式会报 NETSDK1176）。fd 自 1.6.3 起约 14 MB（Core 内嵌两个 Linux SSH 工作进程，见 `IncludeSshWorkerPayloads`），不要为了体积关掉嵌入；所有“< 2 MB”说法都要同步更新。
- 逐个核对每个 exe 的 `FileVersion` 以目标版本开头，并对两个 GUI 资产运行 `--ssh-self-test`（`Start-Process -Wait` 看退出码）。

NPP 插件（与主程序同一个 Release，不再单独建 `npp-<版本>` Release）：

```powershell
.\scripts\build-npp.ps1
.\scripts\build-npp.ps1 -Architecture x86
```

产物在 `LogRAM.Npp\bin\package-<arch>\LogRAM.Npp-<版本>-<arch>.zip` 与 `<...>-plugin-admin.zip`（脚本内含路由测试与查看器自检）。x86 若报 CMake 缓存源路径不匹配（仓库换过盘符），删除 `%LOCALAPPDATA%\LogRAM\build\npp-x86-msvc` 后重跑。

最后对全部 8 个资产算 SHA-256（`Get-FileHash`，另存小写无空格形式），并记录每个文件的字节数，后面指针更新与 Release 核对都用这份清单。

## 5. 更新版本指针（构建之后、建 Release 之前或之后均可，但必须在官网部署前完成并推送）

用脚本化替换并逐项断言命中次数，改完 grep 复查；历史记录中的旧版本号（如复验记录、已合并的插件列表 PR 说明）不要回改。

- `README.md` / `README.zh-CN.md` 下载区：徽章版本、最新发布行、两个下载小节标题、NPP 手动包文件名与 `download/npp-<版本>/` 链接（合并发布后改走主 tag：`download/<版本>/`，Release 页链接同理）、独立版下载链接（`download/<版本>/` 共 6 处）、fd 的体积说明（按实际约数写）、MCP 章节与 FAQ 中的下载链接。NuGet dnx 示例版本只在确实推送了 NuGet 新版时才改。
- `packaging/scoop/logram.json`：`version`、3 条 URL、3 个完整哈希（GUI/CLI/MCP）。
- WinGet：复制上一版本目录到 `packaging/winget/manifests/h/HBZHSN/LogRAM/<版本>/`，更新 4 个 yaml 的 `PackageVersion`、installer 的 `ReleaseDate`（发布当天）、`InstallerUrl`、`InstallerSha256`（大写）、en-US 的 ReleaseNotes 与 `ReleaseNotesUrl`、zh-CN 的 `ReleaseNotesUrl`。跑 `winget validate --manifest packaging\winget\manifests\h\HBZHSN\LogRAM\<版本>` 必须成功。
- `packaging/README.md`：文中版本号、清单目录路径、validate 示例路径、PR 标题示例、NuGet 推送示例文件名同步（示例路径有反斜杠写法，grep 时注意）。
- `site/pages_zh.py` / `site/pages_en.py`：下载页 4 个资产的截断哈希（前 8 位 + `…` + 后 6 位，自己计算不要照抄旧截断——旧表可能差一位）、fd 体积措辞、NPP 下载路径改为 `download/{v}/`、Release 页链接改为 `tag/{v}`。注意英文页 SEO 描述长度上限 155 字符（构建会断言，超限就缩短描述）。
- 提交这批指针（信息如 `chore(release): point downloads to <版本>`）并推送；推送会触发 Pages 工作流（master 已被环境允许部署）。

## 6. 创建 GitHub Release（主程序 + NPP 同一个）

```powershell
gh release create <版本> --title "LogRAM <版本>" --notes-file <说明文件> `
  artifacts\release-<版本>\LogRAM-win-x64.exe artifacts\release-<版本>\LogRAM-win-x64-fd.exe `
  artifacts\release-<版本>\LogRAM-cli.exe artifacts\release-<版本>\LogRAM-mcp.exe `
  LogRAM.Npp\bin\package-x64\LogRAM.Npp-<版本>-x64.zip LogRAM.Npp\bin\package-x64\LogRAM.Npp-<版本>-x64-plugin-admin.zip `
  LogRAM.Npp\bin\package-x86\LogRAM.Npp-<版本>-x86.zip LogRAM.Npp\bin\package-x86\LogRAM.Npp-<版本>-x86-plugin-admin.zip
```

- Release 说明（中文为主）：主要更新（自上个正式版以来的用户可见变化，按主题分条）、下载资产表、自包含/框架依赖说明、fd 体积变化原因（若有）。写完用 `gh release view <版本> --json body` 回读核对。
- 上传约数百 MB 资产可能需要数分钟到十余分钟（走本机代理时更慢），`gh` 是单文件顺序上传且后台无进度条；不要反复轮询输出文件，看进程连接（是否连到本地代理端口）判断在传即可。
- 建完后 `gh release view <版本> --json assets` 核对每个资产大小与 digest 与本地 SHA-256 完全一致。
- 官网部署：Release 发布事件会触发 Pages 工作流；若 deploy 阶段报环境保护规则拒绝（tag 不被允许），查 `gh api repos/<owner>/<repo>/environments/github-pages/deployment-branch-policies`，应同时允许 `master` 分支与 `*` tag（缺 tag 策略时用 API 补上）。注意不要在 master 已前进时重跑旧 tag 的失败运行（会把旧页面重新部署覆盖新站点）；以 master 推送触发的成功运行为准即可。

## 7. NPP 官方插件列表（外部 PR，能做则做，不能做要明确报为待办）

目标仓库 `notepad-plus-plus/nppPluginList` 的 `plugins.xml` 中 LogRAM 条目：版本号、x64/x86 的 `*-plugin-admin.zip` 下载地址（合并发布后在主 Release 路径下）、对应哈希（按条目现有格式计算，先读旧条目确认是 SHA-256 全长还是截断）。用 fork + 分支 + PR 流程提交，标题沿用既有格式。无法完成时在任务记录与汇报中明确写“待办：插件列表 PR 未提交”，不要假称已更新。

## 8. 任务记录与收尾验证

1. 在 `docs/TASKS.md` 末尾新增下一个 T 编号条目：日期、做了什么、验证环境、命令与结果表（升版校验、构建/发布自检、NPP 构建、winget validate、site build、Release 资产与哈希、官网运行状态）、待验证项（如插件列表 PR、WinGet 提交、NuGet 推送、冷缓存未测等未完成项照实写）。
2. 提交并推送任务记录（单独一批）。
3. 最终核对并向用户汇报：版本号、Release URL 与 8 个资产清单、本机安装版本（三个安装路径的 FileVersion）、官网工作流最近运行结论、未完成的外部事项清单、工作区剩余未提交文件（应只剩用户在途改动）。

## 明确不要做的事

- 不要手工散改版本号（必须走升版脚本或唯一版本源，改完跑 `-CheckOnly`）。
- 不要把测试日志、含本机路径/文件名的统计文件提交进仓库（入仓 JSON 先脱敏路径字段）。
- 不要用 `git add .` 兜底提交；不要把 `bin/`、`artifacts/`、`site/_site/` 加入版本库。
- 不要在建 Release 前把 README/官网的下载链接改成不存在的地址后长时间滞留——指针提交、推送、建 Release 尽量连续完成。
- 不要把旧的 `npp-<版本>` 独立 Release 模式带回新版本（1.6.3 起合并发布）；历史 `npp-1.x` Release 保持不动。
