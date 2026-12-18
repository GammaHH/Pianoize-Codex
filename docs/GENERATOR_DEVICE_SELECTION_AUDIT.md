# Tsumugi Generator Device Selection Audit

日期：2026-12-18。純靜態審查（`git show`／`git grep`），未執行、未 import 上游程式，未裝套件，未下載權重。證據：`work/device-audit-20261218-225406/`；上游 clone：`work/research/tsumugi-piano-cover/`（`--no-checkout --filter=blob:none`，無工作樹檔案，皆 git 忽略）。

**結論：**上游 `piano_cover.generate` 的裝置是硬編碼的「有 CUDA 就用 CUDA，否則 CPU」，沒有 `--device` 參數、沒有 MPS。pianoize 不傳 device，也沒有任何程式阻擋 CUDA。所以 Windows generator 現在跑 CPU，**唯一原因是 pianoize 為 generator 環境裝了 CPU build 的 torch**；若只改相依供應，generator 會自動走 CUDA，不需改 adapter。這是靜態推論，不等於 CUDA 推論驗收通過。

## 1. 上游來源

| 項目 | 值 | 狀態 |
|---|---|---|
| URL | `https://github.com/anime-song/tsumugi-piano-cover`（`tsumugi.py:26`；clone 的 `origin` 相同） | VERIFIED |
| pin | `36f50c1d76ac36b11c7c9de701d231649ba17680`（`tsumugi.py:27`；`git show -s` 解析相符），2026-10-21 23:14 +0900，`Merge branch 'feat/style-vector'` | VERIFIED |
| 授權 | 程式碼 MIT（`LICENSE`）；權重 CC BY-NC 4.0（decisions.md，另案） | VERIFIED |
| LFS／submodule | 該 commit 無 `.gitattributes`、無 `.gitmodules`；未取得任何 LFS 物件 | VERIFIED |
| 安全 | clone 設 `core.hooksPath=NUL`、`GIT_LFS_SKIP_SMUDGE=1`、`--no-recurse-submodules`；未 checkout，故沒有任何上游檔案落地可被執行 | VERIFIED |

操作註記：我第一個 `git rev-parse 36f50c1^{commit}` 被 PowerShell 的 `^{}` 語法弄壞（輸出亂碼），之後改用 `git log -1` 與 `git show -s` 取得完整 SHA；SHA 以後者為準。

## 2. 呼叫鏈（VERIFIED，讀碼）

pianoize `tsumugi.py:621-636` `generate()`：以 cover venv 的 python 執行
`python -m piano_cover.generate --checkpoint <weights> --source <source.mid> --seed 0 --out-dir <dir>`，cwd 為 cover clone，環境變數 `os.environ` 原樣傳入。

上游 `piano_cover/generate.py`（commit 36f50c1）：

| 步驟 | 位置 |
|---|---|
| CLI 參數（共 22 個，**無 `--device`**） | `main()` 316–356 |
| `torch.manual_seed` | 359–360 |
| **裝置選擇** | 361：`torch.device("cuda" if torch.cuda.is_available() else "cpu")` |
| 載入模型 | 362：`load_cover(args.checkpoint, planner=..., device=device)` → `piano_cover/hub.py:54-79`（`torch.load(..., map_location="cpu", mmap=True)`，再 `model.to(device).eval()`）或 `load_pretrained_cover`（hub.py:31-50，同樣 `.to(device).eval()`） |
| 準備來源 | 380：`prepare_source(...)` |
| 推論 | 381 → `generate_covers()`（205–282）→ `model.decoder.generate(...)` 於 `no_grad` + 條件式 `autocast`（259–273） |
| 輸出 | 383–398：寫 `<source>_ch0_0.mid`（pianoize 預期此檔名） |

`analyze_audio()`（285–313，SheetSage 與音訊特徵）只在給 `--audio` 時執行；pianoize 沒給（V1 權重只需 MIDI，README 第 19 行）。

## 3. Device selection 行為

