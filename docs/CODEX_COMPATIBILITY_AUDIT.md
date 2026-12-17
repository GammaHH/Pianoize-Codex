# Pianoize 原生 Codex 相容性調查

2026-12-16（台北）｜Phase 0、1｜僅公開資料與靜態原始碼。**建議先採用儲存庫內的 Codex Skill，沿用上游 CLI 與編曲規則。** Windows 轉錄另設驗收關卡。本文沒有變更執行規則。

## 上游基線與調查邊界

[zeikar/pianoize 固定快照](https://github.com/zeikar/pianoize/tree/38d73c18b856c9a030140fe6e37a84cae580ddd4) 的 main HEAD 為 `38d73c18b856c9a030140fe6e37a84cae580ddd4`，與本機 `codex/native-integration` 相同。以下相對路徑均以此 SHA 為準。[pyproject.toml](../pyproject.toml) 與 [.claude-plugin/plugin.json](../.claude-plugin/plugin.json) 均為 **0.15.3**。該次提交更新 viewer 頁尾與瀏覽統計。

| 公開查詢（後續會變動） | 當日結果 |
|---|---|
| [Release](https://api.github.com/repos/zeikar/pianoize/releases) / [Tag](https://api.github.com/repos/zeikar/pianoize/tags) | 兩者均 0 筆。0.15.3 是原始碼版本，無對應最新發行或標籤可報 |
| [分支](https://api.github.com/repos/zeikar/pianoize/branches) / [所有狀態 Issues](https://api.github.com/repos/zeikar/pianoize/issues?state=all) / [所有狀態 PR](https://api.github.com/repos/zeikar/pianoize/pulls?state=all) | 只有 main，Issue 與 PR 各 0。未見待發布整合。私人開發與未提交 PR 的 fork 不在此結論內 |
| [遞迴檔案樹](https://api.github.com/repos/zeikar/pianoize/git/trees/38d73c18b856c9a030140fe6e37a84cae580ddd4?recursive=1) | 未截斷。無 Codex 入口、AGENTS.md、專案 hook 套件或 Dune 配置。檢視 Markdown、Python、JSON、TOML、YAML 與 JS 來源未見 Codex 或 Anthropic 整合 |

[README](../README.md) 定義 Claude Code plugin 與獨立 Python CLI。[CLAUDE.md](../CLAUDE.md) 和 [設計決策](decisions.md) 記錄編曲與授權約束。`src/pianoize/` 負責運算，`viewer/` 負責展示，`tests/` 與 [.github/workflows/tests.yml](../.github/workflows/tests.yml) 負責回歸。Python ≥3.12，入口 `pianoize.cli:app`。CLI 不呼叫 LLM。缺口是讓 Codex 發現任務、讀規則、寫樂譜與追蹤修訂。既有 Python 功能可供 Codex 呼叫，尚無原生整合實測。

## 八段資料流

以下 Python 路徑相對於 [src/pianoize](../src/pianoize/)。三份操作文件為 [preparing](preparing.md)、[arranging](arranging.md)、[rendering](rendering.md)。

| 階段 | 責任與產物 | 原始碼與移植判斷 |
|---|---|---|
| 1 音訊取得 | 本機檔直接交 prepare。YouTube 由 Skill 先用 yt-dlp 取得授權音訊，FFmpeg 解碼 | skills/prepare-song/SKILL.md、prepare_cli.py。保留下載與 CLI 邊界，需轉換 shell 範例 |
| 2 轉錄 | setup 建置隔離環境、固定模型。prepare 執行 Cover Studio 的 tsumugi worker，產生 transcription.mid。選用 --cover 才另生成 cover.mid | tsumugi.py、workers/stem_worker.py。保留後端，修正 Windows 啟動路徑 |
| 3 結構分析 | 穩定速度網格 source.mid、可用時的 melody.mid、分軌證據 stems.npz。dump-bars、compare-repeats、check-line、read-stem 協助讀取小節、重複段及聲部 | steady.py、melody.py、stems.py、dump.py、repeats.py、evidence.py。重用 |
| 4 AI 編曲 | 依人聲、純轉錄或 cover 分流。模型逐段決定旋律、和聲、節奏、左右手與簡化，寫 notes.md 和 score.txt | agents/arranger.md、arranging/workflow.md、arranging/arranging-rules.md、front-end-*、left-hand-*、right-hand-*。換派工方式，保留曲式及規則 |
| 5 MIDI | build-arrangement 依 score.txt 與網格產生 arranged.mid，保留雙手、力度、踏板 | arrange_cli.py、arrange.py、grid.py。模型不得另寫 MIDI 取代此步 |
| 6 可演奏性 | check-arrangement 回報違規，修訂原譜再建置與檢查。另有 check-piano | playability.py、backing.py、docs/arranging.md。沿用檢查與人工聽審 |
| 7 樂譜 | export-arrangement 輸出 arranged.json。可演奏譜經 export-sheet 形成 MEI，再由 Verovio 排成 SVG 頁與音符時間資料，供 sheet.json 使用 | arrangement.py、sheet.py、video_cli.py。未見 MusicXML 或可列印 PDF 匯出命令，兩項另立需求 |
| 8 聲音與影片 | render 由 FluidSynth 與 SoundFont 產生 arranged.wav。確認版本後 preview-video / render-video 透過 Node、playwright-core、Chrome 擷取網頁畫面，FFmpeg 合成瀑布流 MP4 | render.py、video_cli.py、video.py、viewer/tools/capture.mjs、skills/make-video/SKILL.md。重用，另驗證取消與清理 |

**可演奏性取決於模式。** [上游規則](../CLAUDE.md) 對人聲預設 full 右手加受限左手，整體用 --full 再單驗左手。純器樂轉錄預設 full，cover 預設 playable。--full 放寬音數、跨度、跳躍與交叉，仍查旋律與和聲。要求雙手演奏時須明示 playable，按分流選擇支援的流程，整體通過無 --full 的檢查才能宣稱通過機械限制。

[playability.py](../src/pianoize/playability.py) 每手上限 7 音，超過 16 半音列示、超過 19 標記，跳躍依 19/0.2 秒、26/0.36 秒與 36 半音上限檢查。這些是進階演奏的啟發式門檻。仍需聽辨主旋律、節奏與和聲，檢查指法、實際手幅及簡化損失。未見分級難度保證。

## Claude 到 Codex 的相容性矩陣

| Claude Component | Codex Equivalent | Migration Required | Evidence |
|---|---|---|---|
| .claude-plugin/plugin.json、marketplace.json | 儲存庫 Skill 即可，散布時另評估 portable plugin | 保留 Claude 兩檔，首版免新增市場 | [.claude-plugin/marketplace.json](../.claude-plugin/marketplace.json)、[官方套件規格](https://developers.openai.com/codex/plugins/build) |
| .claude/settings.json 註冊與啟用本地市場 | 專案 .agents/skills 自動探索 | 不移植 enable 設定 | [.claude/settings.json](../.claude/settings.json)、[Skills](https://developers.openai.com/codex/skills) |
| skills/ 下 prepare-song、arrange-vocal、arrange-transcription、arrange-cover、make-video | .agents/skills/pianoize/SKILL.md 單一入口 | 共用參數與流程，處理根目錄、工具名稱、PowerShell 路徑及交接 | [五份 Skills](../skills)、[Skills](https://developers.openai.com/codex/skills) |
| CLAUDE_PLUGIN_ROOT、uv run | 由 Skill 所在位置向上定位含 pyproject.toml 的 checkout，明確傳 uv run --project 與絕對路徑 | 保留原 fallback，工作輸出與安裝根分離 | [main-session.md](../arranging/main-session.md)、[make-video](../skills/make-video/SKILL.md) |
| Agent tool、pianoize:arranger、SendMessage | Skill 明示委派原生子代理並續派修訂 | 傳相同 Dispatch 欄位，保留同一工作者或從 notes.md、score.txt 恢復，主會話負責詢問和核准 | [main-session.md](../arranging/main-session.md)、[Subagents](https://developers.openai.com/codex/subagents) |
| agents/arranger.md 的 Bash、Read、Write、Edit、Glob、Grep | Codex shell、讀檔、搜尋與編輯能力 | 取用角色正文與 workflow，不解讀 Claude 工具白名單為權限 | [arranger.md](../agents/arranger.md)、[workflow.md](../arranging/workflow.md) |
| CLAUDE.md | 視需要由 AGENTS.md 引用共用規則 | 優先在 Skill 指向既有文件，避免兩套規則 | [Agent instructions](https://developers.openai.com/codex/guides/agents-md) |
| 無必要 Claude hook、MCP 或模型 SDK | Python 子程序與 Codex 會話 | 不新增服務、憑證、跨模型代理或自動放行 | [CLI](../src/pianoize/cli.py)、[MCP](https://developers.openai.com/codex/mcp)、[Hooks](https://developers.openai.com/codex/hooks) |

### 官方格式核對

- [Skills](https://developers.openai.com/codex/skills) 使用帶 name、description 的 SKILL.md。從工作目錄往儲存庫根搜尋 .agents/skills。上游頂層 skills/ 單獨存在不構成此探索路徑。可用連結，但 Windows 首版建議普通檔案。
- [Plugin 與 marketplace](https://developers.openai.com/codex/plugins/build) 目前推薦根目錄 plugin.json、[Agent Plugins 1.0.0 schema](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json)、穩定 kebab-case 名稱、版本、描述，預設探索 skills/。OpenAI 特有欄位置於 extensions.com.openai。舊 .codex-plugin/plugin.json 仍是相容備援。儲存庫清單位於 .agents/plugins/marketplace.json，含 name、interface.displayName、plugins[]。本地 source.path 以 ./ 起始，相對市場根且留在根內。發現與啟用分開，須另驗目標 CLI 的安裝行為。
- [Subagents](https://developers.openai.com/codex/subagents) 允許 Skill 明示委派。若需固定角色，可用 .codex/agents/arranger.toml，填 name、description、developer_instructions。沿用會話模型及可用權限。若委派不可用，明報限制，避免默默跳過上游隔離工作方式。
- [AGENTS.md](https://developers.openai.com/codex/guides/agents-md) 依全域、專案根到目前目錄載入，就近指令優先。[MCP](https://developers.openai.com/codex/mcp) 支援 STDIO、Streamable HTTP，可信專案可設 .codex/config.toml。[Hooks](https://developers.openai.com/codex/hooks) 可由 hooks.json 或 config.toml 的 hooks 設定。[權限](https://developers.openai.com/codex/permissions) 的 default_permissions / permissions 與舊 sandbox_mode 不疊加。下載、使用者快取及子程序沿用現有核准與沙箱，不改全域配置。

### 同作者雙平台實例

| 快照 | 觀察 | 適用性 |
|---|---|---|
| [iki c04526a8033d190eddaa69e70042050b8b99f7d7](https://github.com/zeikar/iki/tree/c04526a8033d190eddaa69e70042050b8b99f7d7) | .agents/plugins/marketplace.json 指向 ./plugin。plugin/ 下 .claude-plugin 與 .codex-plugin 的 plugin.json 同為 0.59.50，Codex 宣告 ./skills/ 與 mcpServers。plugin/skills/iki-create-image/SKILL.md 處理 Claude 變數與 Codex 差異 | 可借鏡單一 Skills 樹與局部平台分流。無需複製 MCP、圖像工具或 shell 腳本 |
| [ludoweft d7dc361cc1ec0135bffbaddf6a195c511c918764](https://github.com/zeikar/ludoweft/tree/d7dc361cc1ec0135bffbaddf6a195c511c918764) | 根目錄兩套 manifest 同為 0.0.3，Codex 指向 ./skills/，.agents/plugins/marketplace.json 採 Git URL。skills/ludoweft-localize/SKILL.md 在 Claude 變數缺席時從 Skill 位置解析 | 結構最接近。可採路徑回退與 PowerShell 說明，無法單靠 manifest 解決 arranger 派工 |

## Windows 11 與 NVIDIA 的獨立判斷

1. [tsumugi.py](../src/pianoize/tsumugi.py) 鎖定 [tsumugi f97690a37ee22d6bad0074bd0723cf6587758002](https://github.com/anime-song/tsumugi/tree/f97690a37ee22d6bad0074bd0723cf6587758002)。該版 [pyproject.toml](https://github.com/anime-song/tsumugi/blob/f97690a37ee22d6bad0074bd0723cf6587758002/pyproject.toml) 指定 torch 2.13.0、torchaudio 2.11.0、Windows Triton，Windows/Linux 使用 cu130 索引。[README](https://github.com/anime-song/tsumugi/blob/f97690a37ee22d6bad0074bd0723cf6587758002/README.md) 列出 auto 依 CUDA → MPS → CPU 選擇，建議 NVIDIA 12 GB 以上 VRAM，列出的實測為 M4 Pro 與 Colab T4。無 MLX 必要依賴。CPU 回退描述執行裝置，仍須解決套件安裝。
2. [固定版 Cover Studio worker](https://github.com/anime-song/tsumugi-piano-cover/blob/36f50c1d76ac36b11c7c9de701d231649ba17680/cover_studio/tsumugi_worker.py) 預設 device=auto，傳入推論並含 CUDA 記憶體處理。Pianoize 也用它處理預設轉錄。選配 cover 生成器另建環境，不能由轉錄推定其 GPU 結果。
3. **原生 Windows 已知阻礙** 為 tsumugi.py 將兩個環境的 Python 都定位到 bin/python。Windows 應解析 Scripts/python.exe（[Python venv](https://docs.python.org/3/library/venv.html)）。先修解析及其測試，保留 POSIX 行為。另查 uv sync --locked 的 stem、sheetsage extras、FFmpeg DLL、TorchCodec、驅動、模型快取及中文含空白路徑。安裝 extras 與啟用選配權重是不同操作。
4. PyPI 有 [Verovio 6.4.1](https://pypi.org/project/verovio/6.4.1/#files) 的 cp310-abi3-win_amd64 與 [TorchCodec 0.16.0](https://pypi.org/project/torchcodec/0.16.0/#files) 的 cp312 Windows wheel。尚未證明本機可載入。CI 使用 Ubuntu，不能據此認定 Windows、Chrome、音源或實際轉錄通過。暫無更換引擎的證據，換引擎會要求重新比對旋律、拍點、分軌與和聲資料契約。

## 最小變更與驗收順序

1. **Phase 2** 新增 `.agents/skills/pianoize/SKILL.md`，限 checkout 內工作。依意圖讀五份既有 Skill 的輸入和輸出，將 Claude 專用派工段落替換為 Codex 委派指引。優先將 `arranging/main-session.md` 的平台操作與共用主流程分開，保留 Claude 原行為。共用 `agents/arranger.md` 正文與 `arranging/workflow.md`，不複製音樂規則。按需求才加角色 TOML。補 README.md 與 tests/ 的探索、路徑、分流及舊入口回歸。先不動 Python、viewer、兩套全域設定。
2. **先驗 Codex** 用合法短曲的已知 source.mid 和旋律驗 T01–03、T05–07。實際由 Codex 派工寫譜、建置、解析雙手 MIDI、檢查並修訂，環境無 Claude CLI 或 Anthropic 憑證。保留輸入雜湊、SHA、命令、輸出與模式。負對照為錯誤譜、超跨度及交叉。這一步無法證明音訊轉錄成功。
3. **Phase 3 再驗 Windows** 盤點現有依賴後才決定安裝。預計只先改 `src/pianoize/tsumugi.py` 與 tests/ 對應案例。用合法短音訊驗 T04、T10、T12，分記 CUDA 實際裝置與 CPU、產物、取消和重跑，檢查舊輸出未被誤用。不可把 CUDA 可見當作整段 GPU 推論通過。
4. **Phase 4–5** 端到端實聽與演奏審核，驗 T08 的既有 sheet.json、T09 的可播放 MP4、T11 原 Claude 路徑與全流程 T12。待決定是否另外立案 MusicXML、PDF，是否預設引導 playable，以及是否需要跨儲存庫安裝。上游預設模式先保留。

[MIT 授權](../LICENSE) 散布副本或實質部分須保留版權與許可聲明。依 [README 授權段](../README.md#license) 與 [授權紀錄](decisions.md#licenses)，預設 tsumugi 模型為 MIT，SheetSage2-Refined 與 cover 選配權重採 CC BY-NC 4.0，上游將相關衍生成果視為非商用，須遵守署名等條款。歌曲、封面與示例 tower-of-flower.webp 另有權利。模型與快取不入庫。音訊在本機運算，送入 Codex 的文字與音符資料仍須依使用環境評估。

**交接狀態**　本文件是本輪唯一新增、未發布的調查紀錄。T01–T12 全部 NOT RUN。未盤點本機硬體與套件、下載權重、執行 CLI 或變更 Git 歷史。後續發布前依 CLAUDE.md 檢視 docs/ 也計入的版本同步要求。可獨立撤回本文件。下一步待 Phase 2 範圍與執行授權。
