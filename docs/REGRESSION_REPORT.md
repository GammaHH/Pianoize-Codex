# Phase 3 回歸報告

下文 NOT RUN 為修訂當時狀態。文件更新前 c54a0d4 的 Python 回歸已通過，998 passed、4 skipped、2 deselected，49.28 秒，Completed=True Exit=0。Viewer 於 5e6517b 留有 59 passed、0 failed、Exit=0，缺獨立程序完成紀錄；已於 2026-12-18 在 c54a0d4 以 npm test（cmd.exe /d /s /c，Start-Process -Wait -PassThru）重跑，見 work/phase3-viewer-final-20261218-150610/：StartTime 15:06:11.030、EndTime 15:06:11.497（+08:00），Completed=True，實際 Exit=0，59 tests、59 pass、0 fail、0 skipped，viewer.err 為空，29/29 SHA256 與舊批次相符，執行前後 Git status 相同（M HANDOFF、M REGRESSION_REPORT、?? PHASE_3_CLOSURE）。Phase 3 結案。三次 Python 紀錄、跨版本雜湊與限制見[結案核對](PHASE_3_CLOSURE.md)。

下文 NOT RUN 為修訂當時狀態。文件更新前 c54a0d4 的 Python 回歸已通過，998 passed、4 skipped、2 deselected，49.28 秒，Completed=True Exit=0。Viewer 在 5e6517b 留有 59 passed、0 failed、Exit=0，缺獨立程序完成紀錄。整體結案暫停。三次 Python 紀錄、跨版本雜湊與限制見[結案核對](PHASE_3_CLOSURE.md)。

2026-12-17 恢復時沿用有效證據。HEAD 38d73c18b856c9a030140fe6e37a84cae580ddd4，codex/native-integration。先前未提交改動均為同一任務所有，未重設。這些測試認證的是未提交工作樹，不是乾淨 HEAD。

| 階段 | Python | Viewer |
|---|---|---|
| Windows 原始基線 | 888 passed、97 failed、4 skipped、2 deselected | 59 passed |
| 針對性原始修補 | signal 測試 1 failed；平台替身修補後 144 passed、3 failed、3 skipped | 沿用 |
| 最後針對性 | 4 passed、128 deselected；新增 portable MIDI 3 passed | 沿用 |
| 原先完整回歸 | 988 passed、4 skipped、2 deselected，102.39 秒，exit 0 | 59 passed、0 failed，exit 0 |
| 使用者指定的補充 Python 日誌 | 988 passed、4 skipped、2 deselected，62.40 秒 | 指定 phase3-viewer.log 不存在，採用上一列原始記錄 |

原始記錄在 work/p2-20261216-232911/。pytest-20261216-233527980.out 是原始失敗，port-20261217-001505578.out 為中間結果，fix-20261217-001659673.out、midi-20261217-001800158.out 為針對性結果。full-20261217-001841576.out 與 p3viewer-20261217-002032485.out 各有 .err、.status、.invocation。指定的 work/phase3-regression.log 是補充證據，無配套 exit-code 檔，故同時保留先前有完成與退出碼的紀錄。

恢復時檢視修改內容、時間、測試數量與原上下文，未見測試輸入自完整回歸後改動。原始記錄沒有當時的檔案雜湊 manifest，不能提供密碼學方式的歷史對應。現在的 work/phase3-evidence-current-inputs.csv 僅保存恢復時的輸入指紋，不能倒推成當時的指紋。這輪只新增文件、README 說明及分類表，未重跑完整測試。

## 跳過與未選取

- test_render.py 一項需要 FluidSynth 與 PIANOIZE_SOUNDFONT。
- test_video.py 兩項需要 node、ffmpeg、ffprobe、Chrome 及 playwright-core。
- test_video.py 一項需要 FluidSynth 與 PIANOIZE_SOUNDFONT。
- 兩項 tsumugi 模型環境測試依上游預設 -m "not tsumugi" 未選取。
- 沒有新增 skip、xfail 或刪除原斷言。

WSL Ubuntu-24.04 探測到 python3，但 import pytest,mido,verovio 因缺 pytest 停止。POSIX 完整回歸 NOT RUN。沒有建立另一套依賴環境。Claude 真實會話、轉錄、影片與人工聽審 NOT RUN。

