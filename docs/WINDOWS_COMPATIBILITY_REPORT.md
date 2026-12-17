# Windows 相容性報告

2026-12-17，基底 38d73c18b856c9a030140fe6e37a84cae580ddd4，分支 codex/native-integration。實作尚未提交。原始 97 項失敗的逐項分類見 [CSV](PHASE_3_FAILURE_CLASSIFICATION.csv)。分類根據 traceback 的直接症狀，58 項產品相容缺陷、29 項測試平台假設、10 項 Unresolved。後者雖在修後全套通過，仍未完成各自獨立根因證明，不標成已確認缺陷。

| 檔案 | 已實作的最小變更 |
|---|---|
| src/pianoize/cli.py | 僅在平台提供 SIGHUP 時註冊，保留 SIGTERM 行為 |
| src/pianoize/tsumugi.py | Windows 選 Scripts/python.exe，POSIX 保留 bin/python。Python worker 輸出 UTF-8，Windows _call 解碼 UTF-8。Windows 工具錯誤訊息使用 stem 顯示 |
| src/pianoize/video_cli.py | 提示中的 Windows 路徑採 PowerShell 單引號及內含單引號逸出，POSIX 保留 shlex.quote |
| tests/conftest.py | 限四個子程序測試模組、tmp_path 下帶 shebang 的測試替身，由真 Python 子程序執行。真實 pipe、等待、退出碼與中斷繼續驗證。假 git/uv 使用可探索的 .exe 名稱，安裝替身匹配平台路徑 |
| tests/test_tsumugi.py | HOME 案例同設 USERPROFILE，兩個 shell 替身改 Python，取消回傳碼依 Windows/POSIX 驗證 |
| tests/test_prepare.py | 取消回傳碼依 Windows/POSIX 驗證 |
| tests/test_video.py | Windows watchdog 用 daemon timer，POSIX alarm 保留。錯誤提示斷言保留引號 |
| tests/test_portable_midi.py | 可選訊號、平台直譯器、UTF-8 中文、引號與 MIDI 確定性回歸 |

沒有擴大終止範圍。既有 subprocess handle 的 terminate/wait 與影片管線清理照舊。測試通過只涵蓋替身及實際 CLI 內邏輯，尚未驗 Chrome、真實音源、FFmpeg DLL 或轉錄模型的完整取消。Linux/macOS 保留分支經靜態核對，POSIX 執行驗收 NOT RUN。已安裝 Ubuntu-24.04 的 Python 缺 pytest，未安裝另一套環境。

原始 Full/Playable、旋律和和聲檢查未改動，模型、CLI 介面及五份上游 Skill 保留。沒有 skip/xfail 新增或依賴鎖檔變更。測試替身的副檔名探索不能作為真實 Windows exe 啟動成功的證據。

完整測試證據、略過原因與重現命令見 [REGRESSION_REPORT](REGRESSION_REPORT.md)。真實 CUDA 與 DLL 仍待 Phase 4 授權，配置建議見 [交接](PHASE_3_HANDOFF.md)。

## 審查補註

P3-W01 的 PYTHONIOENCODING=utf-8 是刻意的跨平台 worker 行為變更。_run 在 Windows 與 POSIX 都強制 Python 子程序輸出 UTF-8，以符合既有 UTF-8 讀取與日誌。_call 的編碼分支則只在 Windows 改為 UTF-8；POSIX _call 保留原行為。不能將整項變更描述為僅影響 Windows。

P3-W02 的 Windows 建議命令以 PowerShell 為準。單引號與內含單引號加倍是 PowerShell 規則，不保證適用 cmd.exe。真實 EXE、模型 worker、FFmpeg／Chrome 與完整取消仍有未驗限制。

最新失敗分類經 Duet 審查更新為 64／29／4，取代本文件開頭的歷史 58／29／10 分組，詳見 PHASE_3_REVIEW_DISPOSITION.md 和 CSV。Duet 已完成舊快照 Linux 回歸；本機 POSIX 執行仍 NOT RUN，本輪新修改亦尚未完整回歸。
