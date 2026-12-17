# Phase 3 審查處置

2026-12-17。已讀取 D:/data/Downloads/ 的 PHASE_3_INDEPENDENT_REVIEW.md、POSIX_REGRESSION_REPORT.md、UPSTREAM_FIDELITY_MATRIX.md、TEST_INTEGRITY_AUDIT.md、PHASE_4_READINESS.md。審查結論為 CONDITIONAL PASS，唯一 MAJOR 條件為 P3-C01，其餘 MINOR／OPTIONAL 不阻擋本輪修復結案。研究建議不視為新增實作授權。

## 快照與證據來源

本輪起始 codex/native-integration、HEAD 5e6517b0a35e6a40574f9b6619113f679b08f0be，工作樹乾淨，該提交含 24 檔變更。Duet 審查的 ZIP 是上游 38d73c18b856c9a030140fe6e37a84cae580ddd4 加 9 個追蹤修改、15 個新增檔的工作樹，並非另一個遠端分支 HEAD。與本輪起始提交的檔案集合、上游基底及所述修補內容相符。五份報告沒有 ZIP 的逐檔雜湊，原始 ZIP／evidence 目錄未隨本次文件提供，故逐位元組一致性 UNVERIFIED，不宣稱取得了審查 commit SHA。起始 5e6517b 的全部成果保留。

後續差異只有本輪 README、Codex Skill、整合／Windows／回歸文件、分類表、handoff、處置紀錄與新增靜態測試。沒有覆蓋其他寫入者的變更。下表 Evidence 的 I 指獨立審查、T 指測試完整性報告、P 指 POSIX 報告、F 指忠實度矩陣。

## 全部 Findings

| Finding | Disposition | Evidence | Rationale |
|---|---|---|---|
| P3-C01 MAJOR | RESOLVED | README、CODEX_INTEGRATION_IMPLEMENTATION；原始 CODEX_RUNTIME_CAPABILITY_PROBE 與 ENVIRONMENT_INVENTORY | 記載 Desktop 26.1212.4238.0、內附 CLI 0.178.0-alpha.5，以及獨立 npm CLI 0.178.0。內部 collaboration 介面無獨立版本，不將 CLI 版本當 API 版本。四類證據標籤分列，明示審查時官方未記載精確工具名、沒有穩定公開 API 保證 |
| P3-C02 MINOR | ACCEPTED | I §3、F generic fallback；整合文件 | 保留上游允許的通用代理讀 canonical 角色文件。具名角色仍 BLOCKED，指令限制不是沙箱。本輪不擴張架構或改信任／全域權限 |
| P3-C03 MINOR | RESOLVED | 原五份 Skill description、Codex 路由契約、test_routing_contract | 明確的人聲雙手可彈／Full 分別路由 transcription playable／full，原 Skills 未改 |
| P3-C04 MINOR | RESOLVED | tests/test_codex_adapter.py、針對性 43 passed 日誌 | 10 個新靜態案例驗路由、有效 canonical 引用、中文含空格根定位、main-session 5／6 步、人工核准與 fail-closed；另驗 33 個原 Skill 測試，無 LLM/runtime 呼叫 |
| P3-C05 MINOR | DEFERRED | I §3、本機合成驗證 | 檔案替換代理已驗，完整 Session Restart 仍 UNVERIFIED，未將兩者等同 |
| P3-W01 MINOR | RESOLVED | Windows 報告審查補註、P 的 POSIX 分支分析 | 刻意保留 _run 全平台 PYTHONIOENCODING=utf-8，並揭露跨平台行為變更；_call 編碼變更限 Windows |
| P3-W02 MINOR | RESOLVED | README、Windows 報告 | 明示 Windows 建議命令採 PowerShell，引號不保證適用 cmd.exe |
| P3-W03 MINOR | DEFERRED | I §1，INFERRED | CTRL_CLOSE_EVENT／SIGBREAK 和真實程序樹清理尚未實測，保留限制，不改中斷架構 |
| P3-W04 MINOR | DEFERRED | I §1，INFERRED | CLI 管線非 ASCII 仍待 code page／真實工具驗收。PYTHONUTF8 建議僅列日後程序設定，不改全域 |
| P3-T01 MINOR | ACCEPTED | T §1 | Popen fixture 在限定範圍啟動 Python 腳本，不認證真 EXE；真工具煙霧測試延期 |
| P3-T02 MINOR | DEFERRED | T §1，Windows returncode 1 限制 | 接受此斷言鑑別力不足的發現，後續需驗 worker 不可能自然結束或更強退出證據。本輪不改既有測試語義 |
| P3-T03 MINOR | DEFERRED | T §1，PowerShell 與 shlex.quote 差異 | 含單引號完整影片測試仍有限制，文件保留，未用普通路徑通過推定所有引號通過 |
| P3-A01 MINOR | RESOLVED | T §2 的六個案例與 Linux SIGHUP 模擬；CSV | 六列重新分類，總計 64 可由 SIGHUP 重現。Linux 模擬與 Windows traceback 分列，可能另有 Windows 原因 |
| P3-A02 MINOR | ACCEPTED | T §2 列出的四個 setup 案例；CSV | 保持 UNKNOWN，最小二分未執行，共用 fixture 不構成根因證明 |
| P3-A03 MINOR | RESOLVED | T §2 四列多重修正；CSV Fix／Evidence | 每列加入 Fix，四個指定案例記多重修正，_quote_path 關聯保留 INFERRED |
| P3-A04 MINOR | ACCEPTED | T §2；本機歷史日志與 REGRESSION_REPORT | 不補造歷史雜湊。Duet 只收到 62.40 秒 log；本機另有 102.39 秒與 Viewer 原始日誌。歷史認證不延伸至本輪變更 |
| P3-F01 OPTIONAL | OPTIONAL，已採納 | F；README | 明確說明 fork 不沿用自動提交／推送規則 |
| P3-F02 OPTIONAL | OPTIONAL，延期 | F；CLAUDE.md | 發布前決定版本策略，本輪未發布，不改鎖檔或版本 |

## 分類與獨立 POSIX 證據

CSV 共 97 列，64 Product compatibility defect、29 Test-platform assumption、4 UNKNOWN，新增 Fix 與 Evidence。原始分類數字在前輪報告內保留作歷史，本節為最新處置。

Duet 在 Linux 6.18、Python 3.12.3、uv 0.11.32、Node 22.23.5 上的舊快照結果為 Python 987 passed／5 skipped／2 deselected、Viewer 59/59；上游刪除 SIGHUP 模擬為 64 failed，修補快照在同樣模擬下 987 passed。這些是外部獨立 RUNTIME VERIFIED 紀錄，未在本機重跑，也不認證本輪修改。舊 Windows 為 988／4／2，差一例為大小寫檔案系統測試。

## 本輪驗證與停止點

針對性命令為 .venv/Scripts/python.exe -m pytest tests/test_codex_adapter.py tests/test_skills.py -o addopts= -q，43 passed，1.06 秒，exit 0。記錄在 work/review-closure-20261217-224801/，stdout／stderr／invocation／status 分開保存。CSV 靜態檢查為 97 列、64／29／4，四列多原因已對照審查。git diff --check 通過。

本輪完整 Python／Viewer 回歸 NOT RUN，由使用者手動執行 REGRESSION_REPORT.md 的完整 PowerShell 腳本。歷史回歸不視為本輪新版本驗收。尚未 Commit、Push、Merge 或發布。停止於 Phase 3 審查修復節點；Phase 4 的模型、GPU、DLL 與真實音訊建議僅保留為提案，不執行。