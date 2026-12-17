# P2A｜Windows 原始回歸基線

2026-12-16，codex/native-integration，38d73c18b856c9a030140fe6e37a84cae580ddd4。Python、Viewer、鎖檔與測試維持上游版本。工作樹另有本地治理及文件。沒有執行音樂端到端驗收。

| 來源 | Python | Viewer |
|---|---|---|
| 外部 WINDOWS_CUDA_FEASIBILITY.md §4，Linux | 984 passed、5 skipped、2 deselected，55.75 秒 | 59/59 |
| 本機 Windows 11，Python 3.12.10，uv 0.13.16 | **FAIL**，97 failed、888 passed、4 skipped、2 deselected，34.44 秒，exit 1 | **PASS**，59 passed、0 failed、0 skipped，exit 0 |

兩組 Python 數量均合計 991。無法從總數配對每個案例。Linux 結果僅供參考。執行前無 uv，盤點後以 pip --target 專案內隔離取用，uv --frozen --extra dev 建置本地專案、安裝 21 個套件，未更動 PATH。外層 PowerShell 正常結束，原生 pytest 程序退出碼仍為 1。Viewer 初始未安裝依賴時 npm test 59/59，之後依 package-lock.json 執行 npm ci，確認 playwright-core 1.64.0 再測 59/59。未用瀏覽器錄影。

## 失敗分類

依 pytest 最終 FAILED 節逐項計數，無重複加總。原始失敗檔在 [pytest stdout](../work/p2-20261216-232911/pytest-20261216-233527980.out)，另留同名 .err、.status、.invocation。僅本機可讀，未追蹤。其餘證據同目錄的 viewer、npmci、lockedviewer、uvtool 前綴。

| 測試檔 | 失敗數 | 觀察與下一步 |
|---|---:|---|
| tests/test_prepare.py | 31 | [cli.py 第 45 行](../src/pianoize/cli.py#L45) 無條件使用 signal.SIGHUP。Windows 實際回報 AttributeError。prepare_cli.py:285 呼叫 |
| tests/test_serve.py | 7 | 預覽入口 video_cli.py:162 也呼叫 _stop_on_signals，先排除入口錯誤再驗服務 |
| tests/test_tsumugi.py | 28 | home、hub cache、setup 及 worker 路徑。日誌含 uv not found on PATH。工具只存在隔離目錄。測試設定 HOME 及使用 #!/bin/sh 假程式，應區分環境、替身和產品問題 |
| tests/test_video.py | 31 | video_cli.py:212 同樣登記訊號。另見 WinError 193。tests/test_video.py:271 用 shebang 產生替身，不能直接視為真實 FFmpeg 故障 |

前述為代表性症狀，未將全部失敗歸為單一原因。預設 pytest 未提供完整 skip 理由，未套用外部機器的略過清單。下一輪先分離 Windows 訊號與測試替身，再驗快取路徑、uv 可見性及 DLL。已確認 _stop_on_signals 呼叫點只在 prepare 與兩個影片入口，MIDI 軌可獨立驗證。未修補或重跑 Python 失敗案例。

## 治理靜態對照

AGENTS.md 與 CLAUDE.md 現在都要求手動 Git。只說測試通過、任務完成或只准推送均不能授權合併。指定 repo、分支、範圍與操作才可在界內執行，仍不得直寫受保護分支。未實際嘗試遠端寫入。git diff --check 通過，範圍為已追蹤變更。

## 實際 PowerShell 命令

以下各次工具呼叫的共用函式列一次。部分命令分開在新 PowerShell 程序執行，環境變數僅限當次。目錄與記錄是本輪專用，請勿覆用原名稱。


```powershell
$g=(Get-Command git.exe|Select-Object -First 1).Source; function Read-RepositoryState { $e=$null;$done=$false;$global:LASTEXITCODE=$null;& $g @args;$done=$true;if($done){$e=$LASTEXITCODE};if($e -ne 0){throw "git error $e"}}; Read-RepositoryState worktree list --porcelain;Read-RepositoryState status -sb;Read-RepositoryState remote -v;Test-Path .git/index.lock
$ErrorActionPreference='Stop'
New-Item -ItemType Directory -Path 'work/p2-20261216-232911'|Out-Null
$base=Join-Path (Get-Location) 'work/p2-20261216-232911'
$py="$env:LOCALAPPDATA/Programs/Python/Python312/python.exe"
$cli=(Get-ChildItem "$env:APPDATA/npm/node_modules/@openai" -Recurse -Filter codex.exe|Select-Object -First 1).FullName
function Invoke-ProbeRun($name,$path,$line,$cwd=(Get-Location).Path){
$path=(Get-Item -LiteralPath $path -ErrorAction Stop).FullName
$log="$base/$name-$(Get-Date -Format yyyyMMdd-HHmmssfff)"
if(Test-Path "$log.*"){throw 'existing'}
$exit=$null;$complete=$false
"$cwd | $path $line" | Set-Content "$log.invocation"
$p=Start-Process -WindowStyle Hidden -Wait -PassThru -FilePath $path -WorkingDirectory $cwd -ArgumentList $line -RedirectStandardOutput "$log.out" -RedirectStandardError "$log.err" -ErrorAction Stop
$complete=$p.HasExited
if($complete){$exit=$p.ExitCode}
"completed=$complete exit=$exit"|Tee-Object "$log.status"
Get-Item "$log.out","$log.err"|ForEach-Object {"$($_.Name) $($_.Length)"}
}
Invoke-ProbeRun cli $cli '--version'
Invoke-ProbeRun python $py '--version'
Invoke-ProbeRun dxdiag "$env:windir/System32/dxdiag.exe" "/whql:off /t $base/dx.txt"
Invoke-ProbeRun viewer $env:ComSpec '/d /s /c ""C:\Program Files\nodejs\npm.cmd" test"' (Resolve-Path viewer).Path
Invoke-ProbeRun uvtool $py "-m pip --isolated --disable-pip-version-check --no-cache-dir install --no-deps --only-binary=:all: --target $base/tools uv"
Get-ChildItem $base/tools -Recurse -Filter uv.exe|ForEach-Object FullName
$env:UV_PROJECT_ENVIRONMENT="$base/venv"
$env:UV_CACHE_DIR="$base/cache"
$env:UV_PYTHON_DOWNLOADS="never"
$env:UV_HTTP_RETRIES="0"
Invoke-ProbeRun pytest "$base/tools/bin/uv.exe" "run --python $py --frozen --extra dev pytest"
if(Test-Path viewer/node_modules){throw 'existing modules'}
Invoke-ProbeRun npmci $env:ComSpec '/d /s /c ""C:\Program Files\nodejs\npm.cmd" ci --ignore-scripts --no-audit --no-fund --fetch-retries=0"' (Resolve-Path viewer).Path
if((Get-Content viewer/node_modules/playwright-core/package.json -Raw|ConvertFrom-Json).version -eq '1.64.0'){
Invoke-ProbeRun lockedviewer $env:ComSpec '/d /s /c ""C:\Program Files\nodejs\npm.cmd" test"' (Resolve-Path viewer).Path
}
Read-RepositoryState status -sb;Read-RepositoryState diff --check
```

