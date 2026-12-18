# Generator Minimal Inference & VRAM Feasibility 報告

日期：2026-12-19。範圍：RTX 4050 Laptop 上，同一份約 20 秒輸入、同一權重與上游 commit，CPU 與 CUDA 各跑一次最小生成。證據：`work/generator-inference-20261219-000619/`（`evidence-hashes.txt` 含全部檔案 SHA256；git 忽略）。

**結論：**CUDA 與 CPU 都成功完成並輸出可解析的 MIDI。CUDA 版 torch 載入模型到 GPU，生成階段約快 2.5 倍，端到端約快 1.5 倍；本次 20 秒最小生成的 CUDA peak allocated 746 MiB、reserved 790 MiB，6 GB VRAM 足以完成**這個**最小案例。這**不**代表整首歌或更長的生成一定也夠，也不代表輸出品質相同或較好。

## 1. 模型來源、授權、雜湊

| 項目 | 值 |
|---|---|
| 來源 | `https://huggingface.co/anime-song/tsumugi-piano-cover`，revision `12c81996ec0c7c5cb77d9d8c0a2a25234a7620fe`（即 `tsumugi.py:29` 的 `WEIGHTS_REVISION`；HF API 回報該 revision 的 `sha` 相同，`gated=False`）。`main` 已前進到 `d63e8810…`，本次**沒有**使用 `main`。 |
| 與上游 commit 對應 | 產品同時釘 `COVER_COMMIT=36f50c1…`（程式）與此 revision（權重）；本次兩者皆照此使用（`tsumugi.py:27-29`） |
| 授權 | 權重 **CC BY-NC 4.0**（模型卡 license 欄 `cc-by-nc-4.0`；https://creativecommons.org/licenses/by-nc/4.0/）：需標示來源（anime-song）、僅限非商業使用。程式碼 MIT。條款也在 `tsumugi.py:96-100` 的 `TERMS`。你在上一輪回覆中授權下載時，我的提問已明列「CC BY-NC 4.0」，我將其視為對條款的確認；若不是，請告知，權重在 `work/models/`，可立即刪除。 |
| 下載的檔案 | 只取 `piano_cover/model.safetensors`、`piano_cover/config.json`、`README.md`；**未**下載 `piano_ar/*`（本測試不需要）與其他模型 |
| 位置 | `work/models/tsumugi-piano-cover/`（隔離於 work，未動使用者的 `~/.cache`；`HF_HOME` 指到 `work/hf-home`，且 `HF_HUB_OFFLINE=1`） |

| 檔案 | 大小（B） | SHA-256 | 驗證 |
|---|---|---|---|
| `piano_cover/model.safetensors` | 509,006,940（485.4 MiB） | `c3644e84787bba8bd4a2aac94d764a2943cfaa71f5b7a3c03ba2f96f26bf7d56` | 與 HF LFS oid 相符 VERIFIED |
| `piano_cover/config.json` | 1,024 | `bce83e6561f814201f618b593c3321a150f0cddc1140d9241edce82eb4b7b525` | 自算（HF 對非 LFS 檔不給 SHA-256） |
| `README.md` | 5,909 | `e89909f6e983acec55b800518acab1b0a1169c0ac780991862bee365feb25a20` | 自算 |

模型：127,240,343 參數，fp32 權重（`weights_dtype=torch.float32`），`model_type=piano_cover`，`source_dim=0`（V1，只需 MIDI，不需音訊／SheetSage）。

## 2. CPU / CUDA 環境差異

兩個全新的 venv（Python 3.12.10，不動 4.1B 的 `venv-torch`、也不動 `venv-generator`）；27 個非 torch 套件由同一份 pin 檔安裝（取自 Generator Runtime Validation 的 dry-run 解析，numpy 2.5.5、symusic 0.6.0、safetensors 0.8.0、huggingface-hub 2.8.0 等；`common-pins.txt`）。`freeze-cpu.txt` 與 `freeze-cuda.txt` 的**唯一差異**只有 torch。

| | CPU | CUDA |
|---|---|---|
| venv | `work/toolchain/venv-gen-cpu`（564 MB） | `work/toolchain/venv-gen-cuda`（2,853 MB） |
| torch | `2.13.0+cpu`（PyPI，`cuda=None`） | `2.13.0+cu130`（4.1B 已驗雜湊的本地 wheel，`cuda=13.0`） |
| 實際裝置 | `cpu` | `cuda:0`，NVIDIA GeForce RTX 4050 Laptop，bf16（無模擬）支援 |

