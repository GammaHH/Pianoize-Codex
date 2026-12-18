# Phase 3 結案核對

2026-12-18 · **CLOSED（PASS）**。初次核對為 BLOCKED（只查既有證據）；同日 15:06 重跑 Viewer 補足程序證據後解除，見文末〈Viewer 重跑〉。以下初次核對內容原樣保留。文件更新前唯一工作樹為 D:/Pianoize-Codex，分支 codex/native-integration，工作樹乾淨，HEAD 為 c54a0d4ac095ab15ee0f1d40f9d1ed67139b027e。兩批 Python 的 HEAD.txt 和 GIT_STATUS.txt 均相符。

## 原始證據

以下目錄均在 work/。以文件更新前的磁碟內容逐檔重算 input-hashes.csv 所列 SHA256。

| 批次 | 判定 | 核對結果 |
|---|---|---|
| phase3-final-20261217-234307 的 Python | INVALID | python.status 僅 Exit=0，缺 Python 輸出及完成證據。保留原件，排除於通過統計。 |
| phase3-python-final-20261217-234947 | FAILED | uv 執行，Completed=True Exit=1。433 passed、4 skipped、2 deselected、565 errors，100.76 秒。python.out 含 tests/conftest.py:216 PermissionError。140/140 相符。 |
| phase3-python-final-20261217-235950 | PASS | .venv/Scripts/python.exe -m pytest -rs 指定批次內 pytest-temp。python.out 到 100%，998 passed、4 skipped、2 deselected，49.28 秒。python.err 空，python.status 為 Completed=True Exit=0。140/140 相符。 |
| phase3-final-20261217-234307 的 Viewer | 測試摘要通過，程序佐證待補 | viewer.log 記錄 npm test、node --test，59 tests、59 pass、0 fail、0 cancelled、0 skipped、0 todo，93.8606 ms。viewer.status 僅 Exit=0。 |

Viewer 原始 HEAD 為 5e6517b0a35e6a40574f9b6619113f679b08f0be。working-tree.patch 為空，缺當次 GIT_STATUS.txt。138 筆中 131 筆與目前相符，含全部 29 筆 viewer/。差異為 Skill、README、整合文件、分類 CSV、交接、回歸及 Windows 報告，均符合兩版 Git 差異範圍。兩版 viewer/ 無差異。保留舊版測試結果及來源 SHA。

Node 已產生終局摘要。該批缺 viewer.invocation 及外層程序獨立完成紀錄，無從確認退出碼是否在等待程序結束後取得。依程序 SOP，需找回可對應同批次的啟動、等待完成與取碼紀錄，並核對當次工作樹狀態後再判定。禁止回填推測值。（初次核對時 Phase 4 暫停，現已解除。）

## Duet 處置與保留事項

逐列核對[處置表](PHASE_3_REVIEW_DISPOSITION.md)，18 個不同編號。7 項 RESOLVED 為 C01、C03、C04、W01、W02、A01、A03。4 項 ACCEPTED 為 C02、T01、A02、A04。5 項 DEFERRED 為 C05、W03、W04、T02、T03。OPTIONAL 中 F01 已採納，F02 延期。

唯一 MAJOR P3-C01 的版本揭露已解決。README 與 [整合文件](CODEX_INTEGRATION_IMPLEMENTATION.md) 區分 Desktop 26.1212.4238.0、內附 CLI 0.178.0-alpha.5 和獨立 npm CLI 0.178.0。collaboration 無獨立版本號，公開 API 穩定性仍無保證。

四個跳過案例為 test_render.py:237、test_video.py:917 的 FluidSynth／SoundFont，以及 test_video.py:846、891 的 Node、FFmpeg、ffprobe、Chrome、playwright-core 整合條件。另兩項 deselected 未執行。保留交接及處置表全部限制，包括四項 UNKNOWN、Duet ZIP 同一性、POSIX 證據範圍、自訂代理、完整重啟、原生 EXE、Windows 關閉與回收、非 ASCII 管線及引號、GPU／模型與人工聽審。

## Viewer 重跑（解除阻塞）

證據目錄 work/phase3-viewer-final-20261218-150610/，HEAD c54a0d4ac095ab15ee0f1d40f9d1ed67139b027e，分支 codex/native-integration。歷史 INVALID、FAILED 與 5e6517b 的 Viewer 紀錄均未改動，Python 未重跑（輸入與環境未變）。

| 項目 | 結果 |
|---|---|
| 命令 | cmd.exe /d /s /c ""C:/Program Files/nodejs/npm.cmd" test"，工作目錄 viewer/，Start-Process -Wait -PassThru，stdout／stderr 分檔（viewer.invocation） |
| StartTime／EndTime | 2026-12-18T15:06:11.030+08:00／15:06:11.497+08:00 |
| Completed／Exit | Completed=True，由 HasExited 與 ExitCode 取得，Exit=0 |
| 測試 | node --test：59 tests、59 pass、0 fail、0 cancelled、0 skipped、0 todo，121.07 ms；viewer.err 空 |
| Git status | GIT_STATUS.before.txt 與 after.txt 逐位元相同：M docs/PHASE_3_HANDOFF.md、M docs/REGRESSION_REPORT.md、?? docs/PHASE_3_CLOSURE.md；viewer/ 無差異 |
| SHA256 | input-hashes.csv 29 筆，與 phase3-final-20261217-234307 的 29 筆 viewer/ 逐筆路徑與雜湊全部相符；證據檔自身雜湊在 evidence-hashes.csv |

判定：Viewer PASS，Phase 3 唯一阻塞解除。保留事項（四項 UNKNOWN、Duet ZIP 同一性、POSIX、自訂代理、完整重啟、原生 EXE、Windows 關閉與回收、非 ASCII 管線及引號、GPU／模型與人工聽審、四個 skip 與兩項 deselected）不變，不屬本次驗收範圍。