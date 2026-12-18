# Generator Runtime Validation 報告

日期：2026-12-18。範圍：只驗證 pianoize generator 的原始相依設定在 Windows 會取得 CPU 或 CUDA 版 PyTorch。證據：`work/generator-runtime-20261218-223008/`（16 檔，`evidence-hashes.txt` 含 SHA256；git 忽略）。

**結論：VERIFIED——依原始設定（`torch==2.13.0`，預設 PyPI 索引），Windows cp312 取得的是 CPU build（`2.13.0+cpu`，`torch.version.cuda=None`，`is_available()=False`）。**這是實測發現，不判定為產品缺陷：decisions.md 明載刻意從 PyPI 取 torch，因為 requirements.txt 的 `+cu130` 沒有 macOS wheel。

## 1. 環境與 manifest 基準

| 項目 | 值 | 狀態 |
|---|---|---|
| Git | HEAD `c54a0d4ac095ab15ee0f1d40f9d1ed67139b027e`，branch `codex/native-integration`；前後工作樹相同 | VERIFIED |
| 宣告位置 | `src/pianoize/tsumugi.py:94`：`GENERATOR_PACKAGES = ("torch==2.13.0", "numpy", "symusic", "safetensors", "huggingface_hub")` | VERIFIED |
| 安裝方式 | `tsumugi.py:377-381`：`uv venv --allow-existing --python 3.12 <venv>`，再 `uv pip install --python <py> *GENERATOR_PACKAGES`，工作目錄為 pianoize home（避免讀到使用者的 pyproject/uv.toml） | VERIFIED（讀碼） |
| 索引設定 | 無 `--index-url`／`--extra-index-url`；本機無 `uv.toml`、無 `UV_*`／`PIP_*` 環境變數，故走預設 PyPI | VERIFIED |
| lockfile | generator 環境沒有 lockfile：只有「釘 torch、其餘不釘」的 `uv pip install`。lock 只用於 tsumugi 本身（`uv sync --locked`，`tsumugi.py:370`），那邊 4.0 記錄為 `torch 2.13.0+cu130` | VERIFIED（讀碼）；tsumugi lock 本機無 checkout，內容 INFERRED 自 4.0 |
| decisions.md | 第 75 行：generator 環境只含 `piano_cover.generate` import 的東西，torch 2.13.0 從 PyPI，因 `+cu130` 無 macOS wheel | VERIFIED |
| Python | 3.12.10（系統，`--python 3.12` 解析結果） | VERIFIED |

未修改 manifest、lockfile、產品碼、decisions.md。

## 2. Wheel 來源與雜湊

| 項目 | 值 |
|---|---|
| 檔名 | `torch-2.13.0-cp312-cp312-win_amd64.whl` |
| 來源 | PyPI（`files.pythonhosted.org`） |
| 大小 | 122,057,313 B（116.4 MiB） |
| SHA-256 | `024c6cc0c1b085f2f91f20a3dc27b0471d021c31ce84b81be3afdc39f791fd9d` |
| 驗證 | PyPI JSON 摘要與我另行下載後自算的值相符（**VERIFIED**）。注意：uv 安裝用的是它自己的下載，我未逐位元組比對 uv 取得的檔，這一點為 INFERRED（同 URL、同版本、uv 自驗）。 |

實際下載量：uv 快取 489 MB（含解壓；依賴 sympy 6 MiB、networkx 2 MiB 等）；另存的 wheel 檔 116 MB。venv 安裝後 499 MB。D 槽 42.5 → 41.9 GB。

## 3. CPU/CUDA build 判定（VERIFIED，實測）

| 探測 | 值 |
|---|---|
| `sys.executable` | `work/toolchain/venv-generator/Scripts/python.exe` |
| `torch.__file__` | `work/toolchain/venv-generator/Lib/site-packages/torch/__init__.py` |
| `torch.__version__` | `2.13.0+cpu` |
| `torch.version.cuda` | `None` |
| `torch.backends.cuda.is_built()` | False |
| `torch.cuda.is_available()` / `device_count()` | False / 0 |
| `get_arch_list()` | `[]` |
| 嘗試 `torch.zeros(1, device="cuda")` | `AssertionError: Torch not compiled with CUDA enabled` |

判定依據是上述 build 欄位，不是 wheel 大小（116 MB 只是與結果相符的旁證）。依指示未切換 CUDA wheel。

## 4. Runtime Smoke Test

- CPU 512×512 fp32 矩陣乘法：device `cpu`、結果全為有限值、2.5 ms；exit 0。VERIFIED。
- GPU 辨識：因 CUDA 不可用，未取得；GPU 名稱欄位為空。
- stderr 只有一則警告：`Failed to initialize NumPy`。原因是這次只裝了 torch 一包，未含 numpy；完整 generator 套件含 numpy，不屬 torch 缺陷。

## 5. 與 Phase 4.1B 環境的差異

| | 4.1B（`venv-torch`） | 本輪（`venv-generator`） |
|---|---|---|
| torch | `2.13.0+cu130`，PyTorch 索引，1.92 GB | `2.13.0+cpu`，PyPI，122 MB |
| CUDA | 13.0，可用，RTX 4050 運算通過 | 無 |
| 其他 | torchcodec 0.16.0、numpy | 僅 torch 與其傳遞相依 |
| venv 大小 | 2,877 MB | 499 MB |
| 隔離 | 4.1B venv 未被改動（事後 import 仍為 `2.13.0+cu130`） | 獨立 uv 快取 `uv-cache-generator` |

