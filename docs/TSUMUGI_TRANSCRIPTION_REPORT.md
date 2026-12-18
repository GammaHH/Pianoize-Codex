# Tsumugi 轉錄環境與 MP3 → source.mid 報告

日期：2026-12-19。範圍：建立獨立的 tsumugi 轉錄環境，把使用者指定的 MP3 轉成 `source.mid`，然後停止。未進入 Generator Benchmark。證據：`work/tsumugi-transcribe-20261219-002059/`（git 忽略）；環境：`work/pianoize-home/`。

**結論：**`pianoize setup` 與 `pianoize prepare`（預設，只用 MIT 模型）都以 exit 0 完成，轉錄在 RTX 4050 的 CUDA 上跑完，沒有 OOM，產出有效的 `source.mid`（16 個非空軌、2,449 音、147.05 秒）。但 GPU 剩餘 VRAM 在峰值時只剩 151 MiB，是**僥倖通過**，不是寬裕：同一台機器若桌面程式佔用更多，可能 OOM。

## 1. 測試輸入

| 項目 | 值 |
|---|---|
| 檔案 | `C:\Users\Owner\Music\New Blossoms in a Desolate Land.mp3`（使用者提供；我沒有下載它，也未複製出本機） |
| 大小／SHA-256 | 2,380,570 B／`736F50E8EDBE821C8818F70A2349354EBD71755ABD97BF277E0FF20618DB8BEE` |
| 格式（ffprobe） | MP3，44.1 kHz，2 ch，約 129.5 kbps，**時長 147.05 秒（2 分 27 秒）**，含封面圖 |
| metadata | title `New Blossoms in a Desolate Land`，artist `陈渤林` |
| 授權／來源 | **UNKNOWN**。這是使用者自己的本機檔案；我不知道其著作權狀態，只在本機處理，沒有上傳或散布，輸出也留在 `work/`（git 忽略）。 |

注意：這首只有 2 分 27 秒，**不是**先前 benchmark 設想的 3–4 分鐘；用它做長曲目測試會偏短。

## 2. 環境與模型（來源、授權、版本、雜湊）

隔離方式：`PIANOIZE_HOME=work/pianoize-home`、`HF_HOME=work/pianoize-hf`、`UV_CACHE_DIR=work/toolchain/uv-cache-tsumugi`、`UV_PYTHON_INSTALL_DIR=work/toolchain/uv-python`，皆為行程級環境變數，未用 setx，PATH／registry 未動；`~/.cache/pianoize` 不存在、使用者 HF 快取未被寫入。產品以專用 venv（`work/toolchain/venv-pianoize`，pianoize 0.15.3，非 editable 安裝）執行，產品碼與 `uv.lock`／`pyproject.toml`（雜湊不變）均未改。

| 項目 | 值 | 狀態 |
|---|---|---|
| tsumugi | `https://github.com/anime-song/tsumugi`，commit `f97690a37ee22d6bad0074bd0723cf6587758002`，MIT | VERIFIED（setup 輸出） |
| tsumugi-piano-cover clone | `36f50c1`（供 worker；本輪未跑 generator，未下載其權重） | VERIFIED |
| tsumugi 環境 | `uv sync --locked --extra stem --extra sheetsage`；121 套件，`torch 2.13.0+cu130`，`cuda=13.0`，`is_available()=True` | VERIFIED |
| SheetSage2-Refined 程式碼 | 由 tsumugi lock 以 git 取得（commit `edb9e75…`，MIT/Apache-2.0）；其**權重（CC BY-NC）未下載**，未用 `--sheetsage` | VERIFIED |
| 權重授權 | 本輪只下載 MIT 模型；**沒有** CC BY-NC 權重 | VERIFIED |

tsumugi checkpoints（`anime-song/instrument_agnostic_amt`，MIT；stem splitter 為 `anime-song/stem-splitter`）。setup 已逐檔比對 `tsumugi.py` 所記錄的 SHA-256，我也獨立重算，全數相符：

