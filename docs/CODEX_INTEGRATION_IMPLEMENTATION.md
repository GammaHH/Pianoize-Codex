# Codex 原生整合實作

已建立 .agents/skills/pianoize/SKILL.md，一個 Codex 入口對應五份原始工作流程。正式探索名稱實測為 pianoize:pianoize。入口從所在目錄上溯三層檢查 checkout 與 workflow，以絕對路徑操作；保留 Claude 的原始入口。

| 中文需求探測 | 指向原始 Skill |
|---|---|
| 準備音訊 | prepare-song |
| 有人聲旋律的雙手譜 | arrange-vocal |
| 人聲歌曲明確要求雙手可彈 | arrange-transcription，playable |
| 人聲歌曲明確要求 Full arrangement | arrange-transcription，full |
| 純器樂轉錄 | arrange-transcription |
| 鋼琴翻奏 MIDI | arrange-cover |
| 已核准的瀑布流影片 | make-video |

route3 新代理初始 catalog 已列出 pianoize:pianoize，讀取後五項路由正確。replace3 明確使用 $pianoize:pianoize 並恢復檔案。這是受提示的自然語言路由驗證，不代表所有新 CLI 對話可自動觸發，也沒有對五個完整工作流程各跑端到端。中文字元與空格輸出目錄成功經 CLI 與檔案恢復。

## 原生 Arranger

以目前已驗證的 spawn_agent、send_message、followup_task 對應 Claude 的 Agent tool 與 SendMessage。主會話負責輸入、聽審及核准，獨立代理讀長 dump 與寫譜。角色行為權威來源仍是 agents/arranger.md 與 arranging/workflow.md，入口只要求讀取，不另產生副本。這是直接引用式同步，來源更新不需再生成第二份音樂規則。

本次 arranger3 使用通用原生子代理、fork_turns=none，完成後 followup_task 接受修訂。這是通用代理執行指定角色指令。沒有宣稱自訂 agent_type 選取成功。P2 的獨立 CODEX_HOME 因專案未信任而停用本地設定，加上當前 spawn_agent 介面無 agent_type，自訂角色仍 BLOCKED。未新增 TOML 或修改信任紀錄。現在的沙箱也將 .agents、.codex 設為唯讀，既有入口保留，不能在目前權限下繼續改寫該位置。

如日後要具名角色，須由使用者在目標 Codex 前端檢視專案信任提示並明確允許 D:/Pianoize-Codex，再另驗自訂角色探索與選取。此步不能由代理提高信任代辦。本階段可用一般原生子代理繼續，適配器要求委派失敗即回報。

原始 arranger 禁止其他歌曲、無關修改與記憶使用，入口另禁止網路。這些是指令限制，不構成強制沙箱隔離。音訊本地處理，但音符和文字會進入託管模型。

完整主會話重啟 NOT RUN。失聯時按 notes.md 的 Dispatch、score.txt 派新代理已驗。修訂與人工核准狀態見 [合成驗證](SYNTHETIC_MIDI_VALIDATION.md)。Claude manifest、五份 Skill 與 arranger 原文無修改，原測試通過。真正 Claude 會話執行 NOT RUN。

## 工具介面的版本界線

本節補充前述歷史紀錄。原始證據為 CODEX_RUNTIME_CAPABILITY_PROBE.md 的 A／B 環境，版本盤點見 ENVIRONMENT_INVENTORY.md。A 是 2026-12-16–17 Desktop 會話，當時安裝 Desktop 26.1212.4238.0，內附 CLI 實際回報 0.178.0-alpha.5。collaboration 工具沒有獨立版本號，不能把 CLI 版本當作工具 API 版本。B 為 npm CLI 0.178.0 的獨立 App Server。

| 標籤 | 證據範圍 |
|---|---|
| DOCUMENTED | 官方 Skills 探索與原生子代理概念，參考原始探測中的官方文件，未據此認證內部工具名稱 |
| RUNTIME VERIFIED | A 的 spawn_agent、send_message、followup_task、fork_turns=none 與續派／檔案恢復。B 的 skills/list，僅限該次環境 |
| BLOCKED | 具名 Custom Agent 探索與角色選取，信任限制和可見工具參數均有缺口 |
| UNVERIFIED | 完整主會話重啟、其他版本同名工具支援、長期相容性與穩定公開 API 保證 |

上述工具名稱與 fork_turns 參數是特定會話探測到的介面，沒有穩定公開 API 的保證。新版環境需先核對實際工具。適配器保留派工失敗即停止及 notes.md／score.txt 檔案恢復。前文唯讀沙箱描述屬當時快照，不能推定當前權限。

依上游描述，明確 cover 請求優先。人聲歌曲要求雙手可彈或 Full 時採 arrange-transcription，分別用 playable、full；其餘預設人聲路徑仍為 arrange-vocal。真正模糊時才詢問使用者。

Duet 審查時的 OpenAI 官方文件沒有記載 spawn_agent、send_message、followup_task 和 fork_turns 這些精確介面名稱。DOCUMENTED 標籤只適用官方概念，不能延伸為上述名稱的公開 API 承諾。