| 檢查項 | 結果 | 位置 |
|---|---|---|
| `torch.cuda.is_available()` 自動選擇 | 有 | generate.py:361；engine.py:216；rollout.py:258 |
| 手動指定 device | `piano_cover.generate` **無**；`cover_studio`（`--device`，README:72）與 `rollout`（`--device`，rollout.py:250）才有 | README:72、engine.py:215-217 |
| `model.to(device)` | 有 | hub.py:50、79 |
| 輸入張量 `.to(device)` | 有，裝置取自模型參數 | generate.py:217、242–257 |
| `map_location` | 一律 `"cpu"` 再搬移 | hub.py:59、78；generate.py:370 |
| MPS | **不存在**（generator 路徑沒有任何 mps 分支） | 全檔 grep 無 |
| CPU fallback | 隱性：無 CUDA 即 CPU，不報錯 | generate.py:361 |
| 硬編碼 | 預設為 `"cpu"` 的只有函式簽名的預設值（hub.py:36、86） | — |
| 以環境隱藏 GPU | 可用 `CUDA_VISIBLE_DEVICES=` 強制 CPU（PyTorch 行為；pianoize 傳遞完整 `os.environ`，tsumugi.py:632） | INFERRED（標準行為，未實測） |

CPU 為受支援路徑而非意外：`piano_ar/model.py:225-226` 明確為 CPU 的 SDPA 遮罩改形狀；`:874` 只在 cuda 時啟用 CUDA Graph；README:32「CPU is supported but significantly slower」。

## 4. CUDA / CPU / MPS 支援分析

- **CUDA：**支援，且為上游預設與建議（README:32 建議 NVIDIA GPU；requirements.txt:1-2 為 `--extra-index-url …/cu130` 與 `torch==2.13.0+cu130`）。
- **CPU：**支援，較慢，無額外程式需求。
- **MPS：**generator 無支援（tsumugi 本身有，preparing.md:202 已記載「generator 用 CUDA，否則 CPU」，與此一致）。
- **上游自己的 torch 來源：**requirements.txt 釘 `+cu130`；cover repo 的 `pyproject.toml` `dependencies = []`、`uv.lock` 無 torch 條目。因此「CPU 版 torch」是 pianoize 為相容 macOS 而做的選擇（decisions.md 第 75 行），不是上游的設計。
- Blackwell／sm_120 與 Windows 的實際行為：UNKNOWN（未執行）。

## 5. VRAM 相關設計（只列事實；**不宣稱 6 GB 足夠**）

| 項目 | 觀察 | 狀態 |
|---|---|---|
| 精度 | 僅在 CUDA 且支援原生 bf16 時開 `autocast(bf16)`；否則 fp32（generate.py:258-260，註解說 T4 這類無 bf16 的 GPU 走 fp32）。RTX 4050（Ada）預期支援 bf16。 | VERIFIED（碼）；本機是否判定支援 INFERRED |
| 權重存放精度 | 未見 `.half()`／轉 fp16；權重 dtype 取決於 safetensors 檔 | UNKNOWN（未下載權重） |
| `no_grad` | 有（generate.py:260） | VERIFIED |
| 批次 | `num_samples` 預設 1（generate.py:334）；pianoize 不改 | VERIFIED |
| 分段 | 以「patch」（小節）自回歸生成，`context_patches` 限制上下文（generate.py:234） | VERIFIED |
| KV cache | 固定長度 `[N,H,L,head_dim]`，為 CUDA Graph 預先配置（piano_ar/model.py:213-228、856-865）；來源 cross-attention 行數補齊到上限（piano_cover/model.py:489） | VERIFIED（結構）；實際位元組 UNKNOWN |
| CFG | 使用 `cfg_scale`／`condition_cfg_scale`（generate.py:232-233）；rollout 路徑把批次複製兩倍（rollout.py:133），generate 路徑是否同樣加倍 | UNKNOWN（未追到 `decoder.generate` 內部） |
| CUDA Graph | 只在 CUDA；會多占用記憶體 | VERIFIED（用法）；量 UNKNOWN |
| `torch.compile` | `compile_blocks`（piano_ar/model.py:583-594）存在，但 `generate.py` 沒有呼叫（grep 無 compile）；是否在 `decoder.generate` 內部觸發 | INFERRED（generate 入口不呼叫） |
| 卸載／量化 | 無 offloading、無量化；`empty_cache` 只在 `analyze_audio` 末（generate.py:311-312） | VERIFIED |
| 上游對 VRAM 的線索 | engine.py:13、272-282、644 表示 VRAM 吃緊時會卸載模型；README 無 VRAM 數字 | VERIFIED（碼），容量 UNKNOWN |
| 模型大小／參數量 | 未下載 `config.json`／`model.safetensors` | UNKNOWN |