| 檔案 | 大小（B） | SHA-256 |
|---|---|---|
| `best_instrument_refinement.pth` | 56,225,305 | `75b2846c492fbb7e6e36336c4eb0fa6ac48a9ec8f6de1c6a85f1c57b8e9639b9` |
| `best_model_bass_v2.pth` | 57,169,753 | `807eedb409c77a710357d57c9e47d17821c4518db3b09c78d8dabd205a2b604a` |
| `best_model_drums_v1_5.pth` | 57,150,497 | `65138ad1dd919f33fb0ce56e54c0c23c87deaad6511132d69137cf4901ee9319` |
| `best_model_guitar_v1_5.pth` | 57,152,017 | `59c8335517d1faf7d735fef29e061181d87b96385f2e9a08332791e2b64affd4` |
| `best_model_other_v1_5.pth` | 57,151,027 | `e836d5b30a29ad2301726aedb9ae348db927fbb4813359cdfb2e304ba3084501` |
| `best_model_vocal_harmony_v1_5.pth` | 57,150,903 | `9f068d21313039810c82ede5f01e30bf8bc25fe2ba42f2cad16f57a2095b5e97` |
| `best_model.pth` | 56,066,197 | `ef752daf323314b9c36d8f7a41089661734627d3437aefbee211e7d130c3c80d` |
| `best_velocity_model.pth` | 54,996,249 | `df8b0877c8b71cb5c3c224d69d386d67520417ecbc03728f02a2951abc4d2ae1` |
| `best_beat_chord_key.pth` | 86,913,355 | `7a7e138d65bc574dfaa76a8c9a80b59ce867ce9b7fbba0fb4959728a1bdad105` |
| `stem_splitter.pt` | 350,028,380 | `46e65bdd7cc404580b63676cfbb15049dc31aa4cb69e7cb7f3ddd6d414cfd8d7` |

FFmpeg：沿用 4.1A 的 9.1 shared（SHA-256 `6bc6f09c…08d7`），只在 `prepare` 行程的 PATH 前置（process-scoped，與 4.1B 相同做法）；產品碼本身沒有加入此路徑的邏輯（見 §8）。

## 3. 磁碟使用量

| 項目 | 大小 |
|---|---|
| `work/pianoize-home` 合計 | 約 4,164 MB（含 tsumugi `.venv` 3,309 MB、checkpoints 849 MB） |
| `work/toolchain/uv-cache-tsumugi` | 3,356 MB |
| `work/toolchain/venv-pianoize` | 小（17 個套件，數十 MB） |
| 輸出 `song/`（含 song.wav 25.9 MB） | 約 28 MB |
| D 槽空閒 | 37.8 → 33.4 GB（實測，含 uv 快取） |

## 4. 耗時（單次，實測）

| 階段 | 耗時 |
|---|---|
| `setup` 第一次（失敗，見 §7） | 171 s |
| `setup` 第二次（快取已熱） | 92 s |
| `prepare` 總計（exit 0） | **236 s**（00:30:18–00:34:14） |
| ├ tsumugi 轉錄（CUDA） | **132 s**（147 s 曲長的 0.90 倍） |
| ├ stem 分離＋量測 | 100 s |
| └ 其餘（解碼、grid、melody） | 約數秒（由差額推得，INFERRED） |

冷啟動的下載時間未獨立量化（首次 setup 因我的錯誤失敗，下載分散在兩次）。

## 5. RAM / VRAM

取樣器：每 0.7 秒讀 `nvidia-smi` 與系統空閒 RAM，共 181 筆，覆蓋 252.7 秒（`resources.csv`）。

| 項目 | 數值 | 類別 |
|---|---|---|
| GPU VRAM 總量 | 6,141 MiB | 實測 |
| 執行前整體已用 | 3,113–3,164 MiB（桌面程式；此值隨時間在 1.7–3.2 GB 浮動） | 實測 |
| **整體已用峰值** | **5,770 MiB（t=113 s，轉錄末段），此時空閒僅 151 MiB** | 實測（`nvidia-smi`，裝置整體） |
| 峰值減基準（粗估本流程占用） | 約 2.6 GB（5,770 − 3,113） | 估算；基準浮動，不可當精確值 |
| 轉錄結束後 | 降至約 1.8 GB，stem 階段再升到約 4.1 GB | 實測 |
| 系統 RAM | 空閒由 12,527 MiB 降到最低 7,853 MiB（t=113 s），即**系統層**多用約 4.7 GB | 實測（系統層） |
| 本行程 peak RAM／CUDA allocated／reserved | **UNKNOWN**：取樣器對行程的路徑過濾失效（只讀到 6 MiB），且 tsumugi 在自己的子行程內跑，未量到 torch 的 allocated/reserved | 未取得，不冒充 |

