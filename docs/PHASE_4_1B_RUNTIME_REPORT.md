# Phase 4.1B — Windows CUDA Runtime Validation 報告

日期：2026-12-18。範圍：僅 Runtime Compatibility Validation。證據：`work/phase4-1b-20261218-222336/`（30 檔，`evidence-hashes.txt` 含 SHA256；git 忽略）。

## 1. 執行環境快照（實際測量）

| 項目 | 值 |
|---|---|
| Git | HEAD `c54a0d4ac095ab15ee0f1d40f9d1ed67139b027e`，branch `codex/native-integration`，前後工作樹相同 |
| CPU / RAM | i7-13620H / 47.6 GB（空閒 18.0 → 17.6 GB） |
| GPU | RTX 4050 Laptop，6141 MiB，compute 8.9，驅動 596.49（與 4.1A 一致） |
| 磁碟 | C 96.8 GB；D 47.2 → 42.6 GB |
| uv | 0.13.17，`work/tools/uv-bootstrap/Scripts/uv.exe` |
| Python | CPython 3.12.10（系統 `C:\Users\Owner\AppData\Local\Programs\Python\Python312`），僅作 venv 基底 |
| 基準比對 | 與 4.1A 無不一致處。GPU 在測試前已被其他程式佔 2556–2878 MiB（顯示與桌面應用，非本任務）。 |

## 2. 套件版本、來源、雜湊

| 套件 | 來源 | SHA-256 | 驗證 |
|---|---|---|---|
| torch 2.13.0+cu130（cp312 win_amd64，1,915,519,202 B） | `download-r2.pytorch.org/whl/cu130/`（PyTorch 官方索引） | `2efab1e83604ca628c6d85b9e188c153690980498d1297081a9dad704919303c` | 與索引頁 `#sha256=` 相符 |
| torchcodec 0.16.0（cp312，6,427,551 B） | PyPI | `d9e4c83b3c02b206b24a5409746babd74ed00bfa0a6320b23714d73c61124397` | 與 PyPI JSON 摘要相符 |
| numpy 2.5.5、filelock 4.6.2、fsspec 2026.9.0、jinja2 3.1.6、markupsafe 3.0.4、mpmath 1.3.0、networkx 3.7、setuptools 84.2.1、sympy 1.14.0、typing-extensions 4.16.0 | PyPI（uv 解析） | 未逐一記錄（uv 內部驗證） | `freeze.txt` |

- 隔離環境：`work/toolchain/venv-torch`；wheel 放 `work/toolchain/torch-wheels/`；uv 快取以行程級 `UV_CACHE_DIR` 導向 `work/toolchain/uv-cache/`。
- torch 以本地 wheel 安裝，**未靜默切換**成 CPU 版：`torch.__version__` 為 `2.13.0+cu130`，`torch.version.cuda` 為 `13.0`。
- **偏差（須知）：** 本機沒有 tsumugi checkout，無法讀其 uv.lock。torch/torchcodec 版本依 4.0 所記錄的 lock（torch 2.13.0+cu130、torchcodec 0.16.0）釘選，但其餘 10 個傳遞相依是 PyPI 當下最新版，**不是 lock 內的版本**，也沒有 `--require-hashes`。結論只適用這組實際版本。
- 未改動 `package-lock.json`（353BE576…）、`uv.lock`，未改任何產品檔。

## 3. CUDA 驗收矩陣

| 項目 | 結果 | 證據 |
|---|---|---|
| 安裝成功且為 CUDA build | **PASS** | `+cu130`、`torch.version.cuda=13.0`；install exit 0（7 s） |
| `is_available()` | **PASS** | True |
| 辨識 RTX 4050 Laptop | **PASS** | `NVIDIA GeForce RTX 4050 Laptop GPU`，capability (8, 9) |
| CUDA 配置／matmul／synchronize | **PASS** | 1024×1024 fp32；`c.is_cuda=True`，`cuda:0` |
| GPU 與 CPU 參考比對 | **PASS** | 對 CPU fp64 最大絕對誤差 4.49e-05；allclose(rtol 1e-3, atol 1e-2)=True |
| 非 CPU fallback | **PASS** | 結果張量在 `cuda:0`，且 GPU 矩陣乘 10 次 3.7 ms |
| Exit code／時間 | exit 0；wall 11.2 s（含 import 與 CUDA 初始化）；首次 matmul 85 ms | `cuda.status` |
| CUDA 錯誤與警告 | 無（stderr 空） | `cuda.err` |

