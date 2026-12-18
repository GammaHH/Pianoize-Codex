# Phase 4.1A 隔離工具鏈部署報告

2026-12-18 · 授權範圍：隔離部署 FFmpeg shared、FluidSynth、Salamander SoundFont，沿用 uv 0.13.17，`npm ci --ignore-scripts`，追加唯讀查證。未含完整 Phase 4.1、GPU 驗證、產品程式碼修改。承接 [Phase 4.0 報告](PHASE_4_0_PREFLIGHT_REPORT.md)。

證據目錄：`work/phase4-1a-20261218-154331/`（以下簡稱「證據」）。工具目錄：`work/toolchain/`（被 `.gitignore` 的 `work/` 涵蓋，在專案內但不進版本庫）。

標記：**VERIFIED**＝本輪實測或由一手來源讀到；**INFERRED**＝由已驗事實推論；**UNKNOWN**＝證據不足；**BLOCKED**＝無法進行。

## 1. 執行前後狀態

| 項目 | 執行前（Gate） | 執行後 |
|---|---|---|
| HEAD／分支 | c54a0d4ac095ab15ee0f1d40f9d1ed67139b027e／codex/native-integration | 相同 |
| git status | M PHASE_3_HANDOFF、M REGRESSION_REPORT、?? PHASE_3_CLOSURE、?? PHASE_4_0_PREFLIGHT_REPORT、?? PHASE_4_EXECUTION_PLAN、?? PHASE_4_PREFLIGHT_ASSESSMENT | 相同，另新增本報告（未追蹤） |
| Phase 3 Closure | 有效：CLOSED（PASS），HEAD 與 Viewer 證據（Completed=True Exit=0）一致 | 未動 |
| 歷史證據 | work/ 下 phase3-* 共 5 個目錄、tools、pytest-temp-p4 | 全部保留，未清理 |
| package-lock.json（viewer） | SHA-256 353BE576…383C2 | **相同**，未改 |
| 磁碟 | C 剩 102 GB；D 剩 49.1 GB（工具放在 D 槽的專案目錄內） | D 剩 47.3 GB（本輪佔 1.84 GB） |
| PATH／registry／環境變數 | — | 未改。使用者 PATH 不含工具；本行程 PATH 無 toolchain 項；未用 setx |

Gate 結論：Phase 3 Closure 與證據一致，繼續執行。

## 2. 工具矩陣

### 2.1 uv（沿用，未升級）
| 欄位 | 內容 | 判定 |
|---|---|---|
| 確切版本 | uv 0.13.17（d5cdcc6f2 2026-12-16 x86_64-pc-windows-msvc），`--version` exit 0 | VERIFIED |
| 路徑 | `work/tools/uv-bootstrap/Scripts/uv.exe`，33,937,712 bytes | VERIFIED |
| SHA-256 | `88E1DA56B980E1B03661779904EF6F4F8A4626F8EFE02545322CA272CFF74014` | VERIFIED |
| 來源 | 以 pip 安裝（`uv-0.13.17.dist-info/INSTALLER` 為 pip），即 PyPI 的 uv 輪子；RECORD 登記的 uv.exe 雜湊與上列相符（base64 `iOHaVrmA…`＝十六進位 88E1DA56…） | VERIFIED（RECORD 一致）；是否原封取自 PyPI 未另對照 PyPI 上的輪子雜湊，INFERRED |
| 與 Phase 2 文件的差異 | [BASELINE_VALIDATION.md](BASELINE_VALIDATION.md) 第 8 行記 uv 0.13.16；現存為 0.13.17（pip 安裝日 2026-12-16）。可能在 Phase 2 之後升級。兩者未對賬 | VERIFIED 差異；原因 UNKNOWN。0.13.16 的測試結果不能直接當作 0.13.17 的結果 |
| 授權 | MIT 或 Apache-2.0（上游雙授權）；本輪未再查 | INFERRED |
| 磁碟 | 約 34 MB（uv.exe）；venv 其餘為 pip 本體 | VERIFIED |
| Smoke | `uv --version` exit 0 | VERIFIED |
| 回滾 | 無改動，無需回滾 | — |

