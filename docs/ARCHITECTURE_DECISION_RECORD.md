# P2C｜雙平台薄轉接設計

**狀態為提案，待技術審查。** 以 [0.15.3 固定基線](CODEX_COMPATIBILITY_AUDIT.md) 和[本機能力證據](CODEX_RUNTIME_CAPABILITY_PROBE.md) 為準。保留主會話管理輸入、人工聽審、修訂、核准，獨立 Arranger 讀長篇 dump、撰寫雙手譜、建置與檢查的分工。

## 最小檔案配置

1. 新增普通檔案 `.agents/skills/pianoize/SKILL.md` 作為 checkout 的單一索引，依需求明確讀取下表其中一份原始 Skill。五份既有 Skill 原地保留。這提供一個新入口與五種操作。若要五個獨立選項，另評估由同一模板產生五個入口，避免 Windows symlink 需求。
2. 將 `arranging/main-session.md` 的平台名稱、Agent tool、SendMessage 限定在 Claude 段落，共用派工欄位、報告、修訂、錯誤與核准步驟。Codex 入口只定義工具對應。保留 Claude 所需字串與範例，先核對 `tests/test_skills.py` 再修改。保留 `arranging/workflow.md`、音樂規則和 [agents/arranger.md](../agents/arranger.md) 為權威來源。
3. 首版由 Skill 明示啟動原生獨立子代理，傳入角色正文、絕對路徑與 Dispatch，避免傳整段主會話。Claude 的工具名只在 Claude 端使用。若支援 fork_turns=none，採乾淨上下文。無可用代理就明報阻礙。待目標前端驗證角色選取，再評估 `.codex/agents/arranger.toml`。最小同步方式為固定短指令直接讀同一份 Markdown。若需內嵌，提議 `tools/sync_arranger.py` 從原始 frontmatter 取 name、description，略過 tools，以正文產生 developer_instructions，固定 UTF-8、LF、鍵序和字串逸出，不寫時間。由 `tests/test_codex_adapter.py` 重新生成比對、解析 TOML，差異即報錯，不自動覆寫手改。
4. 補 `README.md` 使用與恢復說明，新增上述適配測試。既有 Python CLI、Claude manifest、viewer、模型、check-arrangement、回歸測試與 lock 不因轉接而改動。Windows 的 `src/pianoize/tsumugi.py` 及其路徑測試另案。無需 MCP、外部模型提供者、Plugin 或 Marketplace。

## 五份 Skill 逐項審查

以下均相對於 skills/。手部名稱對應 arranging/right-hand-*.md 與 left-hand-*.md。

| 原始入口 | 必須保持 | 擬調整處 |
|---|---|---|
| [prepare-song/SKILL.md](../skills/prepare-song/SKILL.md) | 本機音訊或 uvx yt-dlp，setup、prepare，明示選用非商用權重 | 根定位與 command -v、mkdir -p、brew 等平台段。同步審核 [references/download.md](../skills/prepare-song/references/download.md) 的引號與下載路徑 |
| [arrange-vocal/SKILL.md](../skills/arrange-vocal/SKILL.md) | full + accompaniment。整曲 --full，另驗左手 | Claude 專用派工句及 plugin root 交接 |
| [arrange-transcription/SKILL.md](../skills/arrange-transcription/SKILL.md) | 預設 full + band-layers，playable + accompaniment | 同上，保留 source、選配 melody/stems |
| [arrange-cover/SKILL.md](../skills/arrange-cover/SKILL.md) | 預設 playable + cover，full + band-layers | 同上，保留 cover、選配 melody/source |
| [make-video/SKILL.md](../skills/make-video/SKILL.md) | 核准後處理影片、縮圖與上傳文字，不自動發布 | 根定位與 viewer、Node、Chrome、音源及 FFmpeg 前置檢查 |

根解析優先使用 Claude 原有有效 plugin root。Codex 從入口位置往上找同時含 pyproject.toml、src/pianoize/cli.py、arranging/workflow.md 的 checkout，驗證專案名稱與版本。找不到即停止。以 uv run --project 指定專案，將輸入輸出轉為絕對路徑，保留原工作目錄。避免把歌曲寫到快取。入口需明示原 Skill 中哪些平台段落改由適配器負責，不能讓 Claude 的安裝或派工要求誤觸。

## 狀態與修訂

- 主會話沿用原 Skill 提示欄位與 [工作流程](../arranging/workflow.md)。只接收摘要，保留每曲每次編曲的工作者識別。執行中用 send_message，完成後優先 followup_task。傳 Task: revise: 或 Task: approved: 加使用者原話。只有人類確認後才記核准。
- 工作者失聯或新對話時，依 [main-session.md](../arranging/main-session.md) 先讀 notes.md 的 Dispatch。技能不同先轉交正確 Skill，依既存手部組合與 score.txt 派新代理。無 Dispatch 時向使用者確認。切換組合先複製到新輸出目錄保存原版。
- 原有旋律報告、和聲檢查及 full/playable 差異照舊。外部 ADVERSARIAL_TEST_PLAN.md 中漏旋律、和聲標記及修訂範圍等反例屬驗證邊界。保留研究價值，暫不採 G1–G7、覆蓋率門檻、外部和聲比對或修訂鎖。
- 音訊本地處理，歌曲檔留在 work/，不提交。音符、歌名、分析文字進入託管模型仍涉及外部處理。提示無法強制隔離或保證記憶停用。MIT 與選配 CC BY-NC 4.0 條款、歌曲權利及原始版權聲明依 [LICENSE](../LICENSE) 和 [decisions](decisions.md#licenses) 保留。
