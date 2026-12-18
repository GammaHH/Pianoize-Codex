# Phase 4 執行計畫（草案，未啟動）

2026-12-18 · 依 [預評估](PHASE_4_PREFLIGHT_ASSESSMENT.md)。本文是計畫，不是執行紀錄。下列任何步驟在使用者核准前都不執行。原則：非阻塞開發、驗收阻塞；每步有明確通過條件，失敗就保留證據並停止，不倒推或回填。證據沿用 Phase 3 做法：每次執行存入新的 work/phase4-*-時間戳 目錄（HEAD、前後 Git status、StartTime、EndTime、Completed、實際 ExitCode、完整輸出、SHA256），不覆蓋舊目錄。

> 4.0 已於 2026-12-18 完成，結果、VERIFIED／INFERRED／UNKNOWN 矩陣與下一階段授權項目見 [PHASE_4_0_PREFLIGHT_REPORT.md](PHASE_4_0_PREFLIGHT_REPORT.md)。新設備本輪不可達，其欄位仍待核實。

## 使用者須先決定

| # | 決定 | 預設建議 |
|---|---|---|
| D1 | uv 取得方式 | 沿用 work/ 內獨立副本（不改全域） |
| D2 | FluidSynth 取得方式與 SoundFont 下載來源 | 官方 release 壓縮檔解到 work/ 外的使用者工具目錄；Salamander V3（FreePats），並將日期與來源記入 decisions.md |
| D3 | 快取位置 | 新設備導向 D 槽（PIANOIZE_HOME、HF_HOME，僅設定於子行程），現有設備維持預設 |
| D4 | 是否安裝非商用權重（cover、SheetSage） | 先不安裝，先以 MIT 檢查點完成 |
| D5 | 新設備是否為主要執行機 | 是（16 GB） |

## 階段

### 4.0 預檢（唯讀，無安裝、無下載）
通過條件：兩台各有一份唯讀盤點，RAM、磁碟為執行當下數字。
1. 重查可用 RAM 與磁碟、驅動版本、PATH 工具，輸出至新證據目錄。
2. 讀 tsumugi 鎖檔（釘 f97690a）與 torchcodec 0.16 的 FFmpeg 相容表，確定可用的 FFmpeg 主版本與 torch 變體。此步屬文件閱讀，若需要離線取得則先詢問。
3. 確認 FluidSynth 與 SoundFont 的授權記錄項是否齊備。

### 4.1 工具鏈（需 D1、D2）
依序，各自獨立驗收：
1. uv：`uv --version`；不改 PATH，以絕對路徑呼叫。
2. FFmpeg shared：確認 avcodec／avformat／avutil DLL 存在且版本在相容範圍；僅對 tsumugi 子行程的環境變數加入 PATH。
3. FluidSynth＋SoundFont：以 PIANOIZE_SOUNDFONT 指向檔案，跑 test_render.py:237、test_video.py:917（預期由 skip 變 pass）。
4. Viewer：`npm ci --ignore-scripts`，再跑 `npm test` 與 test_video.py:846、891（需 Chrome、node、ffmpeg、ffprobe、playwright-core）。
通過條件：上述四個 skip 變為 pass，總計仍 0 fail，記錄新的 passed／skipped 數。

### 4.2 PyTorch CUDA 驗證（不下載模型，僅載入 torch 與小張量）
在各自的 venv 內，不在核心套件：
- 現有設備（sm_89）與新設備（sm_120）各跑一次：版本、`torch.version.cuda`、`torch.cuda.is_available()`、`get_arch_list()`、1024×1024 matmul。
- 通過條件：新設備 arch list 含 sm_120 並可計算。不通過（R1、R2）時停止，不改上游釘選，回報使用者。
此步會執行極小 GPU 運算，須使用者核准（本輪預評估未執行）。

### 4.3 tsumugi 安裝與合成輸入驗證（需 D3、D4）
1. `pianoize setup`（僅 MIT，約 850 MB）。先看列印的路徑與授權文字。
2. `pianoize prepare` 以**合成音訊**（測試已有合成工具）跑轉錄，記錄耗時與峰值 VRAM、RAM。不使用真實歌曲、不上傳音訊。
3. 通過條件：產出 MIDI 與 JSON 且 check 通過；torchcodec 解碼成功（R3 關閉）。
4. cover 與 SheetSage 只在 D4 選擇安裝後進行，並顯示條款。

### 4.4 Unicode 與路徑壓力（合成資料）
在含中文與空白的暫存目錄跑：音訊解碼、prepare、build、render、video。通過條件：結果與 ASCII 路徑逐位元相同（MIDI），音訊長度與 LUFS 在容差內。失敗就列入已知限制，不修補上游。

### 4.5 完整回歸與結案
`uv run pytest`（含新啟用項）與 viewer 的 `npm test`，各以程序完成證據保存。人工聽審與真實歌曲由使用者進行，Phase 4 不宣稱已通過。

## 設備順序

1. 現有設備：4.0、4.1（已有 FFmpeg）、4.5 的非 GPU 部分。
2. 新設備：4.0、4.1、4.2，通過後再 4.3、4.4。
3. 兩台的 4.2 結果分別記錄，不互相推論。

## 停止條件

R3、R1／R2 任一在預檢中確認不可行；磁碟可用量低於預估所需的 1.5 倍；任何步驟需要改全域環境或下載未經核准的權重；任何失敗輸出缺完成與退出碼證據。

## 不做

不 commit、push、merge、release（AGENTS.md）；不修改 G1–G7、上游音樂邏輯或模型釘選；不讓 CLI 呼叫 LLM；不把歌曲決策寫入記憶。若 Phase 4 需要修改程式（例如 Windows 的 FFmpeg DLL 搜尋路徑），先另開提案並隨版本規則更新 pyproject.toml 與 plugin.json。
