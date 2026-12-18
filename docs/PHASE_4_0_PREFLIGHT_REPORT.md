# Phase 4.0 唯讀預檢報告

2026-12-18 · 依 [預評估](PHASE_4_PREFLIGHT_ASSESSMENT.md) 與 [執行計畫](PHASE_4_EXECUTION_PLAN.md) 的 4.0 階段，本輪授權為唯讀。

**做過：** 本機唯讀查詢（CIM、nvidia-smi 欄位、PATH、環境變數、目錄存在性），以及讀取官方與上游的公開中繼資料（GitHub release API、PyPI JSON、download.pytorch.org 的索引頁與 HTTP HEAD、上游釘選版的 pyproject／uv.lock／requirements、torchcodec README、FreePats 頁面）。
**沒做：** 沒有安裝、沒有下載任何套件／模型／二進位／SoundFont（只用 HEAD 取大小）、沒有 GPU 運算、沒有改全域設定或產品程式碼、沒有 commit。
**新設備無法存取。** 以下新設備欄位全部來自 2026-12-16 的 [ENVIRONMENT_INVENTORY](ENVIRONMENT_INVENTORY.md) 快照，列為「待核實」，不算本輪驗證。

標記：**VERIFIED**＝本輪直接觀察，或讀到來源的一手內容；**INFERRED**＝由已驗事實推論，推論依據寫在旁邊；**UNKNOWN**＝沒有足夠證據，不當作成立。

## 1. 設備實況

| 項目 | 現有設備（本輪實測） | 新設備（12-16 快照，待核實） |
|---|---|---|
| CPU | i7-13620H | i7-14700 |
| RAM | 實體 48 GB；本輪可用約 20.8 GB（freeKB 21,841,160） | 32 GiB；當時可用 6.47 GiB |
| GPU／VRAM | RTX 4050 Laptop，6141 MiB（本輪已用 2438 MiB），compute capability 8.9；另有 Intel UHD | RTX 5060 Ti，約 16 GB，compute capability 預期 12.0（INFERRED，Blackwell 消費級；未查 compute_cap） |
| 驅動 | NVIDIA 596.49，nvidia-smi 報 CUDA 13.2 | 621.24，CUDA UMD 13.5 |
| OS | Windows 11 家用版 10.0.26100 | 10.0.26300 |
| 磁碟 | C 剩 102.8 GB（已用 346.5）；D 剩 49.1 GB（已用 416.6） | C 剩約 54.5 GiB；D 剩約 252 GiB（皆為快照，已過期） |
| Python | 專案 .venv 為 3.12.10；系統另有 Python312 與 py launcher | 3.12.10 |
| FFmpeg | PATH 有 Gyan 9.0.1 **靜態**建置（configuration 含 `--enable-static`，GPL，目錄僅 ffmpeg／ffplay／ffprobe 三個 exe，無 DLL） | PATH 無 |
| FluidSynth／SoundFont | PATH 無；無 PIANOIZE_SOUNDFONT | 同 |
| uv | PATH 無；`%LOCALAPPDATA%\uv` 目錄存在（內容未讀） | PATH 無；曾於 work/ 取用 0.13.16 |
| Node | 24.19.0／npm 11.17.0；viewer/node_modules 不存在 | node 26.14 |
| 快取 | ~/.cache 存在；~/.cache/pianoize 與 ~/.cache/uv 不存在；HF 快取約 0 MB | 未記錄 |
| 路徑變數 | PIANOIZE*、HF_*、UV_*、XDG*、TORCH*、CUDA* 均未設定 | 未知 |

另外兩點：現有設備 GPU 已用 2.4 GB，實際可用約 3.7 GB。專案與使用者路徑皆無空白與中文。

## 2. 矩陣：VERIFIED／INFERRED／UNKNOWN

