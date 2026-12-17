# 合成 MIDI 驗證

基底 38d73c18b856c9a030140fe6e37a84cae580ddd4，本次未提交工作樹。原創兩小節 C/F，480 TPB、120 BPM、4/4。沒有下載模型或使用真實歌曲。所有可追蹤測試素材由程式生成；產物保留在忽略的 work/第三階段 MIDI/。

## 已觀察結果

| 驗證 | 狀態與界線 |
|---|---|
| 原生初始委派 | PASS。arranger3 讀原始角色與 workflow，輸出 format 1、M/L 聲部、Dispatch |
| 原代理續派 | PASS。followup_task 要求只改第二小節左手，回傳 F3:8 8:C4:8，第一小節 C3:16 保留 |
| 實際 MIDI | PASS。tests/test_portable_midi.py 以代理輸出的原譜及修訂譜建置 |
| Cover 與轉錄網格 | PASS。合成 cover 含旋律與低音。轉錄使用 test_grid.source_midi，具指揮、拍號、和弦與樂器 metadata，build-grid 成功 |
| Full/Playable | PASS。同一簡單譜以預設與 --full 均 clean；未增加任何限制。已有上游回歸仍驗兩者差異 |
| 左右手 | PASS。Right Hand/Left Hand 名稱與 channel 0/1，左手修訂後音符 48、53、60 |
| 確定性 | PASS。相同輸入各建置兩次，檔案 bytes 完全相同 |
| 替換代理 | PASS。replace3 不繼承原對話，讀 notes.md/score.txt 回復 cover、兩個 hand 文件與修訂後兩小節低音 |
| 人工核准 | 保留流程，尚未收到核准。notes.md 明示 Awaiting human listening. No approval |
| 主會話重啟 | NOT RUN，未中斷使用者會話 |
| 完整人聲編曲 | NOT RUN。本次沒提供有效 vocal melody/stems 給完整 arrange-vocal 工作流 |
| 真實音樂品質與聽審 | NOT RUN。未輸出或聽審音訊，未以本測試宣稱可演奏品質 |

合成實驗由主會話將代理回傳原譜寫入測試，再由 CLI 建置。代理沒有獨立完成整輪寫檔、聽審、渲染，因此這是部分整合驗證。派工中 Out、Cover 先用固定合成 dump 描述，生成實際檔後才由替換代理驗證恢復。未模擬人類批准。

永久回歸在 tests/test_portable_midi.py，三項測試均包含於 988 passed 的完整日誌。原代理輸出的完整格式及修訂內容可由該測試重現。根目錄與中文路徑測試涵蓋文字、網格及 MIDI，未涵蓋 FFmpeg 音訊。

所有 musical checker 沿用上游。沒有 G1–G7、強制旋律覆蓋率或額外和聲條件。