## 6. Generator 實際解析的確認程度

| 命題 | 程度 |
|---|---|
| 官方安裝指令（5 個套件，預設索引）在本機解析成 28 個套件，torch 為 `2.13.0` | VERIFIED：`uv pip install --dry-run`（`dryrun.out`），exit 0 |
| 該解析中的 torch 為 CPU build | VERIFIED：torch 的 cp312 win_amd64 wheel 僅有 PyPI 這一個；實裝後實測 `+cpu`。dry-run 本身未顯示 build，這一步由實裝的同一版本補上 |
| 完整 5 套件環境的 torch 與單裝 torch 相同 | INFERRED（高）：其他 4 個套件不依賴 torch，不改變 torch 解析；但我未實際安裝完整 5 套件 |
| 其他套件的版本（numpy 2.5.5、symusic 0.6.0、safetensors 0.8.0、huggingface-hub 2.8.0…） | VERIFIED 僅限今日的 dry-run；沒有鎖定，日後解析可能不同 |
| generator 程式碼在 CUDA 可用時是否會選用 GPU、CPU 推論速度與記憶體 | UNKNOWN：本機沒有 tsumugi-piano-cover checkout，未讀 `piano_cover.generate`，未做推論 |
| 使用者能否在 Windows 自行用 CUDA torch 取代 | UNKNOWN：未測，且屬安裝策略變更，本輪不做 |

dry-run 與單包安裝均未超出授權，沒有觸發「需大量下載／安裝完整 generator 才能確認」的停止條件；剩餘 UNKNOWN 需要 tsumugi-piano-cover checkout 或完整安裝，已列為決策。

## 7. 磁碟與記憶體

| 項目 | 數值 | 類別 |
|---|---|---|
| venv-generator | 499 MB | 實測 |
| uv-cache-generator | 489 MB | 實測 |
| generator-wheel（驗證用） | 116 MB | 實測 |
| D 槽空閒 | 42.5 → 41.9 GB | 實測 |
| RAM 空閒 | 17.6 → 17.2 GB（含其他程式，不歸因） | 實測 |
| 完整 5 套件的額外大小 | 未測 | UNKNOWN |

## 8. 潛在相依衝突

1. **雙 torch 策略**：tsumugi 本身是 `+cu130`（lock），generator 環境是 PyPI CPU build，兩者在 Windows 上是不同 build，刻意分開環境，目前不衝突；但「同一流程中一半能用 GPU、一半不能」須讓使用者知情（UNKNOWN：是否已有文件說明）。
2. 其餘 generator 套件未鎖版本：`numpy 2.5.5` 與 torch 2.13.0 在 dry-run 中相容，日後 PyPI 更新可能改變。
3. 未發現本輪的實際衝突；torchcodec／FFmpeg 不在 generator 環境內（5 個套件不含），本輪未測。

## 9. 待 CTO 決策

1. 接受「Windows 的 generator 為 CPU build」為既定行為（符合 decisions.md 第 75 行的理由），還是需要另案評估 Windows CUDA 版（需改安裝策略，目前不做）。
2. 是否授權取得 tsumugi-piano-cover checkout（pin `36f50c1`，只讀）以確認 generator 是否支援 CUDA 與其 device 選擇，及 CPU 推論成本。
3. 是否授權安裝完整 5 套件以驗證 import 與版本，以及是否要為 generator 環境加版本鎖定。
4. 是否把 Windows 的 CPU/CUDA 事實寫入 docs（觸發版本規則，需另行授權）。
5. 後續：最小模型載入與 VRAM 量測（仍待 4.1B 報告的決策 4）、新設備重跑。

## 10. Git 工作樹（結束時）

HEAD `c54a0d4`；`git diff --check` 通過。

```
 M docs/PHASE_3_HANDOFF.md
 M docs/REGRESSION_REPORT.md
?? docs/PHASE_3_CLOSURE.md
?? docs/PHASE_4_0_PREFLIGHT_REPORT.md
?? docs/PHASE_4_1A_TOOLCHAIN_REPORT.md
?? docs/PHASE_4_1B_RUNTIME_REPORT.md
?? docs/PHASE_4_EXECUTION_PLAN.md
?? docs/PHASE_4_PREFLIGHT_ASSESSMENT.md
?? docs/GENERATOR_RUNTIME_VALIDATION_REPORT.md
```

操作紀錄：PATH（使用者／機器層）不含 toolchain；未用 setx；未動 registry。我在收尾時誤把 PowerShell 的 `sc` 別名當 Set-Content 用，實為 Windows 服務控制程式，因參數無效而回傳用法錯誤，未建立或更動任何服務；已改用 `Set-Content` 重寫雜湊檔。

回滾：刪除 `work/toolchain/venv-generator`、`uv-cache-generator`、`generator-wheel` 即可；證據目錄保留。

沿用 ROADMAP 既有 Phase 編號：本輪為 4.1B 後續的獨立驗證，未重編路線。
