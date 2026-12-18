# Phase 4 預評估（唯讀）

2026-12-18 · 接續已結案的 [Phase 3](PHASE_3_CLOSURE.md)。本文只讀取檔案與既有文件，並對本機做唯讀查詢（Get-Command、nvidia-smi 設備欄位、Win32 CIM、目錄大小）。未改產品程式碼，未安裝依賴，未下載模型，未跑 GPU 工作負載，未改全域環境，未 commit。計畫見 [PHASE_4_EXECUTION_PLAN.md](PHASE_4_EXECUTION_PLAN.md)。

證據分級：**觀察**＝本輪在現有設備或文件直接看到；**文件**＝來自專案文件或固定版本的紀錄，本輪未驗；**未知**＝無證據。

## 1. 設備比較

| 項目 | 現有設備（本輪觀察） | 新設備（[ENVIRONMENT_INVENTORY](ENVIRONMENT_INVENTORY.md)，2026-12-16 快照） |
|---|---|---|
| CPU | i7-13620H | i7-14700 |
| RAM | 約 47.6 GB（可見） | 32 GiB，盤點時可用約 6.5 GiB |
| GPU | RTX 4050 Laptop，6141 MiB，驅動 596.49（Ada，sm_89） | RTX 5060 Ti，約 16 GB，驅動 621.24，CUDA UMD 13.5（Blackwell，sm_120） |
| 系統 | Windows 11 家用版 10.0.26100 | Windows 11 家用版 10.0.26300 |
| 磁碟 | C 可用約 104 GB，D 約 49 GB | C 約 54.5 GiB，D 約 252 GiB |
| FFmpeg | 已有，WinGet 的 Gyan 9.0.1 full_build（ffmpeg、ffprobe 在 PATH）。該 bin 目錄無 DLL，疑為靜態建置，**未驗** | 盤點時 PATH 無 |
| FluidSynth／SoundFont | PATH 無 fluidsynth，無 PIANOIZE_SOUNDFONT | 盤點時 PATH 無 |
| uv／.venv | PATH 無 uv；專案 .venv 存在 | PATH 無 uv，無 .venv（之後僅在 work/ 取用 uv 0.13.16） |
| Node | 24.19.0／npm 11.17.0；viewer/node_modules 不存在 | node 26.14，npm.cmd 可用 |
| 快取 | ~/.cache/pianoize 不存在；~/.cache/huggingface 約 0 MB | 盤點未記錄，視為未建立 |

注意：兩份清單並非同時取得。新設備欄位是 12-16 快照，部分項目（RAM 可用量、磁碟）已過期，執行前須重查。若 Phase 3 的 Python／Viewer 結果是在新設備上取得，則 Phase 3 與兩者的 GPU 工作負載皆無關（998 passed 不含 tsumugi 測試，兩項 deselected）。

## 2. 逐項評估

### 2.1 PyTorch CUDA 與 Blackwell（sm_120）
- 文件：tsumugi-piano-cover 的 requirements 釘 `torch==2.13.0+cu130`；pianoize 的 generator 環境釘 `torch==2.13.0`（[tsumugi.py](../src/pianoize/tsumugi.py) GENERATOR_PACKAGES），在 Windows 由 PyPI 解析會得到哪個 CUDA 變體**未知**。tsumugi 本身的 torch 版本與 CUDA 變體以其鎖檔為準，本輪未讀取。
- 風險：RTX 5060 Ti 需要含 sm_120 kernel 的建置（CUDA 12.8 以上）。cu130 輪子理論上涵蓋，但 PyPI 預設 Windows 輪子是否為 CUDA 版**未知**，可能裝成 CPU 版而靜默退回 CPU。
- 驅動 621.24（CUDA 13.5 UMD）高於 cu130 需求，向下相容，**未驗**。
- 現有設備 4050（sm_89）不是 Blackwell，其結果不能證明新設備可用，反之亦然。
- 驗證點：`torch.version.cuda`、`torch.cuda.get_arch_list()` 含 sm_120、小型張量運算。屬 GPU 步驟，本輪不做。