## 原有命令與環境

Python 前景命令為 work/p2-20261216-232911/tools/bin/uv.exe run --python C:/Users/Owner/AppData/Local/Programs/Python/Python312/python.exe --frozen --extra dev pytest -rs。當時 UV_PROJECT_ENVIRONMENT、UV_CACHE_DIR 指向同一 work/ 下的 venv、cache，UV_PYTHON_DOWNLOADS=never。Viewer 從 viewer/ 以 cmd.exe /d /s /c 呼叫系統 npm.cmd test，stdout/stderr 分開保存。

若使用者需要重新認證，下面是完整手動 PowerShell 命令。這輪不需要重跑；若往後程式、測試或依賴有變更再使用。每個程序等待完成才執行下一個，輸出目錄不能重用。

```powershell
Set-Location -LiteralPath D:/Pianoize-Codex
$ErrorActionPreference = 'Stop'
$stamp = Get-Date -Format yyyyMMdd-HHmmss
$evidence = Join-Path (Get-Location) "work/manual-phase3-$stamp"
if (Test-Path -LiteralPath $evidence) { throw 'Evidence path already exists' }
New-Item -ItemType Directory -Path $evidence | Out-Null
$python = (Get-Item -LiteralPath .venv/Scripts/python.exe).FullName
$npm = (Get-Item -LiteralPath 'C:/Program Files/nodejs/npm.cmd').FullName
$commandShell = (Get-Item -LiteralPath $env:ComSpec).FullName
$env:PYTHONUTF8 = '1'
$pythonExit = $null
"Executable=$python Arguments=-m pytest -rs" | Set-Content "$evidence/python.invocation"
$pythonRun = Start-Process -FilePath $python -ArgumentList '-m pytest -rs' -WorkingDirectory (Get-Location).Path -NoNewWindow -Wait -PassThru -RedirectStandardOutput "$evidence/python.out" -RedirectStandardError "$evidence/python.err"
if (-not $pythonRun.HasExited) { throw 'Python not completed' }
$pythonExit = $pythonRun.ExitCode
"Completed=True Exit=$pythonExit" | Set-Content "$evidence/python.status"
$viewerExit = $null
$npmLine = '/d /s /c ""' + $npm + '" test"'
"Executable=$commandShell Arguments=$npmLine" | Set-Content "$evidence/viewer.invocation"
$viewerRun = Start-Process -FilePath $commandShell -ArgumentList $npmLine -WorkingDirectory (Resolve-Path viewer).Path -NoNewWindow -Wait -PassThru -RedirectStandardOutput "$evidence/viewer.out" -RedirectStandardError "$evidence/viewer.err"
if (-not $viewerRun.HasExited) { throw 'Viewer not completed' }
$viewerExit = $viewerRun.ExitCode
"Completed=True Exit=$viewerExit" | Set-Content "$evidence/viewer.status"
Get-Content "$evidence/python.out" -Tail 8
Get-Content "$evidence/viewer.out" -Tail 8
```

97 項初始失敗逐項見 [分類表](PHASE_3_FAILURE_CLASSIFICATION.csv)。10 項保留 Unresolved 的根因，不以全套通過代替獨立歸因。沒有觀察到額外已確認的上游音樂引擎缺陷。

## Duet 審查後更新

五份獨立審查已讀，處置見 PHASE_3_REVIEW_DISPOSITION.md。最新分類為 64 項可由 SIGHUP 缺失重現、29 項平台假設、4 項 UNKNOWN。上文 58／29／10 是原始歷史分類。Linux 模擬可重現不表示 Windows 沒有其他共同原因；CSV 現含 Fix 與 Evidence。

本輪 Adapter 路由與靜態測試已修改，43 個針對性案例通過；完整回歸 NOT RUN。上文的 988／4／2 與 Viewer 59/59 不認證本輪新修改。外部 POSIX 報告對舊審查快照記錄 987／5／2 與 Viewer 59/59，屬 Duet 的獨立執行。

手動完整回歸請使用本文件的 PowerShell 腳本，產生新的時間戳目錄。未取得新完整結果前，不標新工作樹的完整驗收 PASS。
