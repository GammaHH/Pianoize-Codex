# Codex Development Handoff

交接日期：2026-12-19。交接者：Claude Code（接續 Codex 額度用盡後的工作）。接手者：Codex。
目的：讓 Codex 不必重新下載工具與模型、也不必重做既有驗收，就能開始下一階段的大型開發。
**所有本機路徑都在 `D:\Pianoize-Codex\work\`，該目錄被 git 忽略，不在版本庫中**；換機器或換路徑就需要重建（見 §5、§6 的重現指令）。

## 1. Repository 與工作樹

| 項目 | 值 |
|---|---|
| 路徑 | `D:\Pianoize-Codex` |
| Remote | `origin` = `https://github.com/GammaHH/Pianoize-Codex.git`（`499dc43` 與 `cffbda5` 已在 origin；**本輪的 checkpoint commit 未 push**，領先 origin 1 個 commit） |
| Branch | `codex/native-integration`（從 `main` 切出） |
| 版本 | pianoize 0.15.3（`pyproject.toml` 與 `.claude-plugin/plugin.json`） |
| HEAD | 見交接 commit（本文件隨該 commit 提交）。其父為 `cffbda5`（Revert「A4-G02 Electric Dust Washer」），再之前 `499dc43`（使用者的 commit，內含我先前的報告）與 `c54a0d4`（newest data）。 |
| 歷史 | `38d73c1`（上游 0.15.3）→ `5e6517b` Phase 3 Windows／Codex 整合 → `c54a0d4` → `499dc43`／`cffbda5`（commit 與 revert，淨樹相同，但 revert 刪掉了報告）→ 本輪的還原與 checkpoint commit |
| 工作樹 | 本輪 commit 後應為乾淨；`work/`、`.venv/`、`node_modules/` 被忽略 |

**Revert 事件：**`cffbda5` 把 `499dc43` 裡的 11 份 docs 從磁碟刪除。本輪已用 `git checkout 499dc43 -- <檔案>` 逐檔還原，並以 `git hash-object` 驗證與 `499dc43` 逐位元組一致。

## 2. 現有架構與 ROADMAP