## 6. Pianoize 整合影響

| 問題 | 答案 | 狀態 |
|---|---|---|
| 是否允許傳 device | **否**。上游 CLI 無此參數；pianoize 也沒傳（tsumugi.py:626-631） | VERIFIED |
| 是否覆蓋上游預設裝置 | 否 | VERIFIED |
| 是否有 CUDA 被阻斷處 | 沒有。阻斷點只有 venv 內的 torch 是 `+cpu`（Generator Runtime Validation 實測） | VERIFIED |
| 是否僅需調整相依供應 | 就 generator 路徑而言是（INFERRED）：給 cover venv 一個 CUDA build 的 torch，`torch.cuda.is_available()` 為真，`generate.py:361` 自動選 CUDA | INFERRED（未跑） |
| 是否需改 Adapter／產品介面 | 不需要為「能用 GPU」而改。若要「使用者可選 CPU/CUDA」，需新增安裝選項（見 §7），而非 adapter 傳 device | INFERRED |
| 現有文件 | preparing.md:202 已寫「generator 在 CUDA，否則 CPU」。這句在 Windows 依目前安裝其實恆為 CPU，措辭可能誤導使用者 | VERIFIED（文字）；是否修改需另案授權 |
| FFmpeg／torchcodec | generator 的 5 個套件不含 torchcodec；`generate` 路徑未見音訊解碼（未給 `--audio`） | INFERRED |

## 7. 架構方案比較（唯讀評估，未實作）

| | A. 維持 CPU-only | B. 依平台選 distribution | C. 明確 CPU／CUDA 選項 |
|---|---|---|---|
| 做法 | 現狀：PyPI `torch==2.13.0` | Windows/Linux 走 `+cu130` 索引，macOS 走 PyPI | 預設不變，另提供 `--runtime cuda`（或設定）選 cu130 |
| Windows | 可用，CPU 慢 | 可用，GPU 自動 | 使用者自選；驅動 ≥580（現機 596.49 通過，4.1B 已驗 torch；generator 本身未驗） |
| macOS | 正常 | 不受影響（維持 PyPI） | 不受影響 |
| decisions.md | 無變動 | 需改第 75 行的理由與 torch 來源描述 | 需新增選項與理由；預設仍符合現行 |
| 可重現性 | 高（單一版本、PyPI 雜湊）；其餘套件仍未鎖 | 中：多一個索引，需釘 `+cu130` 且處理索引不可用；Linux 未驗 | 中低：兩條路徑都要維護與測試 |
| 使用者操作 | 無 | 無（自動），但下載量由 0.12 GB 增至約 1.9 GB 且第一次安裝更久 | 一個旗標，需說明；較不易出錯於不需要 GPU 的人 |
| 工程範圍 | 0 | `GENERATOR_PACKAGES` 依平台化、安裝命令加 `--extra-index-url`/`--index`、測試、文件、版本號（minor，因安裝要求改變） | B 的全部，加 CLI／skill 選項、狀態偵測、文件與測試 |
| 風險 | 使用者誤以為會用 GPU | 無驅動的 Windows/Linux 機器會裝一個大型 CUDA wheel 卻跑 CPU；Linux 未驗；可能與「預設 MIT-only／最小下載」的取向衝突（待 CTO 判斷） | 同上但使用者有選擇權 |