### 2.1 uv
| 項目 | 判定 | 內容與依據 |
|---|---|---|
| 官方獨立執行檔來源 | VERIFIED | GitHub astral-sh/uv release 提供 `uv-x86_64-pc-windows-msvc.zip`（15,809,813 bytes）及同名 `.sha256` 檔 |
| 最新版 | VERIFIED | 0.14.0，發佈於 2026-12-17 22:59 +08:00（昨日，剛發佈） |
| 該 zip 的 SHA-256 | VERIFIED | `4599e5fcab7f4eb1c1524c2ead0a95f825971b5d32015cdc22477193b4b7e27f`。GitHub API digest 與 `.sha256` 檔內容開頭一致（兩者都由 GitHub 端提供，不是獨立簽章） |
| 完整性方案 | INFERRED | 下載後以 Get-FileHash 比對上列值，再解到專案工具目錄，以絕對路徑呼叫，不改 PATH。release 說明提到 GitHub Artifact Attestations，可用 `gh attestation verify` 驗證，但本機是否有 gh 未查（UNKNOWN） |
| 本機已有的 uv | VERIFIED | `work/tools/uv-bootstrap/Scripts/uv.exe` 為 uv 0.13.17（2026-12-16），SHA-256 `88E1DA56B980E1B03661779904EF6F4F8A4626F8EFE02545322CA272CFF74014`，是 pip 引導安裝而非官方獨立檔，且僅在現有設備（新設備不在 PATH）。Phase 2 文件寫 0.13.16，與此不同，來源未追 |
| 版本固定 | INFERRED | 建議固定 0.14.0 官方獨立檔。0.14.0 才發佈一天，與專案 uv.lock 相容性未測（UNKNOWN），備案是沿用上列 0.13.17 |
| 全域影響 | INFERRED | 官方 install.ps1 會改 PATH 與使用者目錄，不採用 |

### 2.2 FluidSynth 與 SoundFont
| 項目 | 判定 | 內容與依據 |
|---|---|---|
| 官方 Windows release | VERIFIED | GitHub FluidSynth/fluidsynth 最新 v2.6.4（2026-12-13），含 `fluidsynth-v2.6.4-win10-x64-cpp11.zip`（2,731,260 bytes） |
| 該 zip 的 SHA-256 | VERIFIED（來源為 GitHub 上傳摘要） | `c61d0a5df1228b67efed6d7265ca51075153f6d7edb5d38bbb5fc4b806282ac4`。上游未另附簽章，UNKNOWN |
| zip 內容（exe 與 DLL 是否齊全、是否自帶相依） | UNKNOWN | 未解壓。需在 4.1 解到隔離目錄後 `fluidsynth --version` 與 DLL 列表驗證 |
| 與現有紀錄的差異 | VERIFIED | [decisions.md](decisions.md) 記的是 Homebrew 2.6.1（macOS）。Windows 取 2.6.4 是新版本，輸出是否與 2.6.1 位元相同 UNKNOWN，故驗收時不比音訊位元，只比 MIDI 與長度／LUFS |
| FluidSynth 授權 | VERIFIED（既有紀錄） | LGPL-2.1，以子行程執行，依 CLAUDE.md 不影響儲存庫。zip 內附帶 DLL 的授權 UNKNOWN，但同樣屬獨立安裝的工具 |
| SoundFont | VERIFIED | FreePats 頁面：Salamander Grand Piano **V3+2020-06-02**，SF2 版 296 MiB，授權 CC BY 3.0，作者 Alexander Holm。檔案 `SalamanderGrandPiano-SF2-V3+20200602.tar.xz`，HEAD 回 200，310,397,984 bytes，Last-Modified 2020-06-01 |
| SoundFont 雜湊 | UNKNOWN | FreePats 頁面未公布。只能在下載後計算並記入 decisions.md，屬「首次使用信任」，不是對照上游的驗證 |
| 授權疑點 | UNKNOWN | 上游 sfzinstruments 儲存庫的 GitHub 授權欄為 NOASSERTION；有第三方稱樣本自 2022 起為公有領域，未證實。沿用 CC BY 3.0 並保留署名，與既有決策一致 |
| 解壓縮後大小 | UNKNOWN | tar.xz 解壓後的 sf2 大小未知，估計需數百 MB |