`get_arch_list()` = sm_75、sm_80、sm_86、sm_90、sm_100、sm_120。含 sm_120 的 kernel，因此這個 wheel 確實內含 Blackwell 目標；但 **RTX 5060 Ti 實機未測，sm_120 在新設備上能否執行仍是 UNKNOWN**。sm_89 沒有獨立條目；本機靠 sm_86 的二進位相容執行，實測成功。

## 4. TorchCodec / FFmpeg 整合

Fixture：`fixture-sine-stereo-44100.wav`（1.0 s、2 ch、44100 Hz、16-bit，SHA256 `8C66FA1C…419D`，由 Python `wave` 產生）。

| 項目 | 結果 | 證據 |
|---|---|---|
| `import torchcodec` | **PASS** | 版本字串為 `0.16.0+cpu`（torchcodec 自身是 CPU 版；不影響 torch 的 CUDA） |
| 負對照（不給 FFmpeg 路徑） | 預期失敗 | `Could not load libtorchcodec_core9.dll (or one of its dependencies)`，證明需要外部 shared DLL |
| DLL 載入來源（process 內 EnumProcessModules） | **PASS** | avutil-61、swscale-10、swresample-7、avformat-63、avcodec-63、avfilter-12 全部來自 `work/toolchain/ffmpeg-shared/.../bin`；`libtorchcodec_core9.dll` 來自 venv。無系統層 FFmpeg DLL。 |
| 實際解碼 | **PASS** | 形狀 (2, 44100)、sample_rate 44100、channels 2、samples 44100、float32、max abs 0.366 |
| 兩種路徑設定法 | 皆 PASS | 子行程 PATH 前置；`os.add_dll_directory`。皆為 process-scoped。 |
| FFmpeg 9.1 相容性 | **PASS（限本 fixture）** | 以 WAV/PCM 驗證；其他編碼（MP3、AAC 等）未測 |

## 5. 資源用量

| 項目 | 數值 | 類別 |
|---|---|---|
| venv 大小 | 2,877 MB | 實測 |
| torch wheel 檔 | 1,833 MB（1,915,519,202 B） | 實測 |
| uv 快取 | 2,839 MB | 實測 |
| 本階段新增磁碟 | D 槽 47.2 → 42.6 GB（約 4.6 GB） | 實測 |
| CUDA peak allocated / reserved | 24.1 MiB / 40.0 MiB | 工具報告（torch） |
| `mem_get_info` 前後 | free 5080 → 5028 MiB（total 6140.5） | 工具報告 |
| nvidia-smi 已用 VRAM | 測前 2878、測後 2963、全部結束 2792 MiB | 實測，但含其他程式，**不能歸因於本測試** |
| RAM | 空閒 18.0 → 17.6 GB | 實測（含其他程式） |
| 下載量 | torch 1.83 GB + torchcodec 6 MB + PyPI 小套件約 20 MB | 實測／估算 |

此 smoke test 只配置了數十 MiB。**不能由它推論完整 Tsumugi 模型能在 6 GB（實際可用約 3–5 GB，桌面已佔用 2.5+ GB）VRAM 下運作。** 未測。

## 6. 錯誤與異常

1. 我寫的 TorchCodec 測試腳本有兩個 bug（ctypes 參數型別缺漏、一次編輯寫入字面 `\n`），已修正重跑；腳本只在 scratchpad，不屬產品碼，結果以修正後為準。
2. 負對照（無路徑）的失敗是預期的。
3. 沒有 CUDA 警告或 DLL／ABI 錯誤。
4. 4.1A 把「wheel 大小 ⇒ CPU 版」當推論，實測 cu130 wheel 1.9 GB、PyPI 版 0.12 GB，與推論方向一致，但**該推論的 generator 部分仍未驗證**，見 §7。