### 2.2 Tsumugi 與模型資源
- 文件：`pianoize setup` 約 850 MB（MIT 檢查點）；`--cover` 另約 750 MB（CC BY-NC 4.0）；`--sheetsage` 另約 2.7 GB（CC BY-NC 4.0）。CLI 預設只裝 MIT 模型，非商用權重須先顯示條款並取得明確選擇（AGENTS.md、CLAUDE.md）。
- VRAM：上游建議 12 GB（[ENVIRONMENT_INVENTORY](ENVIRONMENT_INVENTORY.md) 引述）。16 GB 滿足；6 GB 低於建議，是否可跑、是否需要低顯存調整**未知**，且專案無低顯存依據，不得臆測調整。
- 文件：Apple Silicon 上轉錄約為曲長 2 倍、cover 約 1/3、stem 步驟峰值約 2.6 GB RAM（5 分鐘）。這是 MPS／CPU 數字，**不能換算**成 CUDA 吞吐量。
- RAM：新設備 32 GiB，盤點時可用僅 6.5 GiB，多模型同時載入有風險。現有設備 47.6 GB 較寬裕。
- 分工建議見 §3。

### 2.3 FFmpeg 與 TorchCodec
- 文件：tsumugi 鎖定 torchcodec 0.16.0，PyPI 有 cp312 Windows wheel（audit 已查），本機載入**未證明**。
- 重點風險：torchcodec 需要 **FFmpeg 共享函式庫（DLL）**，僅有 ffmpeg.exe 不足以證明解碼（審計文件已記）。[preparing.md](preparing.md) 只為 macOS 設定 DYLD_FALLBACK_LIBRARY_PATH，**Windows 沒有對應處理**。
- 現有設備的 Gyan 9.0.1 full_build 目錄看不到 DLL，可能是靜態版；應使用 shared 建置，且版本須在 torchcodec 0.16 支援範圍內。FFmpeg 9.x 是否受 0.16 支援**未知**，需查 torchcodec 相容表後再選版本。
- 授權：Gyan full 為 GPL 建置，依 [decisions.md](decisions.md#licenses) 只在 tsumugi 自身行程載入、獨立安裝，不入庫，與既有決策一致。
- 影片流程另用 ffmpeg／ffprobe 為獨立子行程，不受 DLL 問題影響（Phase 3 有 test_video 兩項因環境條件被 skip）。

### 2.4 FluidSynth 與 SoundFont
- 文件：FluidSynth（LGPL-2.1）為子行程，旗標固定 `-R 0 -C 0 -r 44100`，預設 gain 0.5；原先核准安裝方式為 Homebrew。Windows 取得方式（官方 release 壓縮檔、scoop 或 choco）需使用者選擇，**專案無 Windows 安裝決策**。
- SoundFont：Salamander Grand Piano V3（CC BY 3.0，經 FreePats），須經 PIANOIZE_SOUNDFONT 指定；兩台設備皆未設定。下載前須記錄日期與來源於 decisions.md（授權規則）。
- 對應測試：test_render.py:237、test_video.py:917 兩項目前 skip，可作為驗收。
- 輸出位元層面確定性：同機同版本可重現；跨機器（FluidSynth 版本、取樣率、SoundFont 檔）不保證，驗收只比 MIDI，音訊用 LUFS 與長度做容差檢查。

### 2.5 依賴相容性
- pianoize 核心：mido、numpy、soundfile、typer、verovio==6.4.1（有 win_amd64 輪子），Python 3.12，Phase 3 已在 Windows 通過。
- 模型環境在各自 venv，符合「衝突依賴分環境」規則；tsumugi 的 stem／sheetsage extras 與 `uv sync --locked` 在 Windows 的解析**未驗**。
- uv 兩台皆不在 PATH。CLAUDE.md 規定 uv 用於 lock 與 setup；安裝 uv 屬全域變更，需使用者決定（可退而用 work/ 內獨立副本，如 Phase 2 做法）。
- Viewer：playwright-core 1.64.0，使用系統 Chrome，現有設備 node_modules 尚未建立，影片整合測試於兩台皆為 skip／未驗。

### 2.6 快取與路徑
- 文件：pianoize home 為 `$PIANOIZE_HOME`，否則 `~/.cache/pianoize`；HF 權重在 `~/.cache/huggingface/hub`；uv 在自己的快取。權重不得進入 work/ 或儲存庫。
- 兩台目前皆無模型快取，約需 1.6 GB（MIT＋cover）至 4.3 GB（再加 SheetSage）的使用者 profile 空間。新設備 C 槽僅約 54 GiB 可用，須留意 uv 快取、torch CUDA 輪子（數 GB）與 HF 快取疊加。可用 `PIANOIZE_HOME`、`HF_HOME` 指向 D 槽，但屬環境變更，需使用者選擇。
- 使用者名稱為 Owner（無空白）；專案路徑 D:\Pianoize-Codex 無空白、無中文。

### 2.7 Unicode 路徑
- 已驗（Phase 3）：Windows 解碼 UTF-8、worker 輸出 UTF-8、test_portable_midi 含中文與引號。
- 未驗：音訊、MIDI、FluidSynth、Chrome／Playwright、FFmpeg 管線在中文與空白路徑下的行為，非 ASCII 管線與引號（[Phase 3 保留事項](PHASE_3_CLOSURE.md)）。libsndfile、torchcodec、FluidSynth 的 Windows 寬字元路徑支援為已知常見風險點，**未知**，需以中文含空白的暫存目錄實測。

## 3. 硬體分工建議

| 工作 | 建議設備 | 理由 |
|---|---|---|
| 核心 CLI、測試、編曲驗證、viewer 測試 | 兩台皆可，現有設備優先 | 無 GPU 依賴，RAM 較大 |
| tsumugi 轉錄、stem、cover 生成 | 新設備（16 GB） | 滿足上游 12 GB 建議；現有 6 GB 低於建議 |
| 低風險 CUDA 煙霧測試 | 兩台各一次 | 4050（sm_89）驗流程，5060 Ti（sm_120）驗 Blackwell，兩者不可互相代表 |
| FluidSynth、影片渲染 | 先於現有設備 | 已有 FFmpeg；新設備 PATH 缺工具 |
| 人工聽審 | 使用者 | 任何設備皆不能自動化 |

新設備 RAM 32 GiB，不同時載入轉錄與 cover，兩步驟依 CLI 既有順序逐一執行。

## 4. 風險登錄

| ID | 風險 | 影響 | 可能性 | 對策 |
|---|---|---|---|---|
| R1 | PyPI 預設 torch 為 CPU 版，靜默回退 | 慢數十倍，結果仍「成功」 | 中 | 先確認 `torch.cuda.is_available()` 與 arch list，再接受執行 |
| R2 | torch 輪子不含 sm_120 | 新設備 GPU 不可用 | 低（cu130） | 預檢 arch list；失敗則記錄並退 CPU，不改上游邏輯 |
| R3 | FFmpeg 無共享 DLL 或版本超出 torchcodec 0.16 範圍 | tsumugi 無法解碼 | 高 | 先查相容表；選 shared 建置；於子行程環境設定 PATH，不改全域 |
| R4 | 缺 FluidSynth／SoundFont | 無法渲染 wav／影片 | 確定 | 使用者核准安裝方式及來源，並記錄授權 |
| R5 | C 槽空間不足（新設備） | 安裝中斷 | 中 | 預估 8–12 GB 並先導向 D 槽快取（需使用者核准） |
| R6 | 中文／空白路徑的原生函式庫失敗 | 特定歌曲失敗 | 中 | 以含中文空白的測試目錄跑合成音訊，非真實歌曲 |
| R7 | 新設備 RAM 可用量低 | OOM | 中 | 執行前重查，逐步載入 |
| R8 | 上游釘選（f97690a、36f50c1）與新硬體不相容 | 阻塞 | 未知 | 不升級上游；記錄為阻塞，交使用者決定 |

## 5. 不在範圍

不擴張 G1–G7，不改上游音樂邏輯、釘選、模型選擇或預設的 MIT 模型政策。非商用權重（cover、SheetSage）只在使用者明確選擇後處理。人工聽審、真實 Claude 會話、POSIX 重測、自訂代理、完整重啟、原生 EXE、Windows 關閉與回收仍是 Phase 3 保留事項，並不因本預評估而解除。

## 6. 結論

Phase 4 可進行，但有三個前置決策屬使用者：（1）uv 取得方式、（2）FluidSynth 與 SoundFont 的 Windows 安裝來源，（3）快取是否導向 D 槽。最大技術風險是 FFmpeg 共享 DLL 與 torchcodec 0.16 的相容（R3）及 torch CUDA 變體（R1、R2）。兩者都應先以不下載權重的方式驗證，詳見執行計畫。