### 2.3 FFmpeg shared DLL、TorchCodec、Python、PyTorch
| 項目 | 判定 | 內容與依據 |
|---|---|---|
| 現有 FFmpeg 可供 torchcodec 使用 | **VERIFIED 不可**（以 README 要求對照） | torchcodec README：需要「附獨立共享函式庫」的 FFmpeg，Windows 稱 shared release。現有為 `--enable-static`、無 DLL |
| torchcodec 支援的 FFmpeg 範圍 | VERIFIED（vendor 文件） | main 分支 README：支援 FFmpeg 4–9 全部主版本。較舊的 issue 與社群文章說 Windows 不支援 8，已與現行 README 不一致，是否過期 UNKNOWN |
| torchcodec 0.16.0 + FFmpeg 9.x + Windows 實際載入 | UNKNOWN | 文件聲稱支援，但沒有實測。需先匯入測試 |
| torchcodec 0.16.0 Windows wheel | VERIFIED | PyPI 有 cp312 win_amd64（6,427,551 bytes），requires-python ≥3.10。README：Windows 經 PyPI 為 CPU 版 |
| tsumugi 鎖定版 | VERIFIED | 釘 f97690a 的 uv.lock：torchcodec 0.16.0、torch 2.13.0+cu130、torchaudio 2.11.0+cu130、stem-splitter 0.0.9、triton-windows 3.7.1.post27；requires-python ≥3.10,<3.15。專案 Python 3.12 在範圍內 |
| torch 與 torchcodec 版本配對 | UNKNOWN | 0.16.0 對應的 torch 版本表沒有取得，但 tsumugi 鎖檔已把兩者放在一起 |
| 建議 FFmpeg | INFERRED | 選 shared 建置、主版本 7（文件範圍內，社群回報的歷史問題最少）。9.x 為備案。具體 shared 包的來源與雜湊 UNKNOWN，4.1 前須另查 |
| Windows 的 DLL 搜尋路徑 | UNKNOWN | Python 3.8+ 對原生擴充的相依 DLL 不依 PATH。torchcodec 如何找 FFmpeg DLL 未查證。須 `import torchcodec` 實測，且只對子行程設環境 |
| pianoize 對 Windows DLL 的支援 | VERIFIED（讀 preparing.md） | 只對 macOS 設 DYLD_FALLBACK_LIBRARY_PATH，Windows 沒有對應處理。若需要，屬產品程式碼變更，另案授權 |

### 2.4 RTX 5060 Ti、Blackwell sm_120、驅動與 PyTorch
| 項目 | 判定 | 內容與依據 |
|---|---|---|
| tsumugi 在 Windows 取 cu130 輪子 | VERIFIED | tsumugi pyproject 以 `pytorch-cu130` 明確索引覆蓋 `sys_platform == 'win32'`；cover 的 requirements 同樣 `torch==2.13.0+cu130` |
| cu130 的 Windows torch 輪子存在 | VERIFIED | download.pytorch.org/whl/cu130：`torch-2.13.0+cu130-cp312-cp312-win_amd64.whl`，**約 1827 MB**，上傳 2026-07-08 |
| 同索引的 torchaudio、torchcodec | VERIFIED | torchaudio 2.11.0+cu130 約 2 MB；torchcodec 0.16.0+cu130 約 14 MB（均 cp312 win_amd64） |
| cu130 輪子含 sm_120 kernel | **UNKNOWN** | 未取得 arch list 的官方記載（pytorch 的 CI 檔路徑在 main 上已找不到）。社群說 CUDA 12.8 以上建置支援 Blackwell，這是 cu128 的證據，不是 cu130。須安裝後以 `torch.cuda.get_arch_list()` 驗證 |
| 現有 4050（sm_89）可用 cu130 | INFERRED | Ada 不在被淘汰的舊架構內，cu130 一般涵蓋，未實測 |
| 驅動需求 | INFERRED | 兩台驅動（596.49、621.24）回報的 CUDA 版本皆 ≥13.2，高於 13.0，驅動層面應足夠。官方最低驅動表未查 |
| pianoize 的 generator 環境在 Windows 取得 CPU 版 torch | **VERIFIED 風險** | [tsumugi.py](../src/pianoize/tsumugi.py) GENERATOR_PACKAGES 為 `torch==2.13.0`（PyPI）。PyPI 的 Windows torch 2.13.0 輪子只有 116 MB，README 也稱 Windows 經 PyPI 為 CPU 版；cover 因此在 Windows 會靜默跑 CPU（preparing.md 的 cover 速度是在 CPU 上量的）。要用 GPU 需改產品程式碼，本輪不做，列為下一階段待授權項目 |
| triton-windows | VERIFIED | tsumugi 與 cover 都要求 `triton-windows>=3.7`，由 PyPI 提供。非官方社群套件，授權與是否需要編譯器 UNKNOWN（未查） |