## 7. 已確認與尚未驗證

已確認（本設備、本版本組合）：
- cu130 torch 2.13.0 在 RTX 4050 Laptop／驅動 596.49 上可用，運算正確且確實發生在 CUDA。
- torchcodec 0.16.0 + FFmpeg 9.1 Gyan shared 可載入並解碼 PCM WAV；DLL 來自隔離目錄。
- 不需要修改全域 PATH、registry 或環境變數（PATH 三層皆不含 toolchain）。

尚未驗證：
- pianoize 的 generator 環境（`GENERATOR_PACKAGES` 的 `torch==2.13.0`）在 Windows 取得的是 CPU 版還是 CUDA 版：**本階段未建立也未測該環境**。PyPI 的 cp312 win_amd64 wheel 大小只有 122 MB，但依指示不以大小下結論；需實際安裝後查 `torch.version.cuda`。
- 目前產品程式碼在 Windows 沒有把 FFmpeg DLL 目錄加進搜尋路徑（4.1A 已指出）；這裡的成功依賴我手動設路徑。
- 完整 Tsumugi 推論、checkpoint、6 GB VRAM 容量、效能：均 NOT RUN。
- RTX 5060 Ti／sm_120 實跑、新設備驅動：NOT RUN（未接入新設備）。
- 其他音訊編碼的 FFmpeg 解碼；Python 3.13/3.14；傳遞相依鎖定。

## 8. Git 工作樹（結束時）

HEAD `c54a0d4`；`git diff --check` exit 0。

```
 M docs/PHASE_3_HANDOFF.md
 M docs/REGRESSION_REPORT.md
?? docs/PHASE_3_CLOSURE.md
?? docs/PHASE_4_0_PREFLIGHT_REPORT.md
?? docs/PHASE_4_1A_TOOLCHAIN_REPORT.md
?? docs/PHASE_4_1B_RUNTIME_REPORT.md
?? docs/PHASE_4_EXECUTION_PLAN.md
?? docs/PHASE_4_PREFLIGHT_ASSESSMENT.md
```

`work/` 全部被忽略。未 commit、push、merge；未改 decisions.md。

## 9. 驗收總表

| 項目 | 狀態 |
|---|---|
| PyTorch（CUDA build） | PASS |
| CUDA is_available | PASS |
| GPU 辨識 | PASS |
| CUDA 運算 | PASS |
| TorchCodec import | PASS |
| FFmpeg DLL 來源 | PASS |
| Audio decode（WAV fixture） | PASS |
| 資源用量記錄 | PASS（VRAM 歸因受其他程式干擾，已註明） |
| 工程隔離 | PASS |
| Git | PASS（無未授權變更） |
| 完整 Tsumugi／6 GB 容量／新設備／generator 環境 | NOT RUN |

## 10. 待 CTO 決策

1. 是否授權測 generator 環境（`torch==2.13.0` 從 PyPI 在 Windows 的實際 `torch.version.cuda`）？它需另建 venv（約 0.12 GB 下載）。
2. 產品碼是否要補 Windows 的 FFmpeg DLL 路徑與 CUDA 版 torch 來源？需另案，不屬本階段。
3. 是否接入新設備重跑 §3、§4（含 sm_120）？
4. 是否授權下載最小 checkpoint 並量測 6 GB 下的 VRAM 峰值？
5. 傳遞相依是否改由 tsumugi lock 鎖定（需取得該 lock）？
6. FFmpeg 9.1、uv 0.13.17、SoundFont 是否轉為正式定案並寫入 decisions.md（會觸發版本規則）？

## 11. 後續建議

依序：(a) generator 環境實測；(b) 新設備重跑本報告 §3–4；(c) 最小模型載入加 VRAM 峰值量測；(d) 才討論產品碼改動。本階段已停止，不自動進入下一階段。

回滾：刪除 `work/toolchain/venv-torch`、`torch-wheels`、`uv-cache` 與 `work/phase4-1b-*`（證據目錄保留為歷史，除非另行授權）；沒有全域變更需還原。