另：tsumugi 的 log 第一行寫「VRAM の上限 4.8GB」，表示它在 6 GB 卡上自己設了 VRAM 上限（機制與是否為 `torch.cuda.set_per_process_memory_fraction` 未追，UNKNOWN）。這可能就是它在 6 GB 設備上能通過的原因；也表示**不能假設不設限時 6 GB 夠用**。

## 6. 裝置、OOM 與異常

- 裝置：log 明確 `Loading Separation model on cuda`、`Loading AMT model (…) on cuda`（共 8 個模型），轉錄階段 VERIFIED 在 CUDA。stem 分離與量測階段使用哪個裝置，log 未標示：UNKNOWN（GPU 佔用曾升到 4.1 GB，間接顯示有用 GPU，INFERRED）。
- **CUDA OOM：無**。stderr 與 log 無 OOM／Traceback。**Timeout：無**。**Exit code：** setup 0、prepare 0。
- 警告：torch inductor 的 `Not enough SMs to use max_autotune_gemm mode`（RTX 4050 的 SM 數少，只是不使用 autotune 模式，無害）。triton-windows 與 torch.compile 在此機器上可用。
- 沒有發生非預期的模型下載：setup 只取了 10 個 tsumugi checkpoint；沒有 SheetSage2 權重、沒有 piano-cover 權重。

## 7. 我的錯誤（已更正，供審查）

1. **setup 第一次失敗：**我為了讓 `uv run` 用專用 venv 而設了 `UV_PROJECT_ENVIRONMENT`，這個變數被 `pianoize setup` 內部呼叫的 `uv sync`（在 tsumugi clone 內）繼承，uv 因此想把 tsumugi 的相依裝進我的 pianoize venv，在要替換正在執行的 `pianoize.exe` 時因檔案被占用而失敗（`os error 32`）。影響範圍只限我自己建立的 `venv-pianoize`；tsumugi `.venv` 當時尚未建立。處置：刪除該 venv（我自己本輪建立的），改以 `uv venv` + `uv pip install` 重建，並確保 `UV_PROJECT_ENVIRONMENT` 不再設定；重跑 setup 成功。失敗紀錄保留在 `setup-attempt1-failed.log`。
2. 取樣器的行程過濾條件失效（見 §5），所以沒有行程層級 RAM 峰值。

## 8. source.mid 有效性

| 檔案 | SHA-256 |
|---|---|
| `source.mid`（17,376 B） | `C229E06D284BFB36F1620CD69718A1ECB451646671BE42E6331CFDDFCCDDF2EB` |
| `transcription.mid`（17,393 B） | `197C923DCA367CEF798A34892ACA3B4B36AD71EC6E566F018B1D019D44E3FF3E` |
| `melody.mid`（448 B） | `8133CD0FE4F1510E47E93E5E2CEFB7BF8FAA28903B3C037A0CDB455C71A35BF9` |
| `stems.npz`（2,063,431 B） | `0E07015DD0DC17044DCC2855DE3AC21AF10EBF10C56054C8F57D395E315A6961` |
| `song.wav`（25,940,012 B） | `DFC2418C096310D12783E8A27CEB1F3CDC833D9F639756F38F237D2DE1D46F65` |

`source.mid`（以 symusic 讀取）：SMF format 1、480 tpq、**共 19 軌**（含 3 個非音符軌：Predicted Tempo Map、Predicted Chords、無名軌；**16 軌有音符**）、**2,449 音**、結束於 147.05 秒、音高 30–99、力度 22–126、1 個速度、1 個拍號、43 個和弦標記、1 個調號；`prepare` 所擬合的拍格為 159.99 BPM（2,124 個 attack 中 85% 落在 23 ms 內）。

各軌音數：ethnic 538、piano 376、drums 329、organ 274、electric_piano 259、electric_guitar_clean 203、chromatic_percussion 188、strings 92、melody 51、vocal_harmony 45、electric_bass 37、timpani 30、slap_bass 12、brass 9、orchestral_woodwind 4、synth_lead 2。`melody.mid`：51 音、58–73、結束於 117.72 秒。