- 架構：見 [README.md](../README.md)「Layout」。`src/pianoize/`（Python CLI，編曲引擎）、`viewer/`（純 HTML／ES module，下落音符頁，唯一 npm 依賴 playwright-core）、`skills/`、`agents/`、`arranging/`（Claude Code 技能與規則）、`.agents/skills/pianoize/`（Codex 技能入口）、`docs/`。引擎與 viewer 以 arrangement JSON 銜接（[docs/rendering.md](rendering.md)）。
- 設計決策與授權：[docs/decisions.md](decisions.md)（單一事實來源，「決策變更直接改條目，不另加日期區段」）。
- 規則：[AGENTS.md](../AGENTS.md)、[CLAUDE.md](../CLAUDE.md)。
- **ROADMAP：版本庫裡沒有名為 ROADMAP 或 CHECKPOINT 的檔案。**Phase 編號的事實來源是 [PHASE_4_EXECUTION_PLAN.md](PHASE_4_EXECUTION_PLAN.md)（4.0–4.5）以及各 Phase 報告。`PHASE_2_HANDOFF.md` 提到的 `RECOMMENDED_IMPLEMENTATION_ROADMAP.md`、`ADVERSARIAL_TEST_PLAN.md` 不在本倉庫。Codex 先前的審查日誌在倉庫外：`C:\Users\Owner\Codex-Wakeup\logs\`（如 `PIANOIZE-CLOSURE-20261218-131001.log`）。**請不要自行重編路線。**

## 3. Phase 進度

| Phase | 狀態 | 文件 |
|---|---|---|
| 2 | 完成（Codex）；基準驗證見 [BASELINE_VALIDATION.md](BASELINE_VALIDATION.md)、[PHASE_2_HANDOFF.md](PHASE_2_HANDOFF.md) | — |
| 3 | **CLOSED（PASS）**：Python 998 passed／4 skipped／2 deselected；Viewer 59 pass（2026-12-18 重跑，附完整程序證據） | [PHASE_3_CLOSURE.md](PHASE_3_CLOSURE.md)、[PHASE_3_HANDOFF.md](PHASE_3_HANDOFF.md)、[REGRESSION_REPORT.md](REGRESSION_REPORT.md) |
| 4.0 唯讀預檢 | 完成 | [PHASE_4_PREFLIGHT_ASSESSMENT.md](PHASE_4_PREFLIGHT_ASSESSMENT.md)、[PHASE_4_EXECUTION_PLAN.md](PHASE_4_EXECUTION_PLAN.md)、[PHASE_4_0_PREFLIGHT_REPORT.md](PHASE_4_0_PREFLIGHT_REPORT.md) |
| 4.1A 工具鏈隔離部署 | 完成（CONDITIONAL PASS） | [PHASE_4_1A_TOOLCHAIN_REPORT.md](PHASE_4_1A_TOOLCHAIN_REPORT.md) |
| 4.1B CUDA Runtime 驗證 | 完成（僅 RTX 4050） | [PHASE_4_1B_RUNTIME_REPORT.md](PHASE_4_1B_RUNTIME_REPORT.md) |
| Generator 驗證三輪 | 完成 | [GENERATOR_RUNTIME_VALIDATION_REPORT.md](GENERATOR_RUNTIME_VALIDATION_REPORT.md)、[GENERATOR_DEVICE_SELECTION_AUDIT.md](GENERATOR_DEVICE_SELECTION_AUDIT.md)、[GENERATOR_MINIMAL_INFERENCE_REPORT.md](GENERATOR_MINIMAL_INFERENCE_REPORT.md) |
| Tsumugi 轉錄 | 完成（MP3 → source.mid） | [TSUMUGI_TRANSCRIPTION_REPORT.md](TSUMUGI_TRANSCRIPTION_REPORT.md) |
| Generator 長曲目 benchmark | **未做**（CTO 暫停） | — |
| 新設備（i7-14700／RTX 5060 Ti 16 GB） | **未接入，從未驗證**；sm_120 實跑 UNKNOWN | — |

其他背景文件：[CODEX_COMPATIBILITY_AUDIT.md](CODEX_COMPATIBILITY_AUDIT.md)、[CODEX_INTEGRATION_IMPLEMENTATION.md](CODEX_INTEGRATION_IMPLEMENTATION.md)、[CODEX_RUNTIME_CAPABILITY_PROBE.md](CODEX_RUNTIME_CAPABILITY_PROBE.md)、[ENVIRONMENT_INVENTORY.md](ENVIRONMENT_INVENTORY.md)、[WINDOWS_COMPATIBILITY_REPORT.md](WINDOWS_COMPATIBILITY_REPORT.md)、[SYNTHETIC_MIDI_VALIDATION.md](SYNTHETIC_MIDI_VALIDATION.md)、[ARCHITECTURE_DECISION_RECORD.md](ARCHITECTURE_DECISION_RECORD.md)、[PHASE_3_REVIEW_DISPOSITION.md](PHASE_3_REVIEW_DISPOSITION.md)、`PHASE_3_FAILURE_CLASSIFICATION.csv`。

## 4. 證據索引（皆在 `work/`，git 忽略）

本輪已重新驗證各目錄的雜湊清單（見 §10）。

| 目錄 | 內容 | 對應報告 | 驗證 |
|---|---|---|---|
| `phase3-python-final-20261217-235950/` | Python 回歸（2,710 檔，含 pytest 暫存）、`input-hashes.csv`（140 筆） | Phase 3 | 138/140 相符；**2 筆不符是 `PHASE_3_HANDOFF.md`、`REGRESSION_REPORT.md`，因結案時更新文件而變動，預期** |
| `phase3-python-final-20261217-234947/`、`phase3-final-20261217-234307/`、`phase3-python-retry-20261217-234749/` | 先前失效／失敗的紀錄，**保留，不得刪**（retry 目錄為空，是當時的 INVALID 紀錄） | Phase 3 | 僅存在性 |
| `phase3-viewer-final-20261218-150610/` | Viewer 59 pass 的完整程序證據（HEAD、前後 status、起訖、exit 0） | Phase 3 Closure | evidence 8/8、input 29/29 相符 |
| `phase4-1a-20261218-154331/` | FFmpeg／FluidSynth／SoundFont／npm 的 smoke 與雜湊、負對照 | 4.1A | 檔案存在；清單為 `binary-hashes.txt`、`sf2-hash.txt` |
| `phase4-1b-20261218-222336/` | cu130 torch 的 CUDA 與 TorchCodec 驗證 | 4.1B | 29/29 相符 |
| `generator-runtime-20261218-223008/` | generator 環境的 torch 判定（CPU build） | Generator Runtime | 15/15 相符 |
| `device-audit-20261218-225406/` | 上游靜態審查（`tree.txt`、commit SHA） | Device Audit | 9/9 相符 |
| `generator-inference-20261219-000619/` | 20 秒最小推論 CPU vs CUDA（含輸入、輸出 MIDI、`result-*.json`） | Minimal Inference | 30/30 相符 |
| `tsumugi-transcribe-20261219-002059/` | MP3 轉錄、`song/`、資源取樣 `resources.csv`、setup 失敗紀錄 | Tsumugi Transcription | 27/27 相符 |
| `handoff-regression-20261219-004128/` | 本輪全套 pytest 重跑 | 本文件 §9 | 998 passed／4 skipped／0 failed |

**缺口：**`REGRESSION_REPORT.md` 提到的 `work/p2-20261216-232911/`（Phase 2 原始失敗紀錄）與 `work/phase3-regression.log` **在這台機器上不存在**（我沒有刪除，推測是更早就不在或位於他處）。這些原始紀錄無法再取得；Phase 3 結案證據不依賴它們。`work/phase3-final-regression-20261217-234148.log` 只有 13 位元組，沒有實質內容。

## 5. 路徑總表（Windows，絕對路徑）

### 5.1 Python／uv／專案環境

| 用途 | 路徑／值 |
|---|---|
| 專案 dev venv（跑 `pytest`） | `D:\Pianoize-Codex\.venv\Scripts\python.exe`（Python 3.12.10，pytest 9.1.1，editable 指向 `src\pianoize`） |
| uv | `D:\Pianoize-Codex\work\tools\uv-bootstrap\Scripts\uv.exe`，**0.13.17**（pip 安裝；BASELINE_VALIDATION 記的是 0.13.16，差異原因未查明；刻意不升到 0.14.0） |
| 系統 Python | `C:\Users\Owner\AppData\Local\Programs\Python\Python312\python.exe`（3.12.10） |
| pianoize CLI venv（跑 setup/prepare 用） | `D:\Pianoize-Codex\work\toolchain\venv-pianoize\Scripts\pianoize.exe`（**非 editable** 安裝；改了 `src/` 後需重裝，見 §8-6） |

### 5.2 Runtime 環境（CPU／CUDA）

| 環境 | 路徑 | torch | 備註 |
|---|---|---|---|
| 4.1B CUDA 驗收 | `work\toolchain\venv-torch` | `2.13.0+cu130`，CUDA 13.0，可用 | torchcodec 0.16.0；**勿動**（已驗收基準） |
| generator 原樣（PyPI） | `work\toolchain\venv-generator` | `2.13.0+cpu`，CUDA 不可用 | 只有 torch 單包 |
| 最小推論 CPU | `work\toolchain\venv-gen-cpu` | `2.13.0+cpu` | 含 numpy 2.5.5、symusic 0.6.0、safetensors 0.8.0、huggingface-hub 2.8.0 |
| 最小推論 CUDA | `work\toolchain\venv-gen-cuda` | `2.13.0+cu130` | 與上列只差 torch |
| tsumugi 轉錄 | `work\pianoize-home\tsumugi\.venv` | `2.13.0+cu130`，可用 | 121 套件，由 tsumugi 的 lock 建成 |
| wheel 檔 | `work\toolchain\torch-wheels\`（cu130 torch 1,915,519,202 B、torchcodec）；`work\toolchain\generator-wheel\`（PyPI cpu torch） | | SHA-256 見各報告 |
| uv 快取 | `work\toolchain\uv-cache`、`uv-cache-generator`、`uv-cache-tsumugi`（各約 2.8–3.4 GB） | | 行程級 `UV_CACHE_DIR`，**不是全域快取** |

### 5.3 Tsumugi 與 Generator

| 用途 | 路徑 |
|---|---|
| `PIANOIZE_HOME` | `D:\Pianoize-Codex\work\pianoize-home`（約 4.2 GB） |
| tsumugi clone | `...\pianoize-home\tsumugi`（commit `f97690a37ee22d6bad0074bd0723cf6587758002`，標記 `tsumugi.commit`） |
| tsumugi checkpoints | `...\tsumugi\checkpoints\`、`...\tsumugi\beat_chord_checkpoints\`（9 檔，849 MB 含 stem splitter） |
| stem splitter | `...\pianoize-home\stem-splitter\stem_splitter.pt` |
| tsumugi-piano-cover clone（供 worker） | `...\pianoize-home\tsumugi-piano-cover`（commit `36f50c1d76ac36b11c7c9de701d231649ba17680`） |
| 上游靜態研究 clone（無檔案，只有 git 物件） | `work\research\tsumugi-piano-cover` |
| 上游可執行副本（`git archive` 取出 `piano_cover/`、`piano_ar/`） | `work\research\tsumugi-run` |
| generator 權重 | `work\models\tsumugi-piano-cover\piano_cover\{model.safetensors,config.json}`、`README.md` |
| generator venv 的 `--with-cover`（`pianoize setup --cover`） | **未建立**（`pianoize-home\tsumugi-piano-cover.venv` 不存在；最小推論用的是 `venv-gen-*`） |
| 未下載 | SheetSage2-Refined 權重（CC BY-NC，2.7 GB）、`piano_ar` 權重 |

### 5.4 FFmpeg／FluidSynth／SoundFont

| 工具 | 路徑／版本 |
|---|---|
| FFmpeg 9.1 shared（Gyan full_build-shared，GPL build） | `work\toolchain\ffmpeg-shared\ffmpeg-9.1-full_build-shared\bin`（`ffmpeg.exe`、`ffprobe.exe`，DLL：avcodec-63、avdevice-63、avfilter-12、avformat-63、avutil-61、swresample-7、swscale-10） |
| FluidSynth 2.6.4 | `work\toolchain\fluidsynth\fluidsynth-v2.6.4-win10-x64-cpp11\bin\fluidsynth.exe`（`--version` 約 10 秒，原因未查） |
| SoundFont（Salamander V3+20200602，**簡化版** SF2，1.18 GB） | `work\toolchain\soundfont\SalamanderGrandPiano-SF2-V3+20200602\SalamanderGrandPiano-V3+20200602.sf2`；pianoize 以環境變數 `PIANOIZE_SOUNDFONT` 指定 |
| 下載暫存 | `work\toolchain\downloads\`（358 MB，可重用以核對雜湊） |
| Node／npm | 系統；`viewer/node_modules` 已用 `npm ci --ignore-scripts` 裝好（`package-lock.json` 未改） |

## 6. 模型、版本、雜湊、授權

完整表格與 SHA-256 在 [PHASE_4_1A_TOOLCHAIN_REPORT.md](PHASE_4_1A_TOOLCHAIN_REPORT.md)、[GENERATOR_MINIMAL_INFERENCE_REPORT.md](GENERATOR_MINIMAL_INFERENCE_REPORT.md)、[TSUMUGI_TRANSCRIPTION_REPORT.md](TSUMUGI_TRANSCRIPTION_REPORT.md)；以下是摘要。

| 項目 | 版本／pin | SHA-256（摘要） | 授權 | 狀態 |
|---|---|---|---|---|
| tsumugi 10 個 checkpoint | 見 `src/pianoize/tsumugi.py:41-72` | 10/10 與記錄相符（setup 每次重驗） | MIT | 已安裝 |
| piano-cover 權重 | `anime-song/tsumugi-piano-cover` revision `12c81996ec0c7c5cb77d9d8c0a2a25234a7620fe` | `model.safetensors` = `c3644e84…7d56`（509,006,940 B） | **CC BY-NC 4.0**（需標示 anime-song，非商業；使用者已確認接受） | 只裝 `piano_cover/`，位於 `work/models/` |
| torch cu130 | 2.13.0+cu130，PyTorch 官方索引 | `2efab1e8…303c` | BSD-style | 已安裝 |
| torch PyPI（CPU） | 2.13.0 cp312 win_amd64，122,057,313 B | `024c6cc0…fd9d` | 同上 | 已安裝 |
| FFmpeg 9.1 shared | Gyan 發行 | `6bc6f09c…08d7`（`.7z`） | GPL（獨立安裝工具、以子行程使用，decisions.md 允許） | 已部署 |
| FluidSynth 2.6.4 | 官方 release `win10-x64-cpp11.zip` | `c61d0a5d…2ac4` | LGPL（zip 內無 LICENSE 檔） | 已部署 |
| Salamander SF2 | V3+20200602 | tar.xz `15edb061…e213`；`.sf2` `712D0E68…70B7`（**自算，上游未提供雜湊**） | CC BY 3.0（需署名） | 已部署，**尚未寫入 decisions.md** |

預設只用 MIT 模型；CC BY-NC 權重需「先顯示條款並取得明確選擇」（AGENTS.md）。**SheetSage2-Refined 權重沒有下載。**

## 7. source.mid 與轉錄輸出

- 位置：`D:\Pianoize-Codex\work\tsumugi-transcribe-20261219-002059\song\source.mid`（另有 `transcription.mid`、`melody.mid`、`stems.npz`、`song.wav`、`transcribe.log`、`stems.log`）。
- 來源：使用者提供的 `C:\Users\Owner\Music\New Blossoms in a Desolate Land.mp3`（147.05 秒；**著作權狀態 UNKNOWN**，只在本機處理，不得上傳或提交）。
- 內容：16 個有音符的軌（19 軌含 tempo／chord 軌）、2,449 音、43 個和弦標記、約 160 BPM；`source.mid` SHA-256 `C229E06D…DF2EB`。
- 品質**未人工聽審**，不可據音符數判斷。
- 合成輸入：`work\generator-inference-20261219-000619\input-20s.mid`（20 秒，SYNTHETIC）。

## 8. 已確認的相依與 Windows 整合問題

1. **FFmpeg DLL 路徑：**產品在 Windows 沒有把 shared FFmpeg 的目錄交給 tsumugi／torchcodec 的子行程；缺了會 `Could not load libtorchcodec_core9.dll`（負對照已證實）。目前靠在行程的 `PATH` 前置 §5.4 的 `bin`（process-scoped）。產品碼的 DLL 載入實作**尚未改動**，是待辦。
2. **generator 在 Windows 預設是 CPU torch：**`GENERATOR_PACKAGES` 的 `torch==2.13.0` 走 PyPI（刻意，為 macOS；decisions.md 第 75 行）。上游 `generate.py:361` 自動選 CUDA，pianoize 不阻擋，故只需相依供應即可用 GPU。方案 A/B/C 見 Device Audit §7，**CTO 尚未決定**。
3. **CUDA 與 6 GB VRAM：**20 秒最小生成 CUDA peak allocated 746 MiB，生成階段比 CPU 快約 2.5×、端到端約 1.5×；長曲目 VRAM 未測。tsumugi 轉錄在 6 GB 卡上整體 VRAM 峰值 5,770 MiB，**僅剩 151 MiB**，幾乎 OOM；桌面程式本身常佔 1.7–3.2 GB，且 `nvidia-smi` 與 `torch.mem_get_info` 的數字不一致（原因未明）。
4. **`UV_PROJECT_ENVIRONMENT` 陷阱：**`pianoize setup` 內部會呼叫 `uv sync`（在 tsumugi clone 內）；若外層設了 `UV_PROJECT_ENVIRONMENT`，會被繼承而把 tsumugi 的相依裝進別的 venv（本輪第一次 setup 因此失敗）。呼叫 setup／prepare 時**不要設這個變數**；用 `uv venv` + `uv pip install` 建 CLI 的 venv。
5. **SoundFont 是簡化版：**readme 說明無踏板／琴槌／弦共鳴雜音、無力度追蹤，音色與 decisions.md 描述的原版可能不同；`PIANOIZE_SOUNDFONT` 相依的產品測試（`test_render.py:237`、`test_video.py:846/891/917`）及需要 Chrome 的影片測試**尚未用此 SF2 跑過**。
6. **pianoize CLI 為非 editable 安裝：**`work\toolchain\venv-pianoize` 裝的是當時的快照；若修改 `src/pianoize/`，需 `uv pip install --python work\toolchain\venv-pianoize\Scripts\python.exe --no-config D:\Pianoize-Codex` 重裝，否則 CLI 仍跑舊碼。dev 測試用 `.venv`（editable），不受影響。
7. **TorchCodec／FFmpeg：**0.16.0 + FFmpeg 9.1 Gyan shared 對 WAV/PCM 解碼 PASS；MP3 等其他編碼未直接測，但 `prepare` 的 stem 階段在此組合下通過（torchcodec 是否真被呼叫 UNKNOWN）。
8. **uv 版本差異：**BASELINE_VALIDATION 0.13.16，實際 0.13.17。
9. **新設備 sm_120：**cu130 torch 的 `get_arch_list()` 含 `sm_120`（wheel 內有 Blackwell 目標），但**未在 RTX 5060 Ti 實跑**。
10. 其餘 Windows 限制（Unicode 路徑、cmd.exe 與 PowerShell 差異等）見 [WINDOWS_COMPATIBILITY_REPORT.md](WINDOWS_COMPATIBILITY_REPORT.md)。

## 9. 重現既有測試（PowerShell，在 `D:\Pianoize-Codex`）

本輪已用下列方式驗證：**998 passed、4 skipped、0 failed**（`pyproject.toml` 的 `addopts = -q -m "not tsumugi"` 會讓摘要行不顯示；2 個被標記排除）。證據：`work/handoff-regression-20261219-004128/`。

```powershell
# Python 回歸（約 1 分鐘）
$ev = "work\handoff-regression-$(Get-Date -Format yyyyMMdd-HHmmss)"; New-Item -ItemType Directory $ev | Out-Null
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp "$ev\pytest-temp"
```

```powershell
# Viewer（59 pass；在 viewer/ 以 cmd 呼叫 npm）
cd viewer; cmd.exe /d /s /c "npm test"
```

- 完整含證據保存的手動腳本見 [REGRESSION_REPORT.md](REGRESSION_REPORT.md)。
- `pytest -m tsumugi`（opt-in，需 `pianoize setup` 完成並設好 `PIANOIZE_HOME`）本輪**未跑**。
- tests 預設不跑模型、不下載；`tests/test_skills.py` 會讀 skills 與 docs，所以改 docs 也要跑。
- 轉錄（已做，勿重做）：以 `PIANOIZE_HOME=work\pianoize-home` 執行 `venv-pianoize\Scripts\pianoize.exe prepare <audio> -o <dir>`，並在**行程**的 `PATH` 前置 FFmpeg `bin` 與 uv 所在目錄。

行程級環境（不用 setx、不改系統 PATH；僅限當前 PowerShell）：

```powershell
$env:PIANOIZE_HOME = "D:\Pianoize-Codex\work\pianoize-home"
$env:HF_HOME = "D:\Pianoize-Codex\work\pianoize-hf"
$env:UV_CACHE_DIR = "D:\Pianoize-Codex\work\toolchain\uv-cache-tsumugi"
$env:Path = "D:\Pianoize-Codex\work\toolchain\ffmpeg-shared\ffmpeg-9.1-full_build-shared\bin;D:\Pianoize-Codex\work\tools\uv-bootstrap\Scripts;$env:Path"
$env:PIANOIZE_SOUNDFONT = "D:\Pianoize-Codex\work\toolchain\soundfont\SalamanderGrandPiano-SF2-V3+20200602\SalamanderGrandPiano-V3+20200602.sf2"
```

## 10. 本輪完整性驗證結果

- 還原的 11 份 docs 與 `499dc43` 逐檔 `git hash-object` 相同。
- 各證據目錄的雜湊清單：§4 表中「驗證」欄；僅 `PHASE_3_HANDOFF.md`、`REGRESSION_REPORT.md` 因合法的結案更新而與 Phase 3 當時雜湊不同。
- 全套 pytest 重跑結果與 Phase 3 相同（998／4／0）。Viewer 未改動，未重跑（59 pass 的證據見 `phase3-viewer-final-…`）。
- `git diff --check` 通過；未改任何產品碼、`uv.lock`、`pyproject.toml`、decisions.md。

## 11. 未完成任務與建議優先級

| 優先 | 任務 | 說明 |
|---|---|---|
| P0 | 決定 generator 的 Windows runtime 策略（方案 A/B/C） | 見 Device Audit §7；先以真實長曲目補一輪 CPU/CUDA 實測 |
| P0 | Windows 的 FFmpeg DLL 路徑（產品碼） | 需另案授權；現靠手動 PATH |
| P1 | Generator 長曲目 benchmark（3–4 分鐘，3 次 CPU／3 次 CUDA，含行程級 RAM／VRAM） | 本輪**暫停**；source.mid 只有 147 秒，偏短 |
| P1 | 把 FluidSynth 2.6.4／SoundFont／FFmpeg 的來源、日期、雜湊寫進 decisions.md | 觸發版本號規則（push 時） |
| P1 | 評估簡化版 SF2 vs Upright Piano KW（CC0），需人工聽審 | 並跑 `PIANOIZE_SOUNDFONT` 與 Chrome 相依測試 |
| P2 | 新設備（RTX 5060 Ti）重跑 4.1B／最小推論，驗 sm_120 | 需接入方式 |
| P2 | `docs/preparing.md:202`「generator 用 CUDA，否則 CPU」在 Windows 預設安裝下不準確 | 需授權修改 |
| P2 | 轉錄品質的人工聽審；MP3 的授權確認 | 使用者 |
| P3 | 查 `uv` 0.13.16→0.13.17 差異、FluidSynth `--version` 的 10 秒延遲、`nvidia-smi` 與 `mem_get_info` 的口徑 | 低優先 |

## 12. 禁止破壞的工程邊界

1. **Git：**手動。未經使用者明確授權不得 commit／push／PR／merge／release；不得 force-push、略過 hooks、改信任紀錄。本交接 commit 為本地、已授權，**尚未 push**。`work/` 與 `.venv/` 不得提交。
2. **授權：**無 GPL／AGPL 程式碼進版本庫或依賴（LGPL 與以子行程使用的獨立工具可以）；加入相依、模型、SoundFont 前先查授權，並依 CLAUDE.md 記錄日期與來源；非商用權重只裝到使用者快取（或此處 `work/` 的隔離目錄），顯示條款並取得明確選擇；預設 MIT-only。
3. **CLI 永不呼叫 LLM；**同樣輸入產生位元組相同的輸出；編曲者寫 `work/<song>/` 內的 `notes.md`、`score.txt`，**歌曲決策不進記憶或版本庫**；音訊留在本機，不上傳。
4. 編曲仍須可演奏（`check-arrangement`），或明確為 full 模式；兩種編曲模式與人工聽審／核准流程不得移除。
5. **不要改：**generator 與上游音樂邏輯、Windows DLL 載入實作（除非有授權的專案）、arrangement JSON schema（變更屬 breaking）、viewer 的「無 bundler、唯一 npm 依賴 playwright-core」。
6. **環境：**不修改全域 PATH／registry／系統環境變數、不使用 `setx`；不覆蓋現有工具版本；不擅自清理既有快取、session 或歷史證據；`venv-torch`（4.1B 基準）、各 `evidence` 目錄與 INVALID 紀錄保留不動。
7. **版本規則：**版本號同時在 `pyproject.toml` 與 `.claude-plugin/plugin.json`；push 時若改動了 `README.md`、`CLAUDE.md`、`tests/`、`.github/` 以外的東西就要升版（`docs/` 算）。本輪的 docs 新增在日後 push 時會觸發此規則。
8. **回歸：**改動後跑 `pytest`（文字／docs 變更也要，因 `tests/test_skills.py` 讀 docs），viewer 有改才跑 `npm test`；測試只在綠燈時才可 commit（docs 的 0.15.1 規則）。
9. 磁碟：`work/toolchain` 約 20 GB、D 槽空閒約 33 GB；新增大型環境前先評估空間。
10. **「Never Trust the Model. Trust the Boundary.」**：區分 VERIFIED／INFERRED／UNKNOWN，不以推論當作驗證，不以 wheel 大小判斷 CPU/CUDA。