### 2.5 快取導向 D 槽
| 項目 | 判定 | 內容與依據 |
|---|---|---|
| pianoize home | VERIFIED（preparing.md） | 優先序：`$PIANOIZE_HOME`，否則 `$XDG_CACHE_HOME/pianoize`，否則 `~/.cache/pianoize` |
| HF 權重 | VERIFIED（preparing.md） | `$HF_HUB_CACHE`，否則 `$HF_HOME/hub`，否則 `$XDG_CACHE_HOME/huggingface/hub`，否則 `~/.cache/huggingface/hub` |
| uv 快取與 Python | VERIFIED（preparing.md 與 uv 文件） | 預設 `~/.cache/uv`（Windows 實際位置為 `%LOCALAPPDATA%\uv`，該目錄存在）；可用 `UV_CACHE_DIR`、`UV_PYTHON_INSTALL_DIR` 改。專案 venv 位置可用 `UV_PROJECT_ENVIRONMENT` |
| 專案級做法 | INFERRED | 只在執行 pianoize 的 PowerShell 行程設定上述環境變數（可放在 work/ 下一個 `phase4-env.ps1` 以 dot-source 載入），不用 `setx`、不改系統或使用者登錄。這樣關掉視窗即還原 |
| 全域做法 | INFERRED | `setx` 或系統環境變數會影響所有程式，不採用，除非使用者另行授權 |
| HF 符號連結 | UNKNOWN | Windows 的 huggingface_hub 快取在無開發人員模式時可能不能建符號連結而改複製，使用空間倍增。需實測 |
| 新設備 D 槽 | 待核實 | 快照 252 GiB 可用，足夠；現有設備 D 只剩 49 GB，**不宜**把全部放 D（見 §4） |

## 3. 建議安裝清單與順序（全部尚未授權）