上游：以 `git archive 36f50c1` 取出 `piano_cover/`、`piano_ar/` 到 `work/research/tsumugi-run/`（未改任何檔，沒有 hooks／LFS／submodule），以 `PYTHONPATH` 載入。

## 3. 測試輸入與生成設定

- 輸入：自製 `input-20s.mid`（SHA256 `B9BA5083…F10D`）：4/4、120 BPM、10 小節＝19.95 秒；4 軌（melody、piano、acoustic_bass、drums），共 230 音，10 個和弦標記，C 大調。軌名採 tsumugi 的樂器名。**這是合成的簡單樣式，不是真實歌曲的 tsumugi 轉錄**，故輸出音樂性不可由此評斷。（修正了我寫的 SMF 產生器的兩個 bug 後才產出，見 §9。）
- 呼叫：與 pianoize `tsumugi.py:626-631` 相同的 `python -m piano_cover.generate`，參數 `--checkpoint <權重目錄> --source … --seed 0 --out-dir …`，其餘為上游預設（`num_samples=1`、`temperature=1.0`、`top_p=0.9`、source_cfg 2.0、channel 0）。以 `harness.py`（我的測量包裝，在 scratchpad，不屬產品或上游）呼叫同一個 `main()`，只對 `load_cover`／`generate_covers` 包計時。
- 各一次，無重複。CUDA timeout 500 s、CPU timeout 540 s，均未觸發。

## 4. 模型載入結果

| | CPU | CUDA |
|---|---|---|
| 載入時間 | 1.12 s | 1.27 s（含 `.to(cuda)`） |
| 模型裝置 | `cpu` | `cuda:0`（VERIFIED，參數 `.device`） |
| 載入後 CUDA allocated / reserved | — | 491.4 / 498.0 MiB（約等於 fp32 權重 485 MiB） |

## 5. CPU / CUDA 推論結果

| | CPU | CUDA |
|---|---|---|
| exit code | 0 | 0 |
| 生成階段（`generate_covers`，含 CUDA 首次暖機與 Graph 擷取） | **6.30 s** | **2.51 s** |
| 行程內總計 | 9.02 s | 5.66 s |
| 端到端牆鐘（含 Python／torch 啟動） | 9.4 s | 6.3 s |
| 輸出 | 77 events、10 patches（20 s） | 160 events、10 patches（20 s） |
| stderr | 空 | 空 |
| 錯誤／OOM／TIMEOUT | 無 | 無 |

CUDA 運算確實在 GPU 上：模型參數在 `cuda:0`、CUDA 配置有成長（allocated peak 746 MiB）、`generate.py:361` 於 `is_available()` 為真時選 CUDA，並無偷偷切換 CPU。

## 6. 耗時比較（單次、本機）

| 指標 | CPU | CUDA | 倍率（CPU/CUDA） |
|---|---|---|---|
| 生成階段 | 6.30 s | 2.51 s | **2.5×** |
| 行程內總計 | 9.02 s | 5.66 s | 1.6× |
| 牆鐘 | 9.4 s | 6.3 s | 1.5× |

限制：只有一次量測，沒有 variance；CUDA 的生成時間含首次 kernel 載入與 CUDA Graph 擷取，長曲目會把這個固定成本攤薄，CPU 則是隨長度近似線性放大，所以長曲目的倍率可能更大。這都是推論，未測。CPU 為 i7-13620H。UNKNOWN：重複量測的離散度、較長曲目的倍率。

## 7. RAM / VRAM 峰值

