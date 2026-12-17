# P2A｜新機盤點

2026-12-16 台北，D:\Pianoize-Codex。盤點先於回歸環境建立。只報可觀察範圍，找不到指令不代表整台電腦沒有檔案。

| 項目 | 本機觀察 | 判定 |
|---|---|---|
| 系統與 CPU | Windows 11 家用版 10.0.26300，Intel Core i7-14700 | 已安裝 |
| RAM | 實體 34,359,738,368 bytes（32 GiB），OS 可見 33,242,036 KiB，當時可用 6,782,764 KiB（6.47 GiB） | 快照，執行模型前重查 |
| NVIDIA | GeForce RTX 5060 Ti，dxdiag 專用 16,050 MB、共用 16,231 MB。nvidia-smi 當時 2466 / 16311 MiB | 不同工具分別列示，共用額度不能再加到 VRAM |
| Intel | UHD Graphics 770，專用 128 MB、共用 16,231 MB | 非 CUDA 裝置 |
| 驅動 | NVIDIA 621.24，WMI 32.0.16.2124，CUDA UMD Version 13.5 | 驅動回報，Toolkit、PyTorch 與推論未驗 |
| 磁碟 | C 可用 58,562,281,472 bytes，D 可用 271,052,185,600 bytes | 盤點時快照 |
| Python | 明確執行 3.12.10，另有 Python311 和 WindowsApps 別名 | 3.12 符合專案 |
| Git / Node | 系統 git.exe 2.56.1.1、node.exe 26.14.0.0，另有應用程式內附版本 | 檔案版本，npm.cmd 可用 |
| Chrome | Google Chrome 158.0.8127.108 | 已安裝，未驗擷取。獨立 Chromium 未確認 |
| Codex | npm 版實體執行檔 0.178.0，Desktop 26.1212.4238.0 內附 CLI 0.178.0-alpha.5 | 分別驗版本，勿混用工具能力 |
| uv / Python 環境 | PATH 無 uv，無 .venv。盤點後僅於 work/ 取用 uv 0.13.16 | 詳見[基線](BASELINE_VALIDATION.md) |
| FFmpeg / FluidSynth | PATH 均未找到，未確認共享 DLL、SoundFont | 預設呼叫受阻 |
| Viewer | 初始無 node_modules，鎖定 playwright-core 1.64.0 | 影片未驗 |

## Windows 獨立軌道

依 [Phase 0 快照與固定來源](CODEX_COMPATIBILITY_AUDIT.md) 及外部 WINDOWS_CUDA_FEASIBILITY.md §3，保留 tsumugi CUDA → MPS → CPU 的預設。這台機器的專用顯存高於上游建議 12 GB，暫無低顯存調整依據。可用系統 RAM 仍可能限制同時載入。Windows cu130 wheel 與目前驅動值得先驗，未驗 DLL、實際 kernel 或吞吐量。

- 已知不相容點為 src/pianoize/tsumugi.py 的 tsumugi_python 和 cover_python 固定 bin/python。另驗 Scripts/python.exe、torchcodec 0.16 與 FFmpeg 共享函式庫載入。只有 ffmpeg.exe 仍不足以證明解碼。
- prepare-song 的 command -v、mkdir -p、brew 提示與下載範例須分平台。使用參數陣列、絕對路徑及 PowerShell 原生命令。中文空格探測只涵蓋文字與 Skill，音訊、MIDI、FluidSynth、Chrome、Playwright、FFmpeg 管線及取消均 NOT RUN。
- 未下載模型、未壓測、未改 PATH。dxdiag 原始檔含機器識別資訊，僅留在忽略追蹤的本地證據目錄。

## 盤點命令

以下為本輪執行紀錄，非自動重跑腳本。dxdiag 與精確版本命令在[基線](BASELINE_VALIDATION.md)。

```powershell
Get-CimInstance Win32_OperatingSystem|Select-Object Caption,Version,BuildNumber,TotalVisibleMemorySize,FreePhysicalMemory|Format-List
(Get-CimInstance Win32_Processor).Name
(Get-CimInstance Win32_PhysicalMemory|Measure-Object Capacity -Sum).Sum
Get-CimInstance Win32_VideoController|Select-Object Name,DriverVersion
Get-PSDrive -PSProvider FileSystem|Select-Object Name,Free
foreach($n in 'python','uv','git','node','npm.cmd','ffmpeg','fluidsynth','chrome','chromium','codex','nvidia-smi','claude'){ $n;Get-Command $n -All -ErrorAction SilentlyContinue|ForEach-Object {"$($_.Source) $($_.Version)"} }
Get-Item 'C:/Program Files*/Google/Chrome/Application/chrome.exe',"$env:LOCALAPPDATA/Google/Chrome/Application/chrome.exe","$env:LOCALAPPDATA/Packages/OpenAI.Codex*/LocalCache/Local/OpenAI/Codex/bin/codex.exe" -ErrorAction SilentlyContinue|ForEach-Object {"$($_.FullName) $($_.VersionInfo.ProductVersion)"}
Get-AppxPackage *Codex*|Select-Object Version,InstallLocation|Format-List
Test-Path viewer/node_modules;Test-Path .venv;Test-Path Env:CLAUDE_PLUGIN_ROOT
function Invoke-VerifiedTool($exe,[string[]]$argv){$file=(Get-Item -LiteralPath $exe -ErrorAction Stop).FullName;$e=$null;$done=$false;$global:LASTEXITCODE=$null; & $file @argv; $done=$true;if($done){$e=$LASTEXITCODE};"done=$done exit=$e" }
Get-PSDrive C,D|ForEach-Object {"$($_.Name) $($_.Free)"}
Invoke-VerifiedTool "$env:WINDIR/System32/nvidia-smi.exe" @()|Select-String 'CUDA|MiB|exit'
Invoke-VerifiedTool (Get-Command codex.exe).Source @('--version')
(Get-Content "$env:APPDATA/npm/node_modules/@openai/codex/package.json" -Raw|ConvertFrom-Json).version
Get-ChildItem "$env:LOCALAPPDATA/Programs/Python/*/Scripts/uv.exe","$HOME/.local/bin/uv.exe","$HOME/.cargo/bin/uv.exe","$env:LOCALAPPDATA/Microsoft/WinGet/Packages/*/*/bin/ffmpeg.exe","$env:APPDATA/npm/node_modules/@openai/codex/node_modules/@openai/*/vendor/*/codex/codex.exe" -ErrorAction SilentlyContinue|ForEach-Object FullName
Get-Content "$HOME/.codex/config.toml"|Select-String '^\[.*memor|^memories|^generate_memories|^use_memories'
Get-Content pyproject.toml|Select-String '==|pytest|dev'
Get-ChildItem viewer -Name;Get-ChildItem D:/ -Name|Select-Object -First 25
if(Test-Path Env:CLAUDE_PLUGIN_ROOT){throw 'unexpected variable'}
foreach($f in Get-ChildItem skills/*/SKILL.md){$r=$f.Directory.Parent.Parent;"$($f.Directory.Name) $($r.FullName) $(Test-Path ($r.FullName+'/pyproject.toml')) $(Test-Path ($r.FullName+'/arranging/workflow.md'))"}
Get-Item 'C:/Program Files*/FluidSynth*','C:/ffmpeg*',"$env:LOCALAPPDATA/Microsoft/WinGet/Links/ffmpeg.exe","$env:LOCALAPPDATA/Programs/Python/Python312/Lib/site-packages/torch*","$env:LOCALAPPDATA/ms-playwright/chromium*" -ErrorAction SilentlyContinue|ForEach-Object FullName
```

