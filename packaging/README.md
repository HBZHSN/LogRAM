# Distribution & Indexing Guide (WinGet, Scoop, NuGet/MCP Registry, Search Engines)

All manifests in this directory are validated locally against the live `1.6.3` GitHub Release assets and SHA256 digests.

## 1. WinGet (`microsoft/winget-pkgs`)

Manifest directory: `packaging/winget/manifests/h/HBZHSN/LogRAM/1.6.3/`

Validate locally on Windows:

```powershell
winget validate --manifest packaging\winget\manifests\h\HBZHSN\LogRAM\1.6.3
```

Submit to the official Windows Package Manager repository:

1. Fork [`microsoft/winget-pkgs`](https://github.com/microsoft/winget-pkgs) (or use `wingetcreate submit`).
2. Copy `packaging/winget/manifests/h/HBZHSN/LogRAM/1.6.3/` to `manifests/h/HBZHSN/LogRAM/1.6.3/` in your fork.
3. Open a pull request titled `New package: HBZHSN.LogRAM version 1.6.3`.

## 2. Scoop (`packaging/scoop/logram.json`)

The manifest installs `LogRAM.exe` (`logram`), `LogRAM-cli.exe` (`logram-cli`), and `LogRAM-mcp.exe` (`logram-mcp`) with Start Menu shortcut and GitHub `autoupdate`.

- **Immediate self-hosted bucket**: Place `logram.json` inside `bucket/logram.json` of a repo such as `HBZHSN/scoop-bucket` so users can immediately run:
  ```powershell
  scoop bucket add hbzhsn https://github.com/HBZHSN/scoop-bucket
  scoop install hbzhsn/logram
  ```
- **Official `ScoopInstaller/Extras`**: Once repository popularity meets Extras inclusion criteria (or via PR review), submit `packaging/scoop/logram.json` to `bucket/logram.json` in [`ScoopInstaller/Extras`](https://github.com/ScoopInstaller/Extras).

## 3. NuGet .NET Tool & Official MCP Registry (`LogRAM.Mcp`)

See [LogRAM-mcp/README.md](../LogRAM-mcp/README.md#publishing-to-nugetorg--official-mcp-registry):

```powershell
dotnet pack LogRAM-mcp/LogRAM-mcp.csproj -c Release -o artifacts/nuget
dotnet nuget push artifacts/nuget/LogRAM.Mcp.1.6.3.nupkg --api-key $env:NUGET_API_KEY --source https://api.nuget.org/v3/index.json

Push-Location LogRAM-mcp/.mcp
mcp-publisher login github
mcp-publisher publish
Pop-Location
```

## 4. Google Search Console & Bing Webmaster Tools (P1-3)

Once the GitHub Pages site (`https://hbzhsn.github.io/LogRAM/`) is live:

1. **Google Search Console** (`https://search.google.com/search-console`):
   - Add URL prefix property `https://hbzhsn.github.io/LogRAM/`.
   - Verify via HTML meta tag (set repo Actions variable `GSC_VERIFICATION` to the token value and re-run the `Deploy GitHub Pages` workflow).
   - Submit sitemap: `https://hbzhsn.github.io/LogRAM/sitemap.xml`.
   - Use **URL Inspection → Request Indexing** for the priority landing pages: `/`, `/large-log-viewer/`, `/notepad-plus-plus/`, `/ssh-log-viewer/`, `/mcp/`, `/benchmarks/`, `/compare/klogg/`, `/compare/logexpert/`, `/download/`, `/zh/`.
2. **Bing Webmaster Tools** (`https://www.bing.com/webmasters`):
   - Import directly from Google Search Console or verify via Actions variable `BING_VERIFICATION`.
   - Submit `https://hbzhsn.github.io/LogRAM/sitemap.xml` (Bing indexing directly feeds ChatGPT Search & Microsoft Copilot discovery).