| 項目 | CPU | CUDA | 類別 |
|---|---|---|---|
| 行程 peak working set | 1,173 MiB | 1,583 MiB | 實測（Windows `PeakWorkingSetSize`） |
| 行程 peak pagefile（commit） | 2,211 MiB | 3,461 MiB | 實測 |
| CUDA peak allocated | — | 745.7 MiB | 工具報告（torch） |
| CUDA peak reserved | — | 790.0 MiB | 工具報告（torch） |
| 裝置整體 VRAM 使用（`mem_get_info` 每 200 ms 取樣）起點 → 峰值 | — | 1,060.5 → 1,898.5 MiB（total 6,140.5） | 實測（取樣，可能漏掉短暫峰值） |
| `nvidia-smi` 整體已用／空閒（前後） | 3,104 / 2,817 MiB → 3,073 / 2,848 MiB（CPU 測試前後，GPU 未被用） | 3,093 / 2,828 MiB → 3,092 / 2,829 MiB | 實測（但見下） |
| 本行程可測量占用 | — | 峰值約 +838 MiB（1,060.5 → 1,898.5） | 實測（取樣）；對應 reserved 790 MiB 加 CUDA context |

GPU VRAM 的區分與已知矛盾：
- **測試前既有占用：**`nvidia-smi` 顯示約 3.1 GB 已用，是桌面應用（Edge WebView、Steam、Discord 等 40 個行程）所占，不是本測試；因此該機器對本測試實際可用的 VRAM 只剩約 2.8 GB。
- `nvidia-smi` 的「已用」（≈3.1 GB）與 torch `mem_get_info` 的起點（≈1.06 GB）**不一致**，原因未查明（可能是兩者對 WDDM 共享記憶體與專用記憶體的計法不同）。我把兩者都列出，不推測哪個才是「真值」；每行程 VRAM 在 Windows WDDM 下 `nvidia-smi` 回報 N/A，無法歸因。UNKNOWN。
- 結束後 nvidia-smi 回到基準，沒有洩漏。

## 8. 輸出有效性驗證（`output-validation.json`）

| | 輸入 | CUDA 輸出 | CPU 輸出 |
|---|---|---|---|
| 可由 symusic 解析 | ✓ | ✓ | ✓ |
| 軌數 | 4 | 1（`Piano`） | 1（`Piano`） |
| 音數 | 230 | 141 | 75 |
| 音高範圍 | 36–76 | 41–88 | 45–88（皆在鋼琴範圍 21–108 內） |
| 力度 | 60–100 | 62–102 | 46–98 |
| 最後結束 | 19.95 s | 21.11 s | 21.61 s |
| 和弦標記 | 10 | 10 | 10 |
| 每 2 s 的音數 | 23×10 | 16,12,13,14,14,15,14,14,14,15 | 14,7,7,7,6,7,7,8,5,7 |

- 兩邊都是結構有效的鋼琴 MIDI，長度與輸入吻合，沒有空輸出、沒有越界音。（VERIFIED）
- **CPU 與 CUDA 在相同 seed 下輸出不同**（77 vs 160 events；音數 75 vs 141）。這是預期的：CPU 與 CUDA 的亂數生成器不同，且 CUDA 用 bf16 autocast、CPU 用 fp32，取樣會分叉（INFERRED：機制；兩者差異大小是否有音樂意義，UNKNOWN）。CPU 輸出明顯較稀疏。
- 我沒有聽或評分輸出，輸入是合成的，所以**無法評論品質**；一次一組的比較也不足以說誰「較好」。UNKNOWN。
- 每條路徑自身的可重現性（同環境重跑是否位元組相同）：未測，UNKNOWN。

## 9. OOM、TIMEOUT 與其他異常

- OOM：無。TIMEOUT：無。
- 我的工具錯誤：MIDI 產生器初稿在事件裡重複寫了 delta time（symusic 報 running status 錯），且一次編輯又寫入了字面的 `\n`；均已修正，修正後的輸入才是本報告用的。只影響我的測試輸入，不屬上游或產品。
- 沒有 CUDA 警告、沒有 stderr 輸出。

## 10. RTX 4050（6 GB）可行性判定

| 判定 | 內容 | 狀態 |
|---|---|---|
| 模型能載入 GPU | 是（fp32 約 0.49 GB） | VERIFIED |
| 6 GB 能完成「本次最小生成」 | 是；peak allocated 746 MiB／reserved 790 MiB；裝置整體取樣峰值約 1.9 GB | VERIFIED（僅限 20 s、10 patch、batch 1） |
| 能完成整首歌 | 未測。KV cache 為固定長度配置、上下文有 `context_patches=128` 上限（config），可能使記憶體隨長度有界，但未驗證；CFG 是否在 generate 路徑加倍批次亦未追蹤 | UNKNOWN |
| 桌面占用的影響 | 該機實際可用 VRAM 只約 2.8 GB（其他程式占 ~3.1 GB）；本最小案例遠低於此，長曲目就未必 | VERIFIED（占用）；長曲目 UNKNOWN |
| 在 Windows 上 CUDA 比 CPU 快 | 本案例是，約 2.5× 生成、1.5× 端到端 | VERIFIED（單次、小樣本） |
| 值得採用平台專屬 CUDA 策略 | 有支持證據，但規模小：安裝 +2.3 GB（venv 564 → 2,853 MB）換來這個機器上的 1.5–2.5× | INFERRED，需 CTO 權衡 |