### 2.2 FFmpeg shared
| 欄位 | 內容 | 判定 |
|---|---|---|
| 確切版本 | FFmpeg 9.1，Gyan「full_build-shared」，libavcodec 63.24.100、libavformat 63.16.100、libavutil 61.19.100、libswresample 7.6.100、libswscale 10.5.100、libavfilter 12.8.100、libavdevice 63.5.100；原始碼 FFmpeg commit 74e4393595 | VERIFIED |
| 下載來源 | https://github.com/GyanD/codexffmpeg/releases/download/9.1/ffmpeg-9.1-full_build-shared.7z（62,725,208 bytes） | VERIFIED |
| SHA-256 | `6bc6f09cd4379ed914489728044c1e0115861a9d47f7a1c07d71b8bec02708d7`，下載後重算相符 | VERIFIED |
| 驗證出處 | 兩個管道給出相同雜湊：GitHub release API 的資產摘要，以及 gyan.dev 發布的 `ffmpeg-release-full-shared.7z.sha256`。兩者都來自同一發行方（Gyan），不是第三方簽章，也沒有 PGP 簽章可驗 | VERIFIED（雙管道一致）；獨立簽章 UNKNOWN |
| 為何不是 .zip | .zip 只有 GitHub 摘要，gyan.dev 無對應 .sha256（404），故選有雙管道的 .7z；以 Windows 內建 `tar`（bsdtar 3.8.9）解開 | VERIFIED |
| 是否 shared | `configuration` 含 `--enable-shared`，不含 `--enable-static`；`ffmpeg.exe` 僅 666,624 bytes。負向對照：把 ffmpeg.exe 單獨複製到空目錄執行，回傳 -1073741515（0xC0000135，找不到 DLL）；同目錄執行則 exit 0 | VERIFIED |
| 必要 DLL（位於 bin/） | avcodec-63、avdevice-63、avfilter-12、avformat-63、avutil-61、swresample-7、swscale-10 | VERIFIED（存在）；各 exe 實際匯入表未逐一解析，INFERRED |
| 與 TorchCodec 0.16.0 相容依據 | (1) torchcodec v0.16.0 發行說明：「FFmpeg 9 support」。(2) v0.16.0 的 README：支援 FFmpeg 主版本 4–9，且需附共享函式庫。(3) v0.16.0 的 `windows_wheel.yaml` CI 對 FFmpeg 4、5、6、7、8、9 逐一建置並跑 smoke test，另在 9 上跑完整測試；註記 FFmpeg 5 在 Windows 有 segfault（avcodec_open2，傳入錯誤參數時） | VERIFIED（上游文件與 CI 設定）。CI 用的是 conda-forge 建置，**不是** Gyan 建置，兩者能否同樣載入 UNKNOWN |
| 實際載入 | torchcodec 在本機尚未安裝，`import torchcodec` 與 DLL 搜尋路徑未測 | UNKNOWN，待 4.1B |
| 授權 | `--enable-gpl --enable-version3`，隨附 LICENSE 為 GPL v3。依 [decisions.md](decisions.md#licenses)，獨立安裝工具以子行程或在 tsumugi 自身行程載入，不進儲存庫 | VERIFIED |
| 磁碟 | 解壓後 269.1 MB（下載檔 59.8 MiB 另計） | VERIFIED |
| 安裝路徑 | `work/toolchain/ffmpeg-shared/ffmpeg-9.1-full_build-shared/bin/` | VERIFIED |
| Smoke | `ffmpeg -version`、`ffprobe -version` exit 0；`ffmpeg` 產生 1 秒 440 Hz sine，`ffprobe` 讀回 pcm_s16le、44100 Hz、1.000000 s，皆 exit 0。全程未改 PATH，以絕對路徑呼叫 | VERIFIED |
| 回滾 | 刪除 `work/toolchain/ffmpeg-shared/`（及選擇性刪 downloads 內的 7z）。無其他副作用 | — |

與 4.0 報告的差異：4.0 曾建議 FFmpeg 7 為備案較穩。現有證據顯示 torchcodec 0.16.0 明確支援並在 Windows CI 測過 9，加上發行方的 9.1 是穩定標籤版（非每日快照），故選 9.1。7.x 仍是備案，若 4.1B 載入失敗再換。

### 2.3 FluidSynth
| 欄位 | 內容 | 判定 |
|---|---|---|
| 確切版本 | FluidSynth 2.6.4（runtime 與 executable 均 2.6.4），win10-x64-cpp11 | VERIFIED |
| 下載來源 | https://github.com/FluidSynth/fluidsynth/releases/download/v2.6.4/fluidsynth-v2.6.4-win10-x64-cpp11.zip（2,731,260 bytes），上游官方 release | VERIFIED |
| SHA-256 | `c61d0a5df1228b67efed6d7265ca51075153f6d7edb5d38bbb5fc4b806282ac4`，下載後重算相符 | VERIFIED（對照 GitHub 資產摘要）。上游無另行發布的校驗檔或簽章，UNKNOWN |
| 安裝路徑 | `work/toolchain/fluidsynth/fluidsynth-v2.6.4-win10-x64-cpp11/bin/` | VERIFIED |
| 檔案 | `fluidsynth.exe`（230,912）、`libfluidsynth-3.dll`（910,336）、`SDL3.dll`（2,453,504）、`sndfile.dll`（2,603,520）。zip 內**沒有** LICENSE 檔 | VERIFIED |
| 必要 DLL | 負向對照：fluidsynth.exe 單獨執行回傳 -1073741515（缺 DLL），同目錄 exit 0。哪幾個是必要的未逐一拆解：libfluidsynth-3 與 sndfile 必要，SDL3 在其功能清單為「SDL3: no」，推論為可有可無 | INFERRED |
| 功能（`--version`） | 音訊檔輸出 yes，libsndfile yes，SF3／DLS yes，音訊驅動 WASAPI／DSound／WaveOut | VERIFIED |
| 授權 | 程式印出「Distributed under the LGPL license」，與 decisions.md 的 LGPL-2.1 記錄一致。隨附 sndfile.dll、SDL3.dll 的授權未在 zip 內說明，推論分別為 LGPL-2.1 與 zlib | INFERRED（獨立工具，不影響儲存庫） |
| 磁碟 | 6.1 MB | VERIFIED |
| Smoke | `--version` exit 0（耗時約 10 秒，原因未查）；以 `-ni -R 0 -C 0 -r 44100 -g 0.5 -F` 載入下列 SoundFont，渲染 3 音的最小 MIDI（56 bytes），exit 0；輸出 4.52 秒、44100 Hz、立體聲，volumedetect mean -41.4 dB／max -22.2 dB（非靜音）。同命令渲染兩次，WAV 的 SHA-256 完全相同（`346EB274…5B227`）。唯一警告為 channel 9 無鼓組 preset（預期，SoundFont 只有鋼琴） | VERIFIED（同機同版本可重現；跨機不保證，UNKNOWN） |
| 旗標 | 與 decisions.md 的固定旗標一致（`-R 0 -C 0 -r 44100`，gain 0.5） | VERIFIED |
| 回滾 | 刪除 `work/toolchain/fluidsynth/` | — |

### 2.4 SoundFont
| 欄位 | 內容 | 判定 |
|---|---|---|
| 名稱與版本 | Salamander Grand Piano **V3+20200602**，FreePats SF2 衍生版 | VERIFIED |
| 來源 | https://freepats.zenvoid.org/Piano/SalamanderGrandPiano/SalamanderGrandPiano-SF2-V3+20200602.tar.xz（310,397,984 bytes，Last-Modified 2020-06-01） | VERIFIED |
| SHA-256（下載檔） | `15edb061d7ba60d58332f72dba8f8ce40988048cc703f935e6320f37d650e213` | **上游未提供獨立雜湊**；此值為下載後自行計算，屬首次使用信任，不是對照上游驗證 |
| SHA-256（解開的 .sf2） | `712D0E681EFBE5203A8014E9B3E84168F1908C82F2F6FB13BD2C77D6D72C70B7`（1,266,462,334 bytes） | 同上，自行計算 |
| 授權與署名 | CC BY 3.0（隨附 readme 與 FreePats 頁面）。原作者 Alexander Holm；SF2 由 roberto@zenvoid.org 為 FreePats 製作。署名行沿用 decisions.md：「Piano sound: Salamander Grand Piano V3 by Alexander Holm (CC BY 3.0), via FreePats.」 | VERIFIED |
| 內容差異 | readme 明載此 SF2 為簡化版，**不含**振幅速度追蹤（amp_veltrack）、踏板／琴槌／弦共鳴釋放雜音。這與 SFZ 原版音色不同，也與 decisions.md 對此音源的描述可能不完全一致。對聽感與響度的影響未評 | VERIFIED（readme）；影響 UNKNOWN |
| 磁碟 | 解壓後 **1.18 GB**（4.0 估「數百 MB」低估）；下載檔 296 MiB | VERIFIED |
| 安裝路徑 | `work/toolchain/soundfont/SalamanderGrandPiano-SF2-V3+20200602/SalamanderGrandPiano-V3+20200602.sf2` | VERIFIED |
| Smoke | 由上節 FluidSynth 以此 SF2 渲染成功（載入約 1 秒內完成） | VERIFIED |
| 回滾 | 刪除 `work/toolchain/soundfont/` | — |

### 2.5 Viewer 依賴
| 欄位 | 內容 | 判定 |
|---|---|---|
| 命令 | `cmd.exe /d /s /c ""C:\Program Files\nodejs\npm.cmd" ci --ignore-scripts --no-audit --no-fund --fetch-retries=0`，工作目錄 viewer/，Start-Process -Wait -PassThru | VERIFIED |
| 結果 | Completed=True，Exit=0，「added 1 package」（playwright-core 1.64.0） | VERIFIED |
| package-lock.json | 執行前後 SHA-256 相同，git status 未顯示 viewer 變動 | VERIFIED |
| lifecycle scripts | 以 `--ignore-scripts` 停用 | VERIFIED |
| 磁碟 | node_modules 約 13 MB，被 `.gitignore` 的 `node_modules/` 涵蓋 | VERIFIED |
| Smoke | `npm test`：59 tests、59 pass、0 fail、0 skipped，Completed=True Exit=0（證據 viewer-test.*） | VERIFIED |
| 未做 | 瀏覽器擷取與影片整合測試（test_video 846、891）需 Chrome，屬完整 4.1，**未執行** | — |
| 回滾 | 刪除 `viewer/node_modules/` | — |

## 3. 追加唯讀查證

### 3.1 CUDA 13 在 Windows 的最低驅動（NVIDIA CUDA Toolkit Release Notes）
- CUDA 13.0 對應驅動分支 R580；表 3「Minor Version Compatibility」：13.x 應用在驅動 **≥ 580** 即可執行（無上限）。VERIFIED（NVIDIA 官方文件，本輪讀取）。
- 注意：官方表只給 13.x 通用的 ≥580；Windows 專屬的 13.0 GA／Update 確切驅動版號未取得，UNKNOWN。使用 580 作為門檻。

| 設備 | 驅動 | 對 ≥580 | 狀態 |
|---|---|---|---|
| 現有（RTX 4050 Laptop） | 596.49（nvidia-smi 報 CUDA 13.2） | 通過 | VERIFIED（本輪實測） |
| 新設備（RTX 5060 Ti） | 621.24（CUDA UMD 13.5，12-16 快照） | 通過 | 待核實（快照，本輪不可達） |

### 3.2 TorchCodec 0.16.0 與 FFmpeg
見 §2.2。補充：v0.16.0 發行說明稱相容 `torch >= 2.11`；tsumugi 鎖檔為 torch 2.13.0+cu130，在範圍內。VERIFIED（上游文件）。

### 3.3 CPU／CUDA 版本的判定方式（更正 4.0）
4.0 報告以 PyPI Windows torch 輪子約 116 MB 作為「CPU 版」的證據，**輪子大小不構成證據**，此處更正：
- 有一手說法：torchcodec README 稱「在 macOS 與 Windows 上 `pip install torch` 安裝的是 CPU-only 輪子」。這是 torchcodec 專案對 PyTorch 預設行為的描述，不是 PyTorch 官方文件，且僅涵蓋預設索引。判定下調為 **INFERRED**。
- pianoize 的 `GENERATOR_PACKAGES` 為不帶索引的 `torch==2.13.0`，Windows 上實際解析結果與 CUDA 變體，**只能在安裝後以 `torch.version.cuda` 為準**（見 §4）。因此 4.0 的 F2「generator 在 Windows 取得 CPU 版」改列 **INFERRED，待 4.1B 實測**。
- tsumugi 鎖檔以 `pytorch-cu130` 索引強制 Windows 取 `torch 2.13.0+cu130`：VERIFIED（鎖檔與 pyproject 內容）。該輪子是否含 sm_120 仍 UNKNOWN。

## 4. Phase 4.1B GPU Runtime Validation 建議計畫（本階段僅規劃，未執行）

前提：4.1A 結論被接受，並取得 4.1B 授權。torch 輪子約 1.8 GB，須使用者核准下載。

1. **隔離環境**：以 uv 0.13.17 在 `work/toolchain/venv-gpu-check/`（或使用者指定）建立 Python 3.12 虛擬環境，只裝 `torch==2.13.0+cu130`（索引 `https://download.pytorch.org/whl/cu130`）與 `torchcodec==0.16.0`，先驗輪子雜湊（索引頁提供 SHA-256）。不裝 tsumugi、不下載模型。快取以行程級 `UV_CACHE_DIR`、`UV_PYTHON_INSTALL_DIR`、`UV_PROJECT_ENVIRONMENT` 導向工具目錄，不用 setx。
2. **GPU 驗收腳本**（獨立腳本，位於 work/，不屬產品程式碼），輸出 JSON，記錄 StartTime、EndTime、Completed、ExitCode：
   - `torch.__version__`、`torch.version.cuda`
   - `torch.cuda.is_available()`
   - `torch.cuda.get_device_name(0)`、`torch.cuda.get_device_capability(0)`（4050 預期 (8,9)；5060 Ti 預期 (12,0)，未驗）
   - `torch.cuda.get_arch_list()`，必須含目前裝置對應的 `sm_89`／`sm_120`（或可 JIT 的 PTX，如 `compute_120`）
   - 最小 CUDA tensor 運算：1024×1024 float32 `matmul`、`torch.cuda.synchronize()`、與 CPU 結果比對（容差）、讀回 VRAM 使用量
3. **判定規則**：`is_available()` 為 False、arch list 缺目前 capability 且無 PTX、或運算出錯，皆為失敗；失敗時停止並保留輸出，不改上游釘選、不換版本。`torch.version.cuda` 為 None 表示 CPU 版，不得以輪子大小代替。
4. **TorchCodec／FFmpeg 載入**：在同一環境對 FFmpeg 9.1 shared 做 `import torchcodec` 與一個最小音訊解碼（用 4.1A 產生的 sine.wav）。DLL 路徑只在該子行程設定（臨時前置 PATH 或 `os.add_dll_directory`），不改全域。失敗則改用 FFmpeg 7.x shared 並回報。
5. **設備**：現有 4050（sm_89，驅動 596.49）先做，作流程驗證；新設備 5060 Ti（sm_120）另做，兩者結果分別記錄，不互相代表。需要新設備的存取方式（見 §7）。
6. **清理與回滾**：刪除該 venv 與其 uv 快取子目錄即可還原；結束後報告 VRAM、耗時、磁碟增量。
7. **通過條件**：現有設備全部項目通過；新設備 `get_arch_list()` 含 sm_120（或 PTX 且最小運算成功）；torchcodec 解碼成功。

## 5. 回滾總表

| 項目 | 回滾 |
|---|---|
| FFmpeg shared | `Remove-Item work/toolchain/ffmpeg-shared -Recurse` |
| FluidSynth | `Remove-Item work/toolchain/fluidsynth -Recurse` |
| SoundFont | `Remove-Item work/toolchain/soundfont -Recurse` |
| 下載檔（可選） | `Remove-Item work/toolchain/downloads -Recurse`（358 MB；若要保留可重現性則留下） |
| Viewer 依賴 | `Remove-Item viewer/node_modules -Recurse` |
| 全部 | 以上全部刪除；證據目錄 `work/phase4-1a-20261218-154331/` 保留。無 PATH、registry、環境變數或全域設定需要還原 |

## 6. 來源、版本、雜湊與授權清單

| 項目 | 版本 | 來源 | SHA-256 | 授權 |
|---|---|---|---|---|
| uv | 0.13.17 | PyPI（pip 安裝，本機既有） | 88E1DA56…74014（uv.exe） | MIT／Apache-2.0（INFERRED） |
| FFmpeg shared | 9.1 full_build-shared | github.com/GyanD/codexffmpeg release 9.1（.7z） | 6bc6f09c…8d7 | GPL v3（含 `--enable-gpl --enable-version3`） |
| FluidSynth | 2.6.4 win10-x64-cpp11 | github.com/FluidSynth/fluidsynth release v2.6.4 | c61d0a5d…ac4 | LGPL-2.1（INFERRED 對照既有記錄） |
| Salamander SF2 | V3+20200602 | freepats.zenvoid.org（tar.xz） | 15edb061…e213（tar.xz，自算）／712D0E68…70B7（.sf2，自算） | CC BY 3.0，須署名 |
| playwright-core | 1.64.0（lock 釘選） | npm（`npm ci`） | 依 package-lock.json | 未再查（INFERRED Apache-2.0） |

所有二進位的個別雜湊在證據 `binary-hashes.txt`。依授權規則，FluidSynth 版本與 SoundFont 檔的日期、來源、雜湊須寫入 decisions.md；**本輪未改 decisions.md**，列為 CTO 決策項。

## 7. 新設備狀態

**不可達。** 本會話沒有到新設備的連線：ListAgents 只列出本機上的兩個同伴會話，遠端控制（Remote Control）關閉，雲端與其他電腦不在清單內。因此新設備欄位仍是 2026-12-16 快照，全部「待核實」。未對其執行任何指令。已備妥可由使用者在該機貼上執行的唯讀盤點指令（沿用 [ENVIRONMENT_INVENTORY](ENVIRONMENT_INVENTORY.md) 的盤點命令），需要時另行提供。

## 8. 仍需 CTO 決策的事項

1. **接受 FFmpeg 9.1 shared**（取代 4.0 的 7.x 建議）？理由見 §2.2。
2. **FluidSynth 2.6.4 與 SoundFont 寫入 decisions.md**（版本、日期、來源、雜湊、署名行）及相應的版本號規則：這會改 docs/，依 CLAUDE.md 觸發版本規則，但不 commit。是否授權編輯 decisions.md？
3. **SoundFont 取捨**：此 SF2 是簡化衍生版（無踏板／共鳴雜音），且 1.18 GB。是否接受，或改評估 decisions.md 所述備選 Upright Piano KW（CC0，另一 SF2 下載）？聽感須人工聽審。
4. **SoundFont 的信任模型**：上游無雜湊，接受自算雜湊作為首次使用信任？
5. **uv**：維持 0.13.17（pip 引導、非官方獨立檔）或改取官方 0.14.0 獨立檔？0.13.16→0.13.17 的差異原因不明，是否補查？
6. **工具位置**：目前在 `work/toolchain/`（專案內、被忽略追蹤、與 work/ 一起被清掉的風險）。是否改放專案外的固定目錄（如 `D:\Pianoize-Tools`）？
7. **是否授權 4.1B**（約 1.8 GB torch cu130 下載、最小 GPU 運算），及新設備的存取方式（遠端控制、在該機開會話，或由使用者貼指令）。
8. **產品程式碼變更是否另案**：Windows 的 FFmpeg DLL 路徑、generator 的 CUDA torch。待 4.1B 實測後再決定。
9. **完整 4.1 剩餘項目**：以 PIANOIZE_SOUNDFONT 跑 test_render.py:237、test_video.py:917，與需要 Chrome 的 test_video 846、891（把 skip 轉 pass）。這屬產品測試流程，本輪依授權未執行。
10. FluidSynth `--version` 耗時約 10 秒的原因未查，是否追查（可能是音訊驅動探測）？