- **有效性 VERIFIED：**可解析、非空、時間與曲長吻合、軌名為 tsumugi 的樂器分類名。這正是 generator 讀取的格式（`piano_cover/source.py`：以軌名對樂器、`is_drum` 判鼓，並讀和弦標記、調號、拍子）。
- **品質 UNKNOWN：**我沒有聽也沒有校對。`ethnic` 538 音為最多的一軌，和這首曲子的樂器是否相符無法判斷；`melody` 只有 51 音（預設不用 SheetSage，用 tsumugi 自己的 melody 追蹤）。**不得由音符數判斷轉錄品質。**

## 9. 其他發現

- **Git 狀態有變動，不是我造成：**執行期間 HEAD 由 `c54a0d4` 變成 `cffbda5`。`git reflog` 顯示：00:29:08 有一個 commit `499dc43`「A4-G02 Electric Dust Washer」（作者 ΓHH / Vill，內容是我先前的各份 docs），隨後被 `Revert` 成 `cffbda5`。兩個 commit 的淨樹差異為 0（`git diff c54a0d4 HEAD` 無檔案），但**這個 revert 同時把工作樹裡我先前產出的 docs 刪掉了**：`GENERATOR_DEVICE_SELECTION_AUDIT.md`、`GENERATOR_MINIMAL_INFERENCE_REPORT.md`、`GENERATOR_RUNTIME_VALIDATION_REPORT.md`、`PHASE_3_CLOSURE.md`、`PHASE_4_0_PREFLIGHT_REPORT.md`、`PHASE_4_1A_TOOLCHAIN_REPORT.md`、`PHASE_4_1B_RUNTIME_REPORT.md`、`PHASE_4_EXECUTION_PLAN.md`、`PHASE_4_PREFLIGHT_ASSESSMENT.md` 已不在磁碟上，`PHASE_3_HANDOFF.md` 與 `REGRESSION_REPORT.md` 的我的改動也被還原。它們仍完整保存在 commit `499dc43`（可用 `git show 499dc43:docs/<檔名>` 取回）。我沒有執行任何 commit，也**沒有自行還原**（本專案規定 Git 操作由使用者決定）；這是你或其他工具的操作，我只記錄。
- 我發現 pianoize 的產品流程在 Windows 沒有把 FFmpeg DLL 路徑設給 tsumugi 的子行程；本輪靠我在 `prepare` 的環境先把 shared FFmpeg 放進 PATH 才通過（此階段 torchcodec 是否真的被呼叫未驗證，UNKNOWN）。這與 4.1A 的發現一致，仍屬待另案處理的產品議題。
- `prepare` 在 log 中的時間預估是針對 Apple silicon，與本機無關。

## 10. 結果摘要與待決策

| 項目 | 狀態 |
|---|---|
| 環境建立 | PASS（第二次；第一次的失敗源於我的設定） |
| 模型雜湊 | PASS（10/10 與紀錄相符） |
| MP3 → source.mid | PASS |
| CUDA OOM | 無；峰值剩餘 VRAM 僅 151 MiB |
| 行程層級 RAM/VRAM | UNKNOWN |
| 轉錄品質 | UNKNOWN |

待 CTO 決策：
1. 是否以這份 `source.mid`（147 秒，偏短）進入 Generator 長曲目 benchmark；若要 3–4 分鐘，需另一首曲子或改用合成長 MIDI。
2. 是否需要補量行程層級 RAM／CUDA 峰值（需重跑 prepare，並改良量測）。
3. 6 GB 卡上的 VRAM 餘量極小，是否要把「tsumugi 的 VRAM 上限 4.8 GB」機制列入調查。
4. 這個 MP3 的授權狀態由你確認；若不能保留其轉錄產物，可刪除 `work/tsumugi-transcribe-*/song/`。
5. 上述 Git 的 commit/revert 是否為你的預期。

## 11. Git 與回滾

HEAD 現為 `cffbda5`（見 §9）；`git diff --check` 通過；未改產品碼、`uv.lock`、`pyproject.toml`、decisions.md。

回滾：刪除 `work/pianoize-home`、`work/pianoize-hf`、`work/toolchain/venv-pianoize`、`uv-cache-tsumugi`、`uv-python`（若有）與 `work/tsumugi-transcribe-*/song/`；全域環境無需還原。