## 11. 後續 Runtime 架構建議

1. 這份結果支持「CUDA 可行、且 pianoize 已經不阻擋」，因此方案 B／C（見 `GENERATOR_DEVICE_SELECTION_AUDIT.md` §7）在技術上可行；但**不建議此刻就改**，因為只有一次、20 秒、合成輸入的證據。
2. 若要決策，建議再授權一輪：用**真實歌曲**的 tsumugi `source.mid`（約 3–4 分鐘）在 CPU 與 CUDA 各跑一次，並重複量測 2–3 次，記錄長曲目的 VRAM 峰值、牆鐘與輸出聽感；同時在桌面應用較少時重量，以區分 VRAM 基準。
3. 若採 C（明確選項），預設可維持 CPU，使用者以旗標選 CUDA，這與你的 decisions.md 第 75 行相容；若採 B，需處理無 NVIDIA 驅動的 Windows 機器會多下載約 1.8 GB。
4. 新設備（RTX 5060 Ti，16 GB）重跑本測試仍待授權；sm_120 的實際推論未驗。
5. 文件：`docs/preparing.md:202`「generator 用 CUDA，否則 CPU」在 Windows 預設安裝下不準確，建議另案修正（觸發版本號規則）。

## 12. 分類總表

**VERIFIED：**權重雜湊與授權；兩個 venv 只差 torch；CPU 與 CUDA 皆完成、exit 0；CUDA 版模型在 `cuda:0`；peak allocated 746 MiB／reserved 790 MiB；兩輸出可解析且範圍有效；CPU/CUDA 輸出在相同 seed 下不同；生成階段 2.5×、牆鐘 1.5×（單次）。
**INFERRED：**輸出差異來自 RNG 與 bf16；長曲目倍率可能更大；CUDA 策略的收益大小。
**UNKNOWN：**長曲目／整首歌的 VRAM 與耗時；CFG 是否加倍批次；重複量測離散度；每路徑可重現性；輸出音樂品質；`nvidia-smi` 與 `mem_get_info` 的差異原因；RTX 5060 Ti。

## 13. Git 工作樹與隔離

HEAD `c54a0d4`；本輪前後 `git status` 相同，僅新增本報告。未改產品碼、上游、decisions.md；PATH（使用者／機器層）不含 toolchain；未用 setx；4.1B venv 事後仍為 `2.13.0+cu130`；`~/.cache/huggingface` 未被寫入。

新增的磁碟占用：模型 485 MiB、`venv-gen-cpu` 564 MB、`venv-gen-cuda` 2,853 MB、uv 快取增至 3,285 MB；D 槽空閒 41.2 → 37.9 GB。

回滾：刪除 `work/models/`、`work/hf-home/`、`work/research/tsumugi-run/`、`work/toolchain/venv-gen-cpu`、`venv-gen-cuda`；證據目錄保留。

```
 M docs/PHASE_3_HANDOFF.md
 M docs/REGRESSION_REPORT.md
?? docs/GENERATOR_DEVICE_SELECTION_AUDIT.md
?? docs/GENERATOR_MINIMAL_INFERENCE_REPORT.md
?? docs/GENERATOR_RUNTIME_VALIDATION_REPORT.md
?? docs/PHASE_3_CLOSURE.md
?? docs/PHASE_4_0_PREFLIGHT_REPORT.md
?? docs/PHASE_4_1A_TOOLCHAIN_REPORT.md
?? docs/PHASE_4_1B_RUNTIME_REPORT.md
?? docs/PHASE_4_EXECUTION_PLAN.md
?? docs/PHASE_4_PREFLIGHT_ASSESSMENT.md
```
