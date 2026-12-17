# Phase 2 V3｜技術審查交接

工作區 D:\Pianoize-Codex，分支 codex/native-integration，HEAD 38d73c18b856c9a030140fe6e37a84cae580ddd4。單一 worktree。origin 為 https://github.com/GammaHH/Pianoize-Codex.git，upstream 為 https://github.com/zeikar/pianoize.git。起始唯一未追蹤變更是同一工作的 [Phase 0–1 audit](CODEX_COMPATIBILITY_AUDIT.md)，繼續保留。

| 範圍 | 審查材料 |
|---|---|
| P2A | [新機盤點](ENVIRONMENT_INVENTORY.md)、[回歸及命令](BASELINE_VALIDATION.md) |
| P2B | [能力矩陣與實驗](CODEX_RUNTIME_CAPABILITY_PROBE.md) |
| P2C | [提案與五份 Skill 對照](ARCHITECTURE_DECISION_RECORD.md) |

## 獨立研究的採用範圍

已對照使用者提供的 D:/data/Downloads/ 五份文件。它們是外部審查證據，未複製進儲存庫。

- INDEPENDENT_ARCHITECTURE_REVIEW.md 的薄轉接、檔案狀態符合本輪決策。CLAUDE_CODE_VS_CODEX_CAPABILITY_MATRIX.md 的角色續派疑問已有當前會話的局部實測。
- WINDOWS_CUDA_FEASIBILITY.md 的 Linux 基線只供比較。舊 RTX 4050、記憶體與低顯存假設作廢。使用新機數據及固定版本來源。
- ADVERSARIAL_TEST_PLAN.md 與 RECOMMENDED_IMPLEMENTATION_ROADMAP.md 的品質建議留待另案。原始驗證器的範圍限制不直接判為缺陷。

## 治理與回復

原 CLAUDE.md 明示測試後提交推送 main，分支完成後合併。已替換該條並新增根 AGENTS.md，雙方均預設手動 Git、合併另授權。這是 L3 操作政策變更。靜態核對允許與禁止情境，未實際觸發遠端操作。未修改 hooks、信任、全域設定、音樂語義、模型、CLI、五份 Skill 或測試。禁止自動發布的文字本身不提供強制隔離。

所有變更未提交、未發布。原 audit 屬前輪，五份新文件和根治理變更屬本輪。證據目錄 work/p2-20261216-232911/ 含獨立環境、原始機器與 CLI 記錄、模擬資料，不可提交或公開。復原時只檢視本輪 CLAUDE.md 段落與新增檔，保留 audit、原始證據及其他使用者內容，不整庫重設。未進入上游版本發布流程。

## 待決事項與建議的 Phase 3 順序

1. 先審查基線差異與治理。確認目標是 npm CLI、Desktop 或兩者，分別以新會話驗明確名稱路由、命名角色及主會話重啟。禁止為測試變更信任。確認單入口是否足夠。
2. 經新授權後才做 checkout 轉接，以真實原生子代理和合法 MIDI 測三種分流、同一代理修訂、失聯重派、使用者聽審與核准。驗原 Claude 工作流程，保留上游測試。不要依賴 Windows 已能轉錄。
3. 另驗 Windows 直譯器、DLL、音源與影片工具，確認既有安裝後再決定依賴。取得模型與執行授權後才比較 CUDA、CPU 及完整音訊產物。
4. 以 T01–T12 分項驗收。當前合成資料及原有回歸不構成完整編曲驗收。未執行真實編曲、轉錄、人工聽審、影片或 Claude 端到端驗證。停於 P2C，等待審查。