以上皆為評估，未量測；B、C 的 Windows 實作需先做 CUDA 版 generator 的實際推論驗收（目前 NOT RUN）。

## 8. 證據索引

- 上游（commit 36f50c1）：`piano_cover/generate.py` 217、242–273、285–313、316–356、361–362、381；`piano_cover/hub.py` 31–50、54–79；`piano_ar/model.py` 213–228、583–594、856–876、954–955；`piano_cover/model.py` 489；`piano_cover/rollout.py` 133、250、258；`cover_studio/engine.py` 13、215–217、272–282、644；`README.md` 19、32、72、83；`requirements.txt` 1–2；`pyproject.toml`（`dependencies = []`）。
- pianoize：`src/pianoize/tsumugi.py` 26–28、94、366–381、621–636；`docs/preparing.md` 202；`docs/decisions.md` 75。
- 本輪證據檔：`HEAD.txt`、`GIT_STATUS.*`、`origin.txt`、`pin.txt`、`evidence-hashes.txt`。

## 9. 分類總表

**VERIFIED：**URL 與 pin；無 LFS／submodule；generator CLI 無 device 參數；裝置為 CUDA 否則 CPU；無 MPS；`.to(device)`、`map_location="cpu"`；`no_grad`、條件式 bf16 autocast；CUDA Graph 只在 CUDA；pianoize 不傳 device 也不阻擋 CUDA；上游 requirements 釘 `+cu130`。
**INFERRED：**只換相依供應即可讓 generator 使用 CUDA；`CUDA_VISIBLE_DEVICES` 可強制 CPU；`generate` 入口不觸發 `torch.compile`；本機 4050 會啟用 bf16；方案 A/B/C 的工程範圍。
**UNKNOWN：**權重大小與 dtype、實際 VRAM 峰值與 6 GB 是否足夠；CFG 在 generate 路徑是否使批次加倍；CUDA 版 generator 的實際推論行為與速度；CPU 推論時間與 RAM；RTX 5060 Ti／sm_120；macOS 以外的 Linux 行為。

## 10. CTO 建議決策

1. 確認方向：我建議**先不改 torch 來源**（維持方案 A 作為預設），並先做一輪經授權的實證，再決定 B 或 C。
2. 授權下一輪驗證（二選一或依序）：(a) 下載最小的 `piano_cover` 權重（`config.json`＋`model.safetensors`，CC BY-NC 4.0，需顯示條款，裝入使用者快取），在**獨立 venv**用 cu130 torch 對一首短曲的 MIDI 跑 `--seconds 20` 的生成，量 VRAM 峰值與耗時；(b) 同樣短曲用現有 CPU venv 跑一次，量 CPU 時間與 RAM，作為基線。
3. 是否要修正 preparing.md:202 的措辭（說明 Windows 預設 generator 為 CPU build），需授權文件修改並觸發版本號規則。
4. 若採方案 B／C，需另案：產品碼與 decisions.md 修改範圍、版本號、跨平台測試。
5. 新設備（RTX 5060 Ti）重跑的時機與接入方式，仍待決。

## 11. Git 工作樹

HEAD `c54a0d4`；本輪前後 `git status` 相同，除本報告新增。`git diff --check` 見回報。不 commit、不 push、不 merge。

```
 M docs/PHASE_3_HANDOFF.md
 M docs/REGRESSION_REPORT.md
?? docs/GENERATOR_DEVICE_SELECTION_AUDIT.md
?? docs/GENERATOR_RUNTIME_VALIDATION_REPORT.md
?? docs/PHASE_3_CLOSURE.md
?? docs/PHASE_4_0_PREFLIGHT_REPORT.md
?? docs/PHASE_4_1A_TOOLCHAIN_REPORT.md
?? docs/PHASE_4_1B_RUNTIME_REPORT.md
?? docs/PHASE_4_EXECUTION_PLAN.md
?? docs/PHASE_4_PREFLIGHT_ASSESSMENT.md
```

回滾：刪除 `work/research/tsumugi-piano-cover` 即可；證據目錄保留。