| 步 | 項目 | 版本／來源 | 位置 | 失敗回滾 | 驗收 |
|---|---|---|---|---|---|
| 1 | uv | 0.14.0（或 0.13.17）官方 zip，驗 SHA-256 | 專案外的獨立工具目錄，如 `D:\Pianoize-Tools\uv\` | 刪該目錄 | `uv --version` 輸出與版本一致 |
| 2 | FFmpeg shared | 7.x shared 建置（來源與雜湊 4.1 前確認） | `D:\Pianoize-Tools\ffmpeg-shared\` | 刪目錄 | 有 avcodec／avformat／avutil DLL；ffmpeg -version 正常；不動現有 PATH |
| 3 | FluidSynth | v2.6.4 win10-x64-cpp11，驗 SHA-256 | `D:\Pianoize-Tools\fluidsynth\` | 刪目錄 | `fluidsynth --version` |
| 4 | SoundFont | FreePats Salamander SF2 V3+20200602，下載後記錄 SHA-256 | `D:\Pianoize-Tools\soundfont\` | 刪目錄 | 設 PIANOIZE_SOUNDFONT 後 test_render.py:237、test_video.py:917 由 skip 變 pass |
| 5 | Viewer 依賴 | `npm ci --ignore-scripts`（既有 lock） | viewer/node_modules（已被忽略追蹤，需確認 .gitignore） | 刪 node_modules | npm test 59 pass；test_video.py:846、891 pass |
| 6 | torch 驗證（不含模型） | tsumugi 環境的 cu130 輪子 | `$PIANOIZE_HOME` 之下的 tsumugi/.venv | 刪該 venv | `torch.version.cuda`、`is_available()`、arch list 含本機 compute_cap、小矩陣運算。現有 4050 與新設備各一次 |
| 7 | tsumugi MIT 檢查點 | `pianoize setup`（預設只 MIT） | `$PIANOIZE_HOME`、`$HF_HOME` | 依 preparing.md 的移除指令 | setup 自檢 present；`import torchcodec` 成功 |
| 8 | 合成音訊轉錄 | `pianoize prepare` 以測試合成音訊 | work/ | 刪 work 子目錄 | 產出可通過 check |
| 後 | cover 與 SheetSage | 使用者選擇後才裝，先顯示 CC BY-NC 4.0 條款 | 同上 | 同上 | 另案 |

順序理由：先裝不涉及 GPU 與模型的工具（1–5），讓四個既有 skip 可驗；再驗 torch（6）以便早發現 sm_120 與 CPU 版問題，才下載權重（7）。

## 4. 資源需求（估算）

| 項目 | 大小 | 判定 |
|---|---|---|
| uv zip | 15.8 MB | VERIFIED |
| FluidSynth zip | 2.7 MB | VERIFIED |
| SoundFont tar.xz | 296 MiB（310,397,984 bytes）；解壓後 UNKNOWN | VERIFIED／UNKNOWN |
| FFmpeg shared | 數十至約 200 MB | INFERRED，未查 |
| torch 2.13.0+cu130 輪子 | 1.78 GiB（1827 MB） | VERIFIED |
| tsumugi venv（含 scipy、librosa 等） | 輪子下載約 2.5–3 GB，安裝後約 5–8 GB | INFERRED |
| uv 快取（輪子重複存放） | 約再加 2.5–3 GB | INFERRED |
| tsumugi 檢查點 | 約 850 MB | VERIFIED（preparing.md） |
| cover 環境（PyPI CPU torch）與權重 | 環境約 1 GB；權重約 750 MB | INFERRED／VERIFIED |
| SheetSage 權重 | 約 2.7 GB | VERIFIED（需使用者選擇） |
| 合計（MIT 路徑，不含 cover 與 SheetSage） | 約 10–14 GB | INFERRED |
| 合計（全部） | 約 15–19 GB | INFERRED |

可用空間對照：現有設備 C 102.8 GB、D 49.1 GB，兩者都夠，但現有設備 D 較小，建議快取放 C 預設位置即可，無需導向 D。新設備快照 C 約 54.5 GiB、D 約 252 GiB，導向 D 較合理。依專案規則，停止條件為可用量低於所需的 1.5 倍（約 21 GB）。

## 5. 風險與阻塞

| ID | 內容 | 狀態 |
|---|---|---|
| F1 | 現有 FFmpeg 為靜態版，torchcodec 無法使用，必須另取 shared 建置 | VERIFIED，4.1 必做 |
| F2 | pianoize generator 環境在 Windows 解析到 CPU 版 torch，cover 不會用 GPU | VERIFIED；要改須授權改產品程式碼 |
| F3 | cu130 輪子是否含 sm_120 未知 | UNKNOWN，等 torch 驗證步驟，無法在唯讀階段結案 |
| F4 | torchcodec 0.16 + FFmpeg 7／9 + Windows 的實際載入未知 | UNKNOWN |
| F5 | 新設備資料已過期且本輪不可達 | 待核實：重測 RAM、磁碟、驅動、PATH |
| F6 | SoundFont 無上游雜湊；FluidSynth 版本與紀錄（2.6.1）不同 | 需在 decisions.md 記錄日期、來源、雜湊 |
| F7 | uv 0.14.0 剛發佈，與專案 uv.lock 相容性未測 | 以 0.13.17 為備案 |
| F8 | triton-windows 為社群套件，授權與編譯器需求未查 | UNKNOWN，須在 setup 前查，依授權規則記錄 |

沒有發現需要現在停止 Phase 4 的結論性阻塞，但 F1 必須處理，F3、F4 只能在安裝後驗證。

## 6. 下一階段須使用者授權

1. 4.1 的下載與安裝：uv（版本二選一）、FFmpeg shared（來源由我先查證後再報）、FluidSynth v2.6.4、Salamander SF2（296 MiB），統一放在專案外的工具目錄，不改 PATH。
2. 是否建立 work/phase4-env.ps1（僅行程級環境變數）。
3. `npm ci --ignore-scripts` 以安裝 viewer 依賴。
4. 4.2 的極小 GPU 運算（torch 輪子約 1.8 GB 的下載含在 tsumugi 的 venv 內）。
5. 新設備存取：需使用者在該機執行同一組唯讀指令，或授權在該機開會話。
6. 是否另案修改產品程式碼：Windows 的 FFmpeg DLL 路徑（F4）與 generator 的 CUDA torch（F2）。這會觸發版本規則（pyproject.toml、plugin.json、uv lock）。
7. 非商用權重（cover、SheetSage）是否安裝，仍維持預設不安裝。

## 7. 來源

- uv：https://github.com/astral-sh/uv/releases（API：/repos/astral-sh/uv/releases/latest）
- FluidSynth：https://github.com/FluidSynth/fluidsynth/releases（v2.6.4）
- SoundFont：https://freepats.zenvoid.org/Piano/acoustic-grand-piano.html
- torchcodec：https://github.com/meta-pytorch/torchcodec（README，Installing TorchCodec）、https://pypi.org/project/torchcodec/0.16.0/
- PyTorch 輪子：https://download.pytorch.org/whl/cu130/torch/、https://pypi.org/project/torch/2.13.0/
- 上游釘選：anime-song/tsumugi@f97690a 的 pyproject.toml 與 uv.lock；anime-song/tsumugi-piano-cover@36f50c1 的 requirements.txt
- 搜尋結果中的社群討論（discuss.pytorch.org 等）只作為 UNKNOWN 的背景，不作為證據。
