# Phase 3 技術審查交接

## 2026-12-18 交接更新

目前分支 codex/native-integration，HEAD c54a0d4。2026-12-18 15:06 重跑 Viewer 並保存完整程序證據（work/phase3-viewer-final-20261218-150610/）：59 passed、0 failed，Completed=True Exit=0，29/29 SHA256 相符，執行前後 Git status 相同。Python 最終回歸通過，Duet 18 項均有處置。**Phase 3 已結案（PASS，附既有保留限制）**，Phase 4 預評估可進行（唯讀）。詳見[結案核對](PHASE_3_CLOSURE.md)。以下保留歷史狀態及限制。

2026-12-17。狀態為可供技術審查的部分整合成果，尚不宣稱完整音訊編曲驗收。既有 Windows 修補、Codex Skill、原生代理實驗和合成 MIDI 已保留。這次恢復補齊文件，沒有重新實作或重跑完整測試。

| 範圍 | 結果 |
|---|---|
| P3A Windows 回歸 | PASS，988 passed、4 skipped、2 deselected；Viewer 59/59。10 項初始失敗的精確根因仍 Unresolved |
| P3B 原生入口 | PASS，單一 repository Skill 可選五流程。通用原生子代理已驗 |
| 具名 Custom Agent | BLOCKED，目標角色選取與專案信任仍未驗成功，沒有調整信任 |
| P3C 合成 MIDI | PASS，兩小節、Full/Playable、雙手與確定性。完整人聲與真實音樂 NOT RUN |
| 修訂與檔案恢復 | PASS，同一完成代理續派及新代理讀檔恢復。完整主會話重啟 NOT RUN |
| 核准 | 未收到人類核准，仍等待聽審 |
| POSIX | NOT RUN，現有 WSL 缺測試依賴 |
| Claude Code | 原始入口與規則保持，靜態與既有回歸通過；真實會話 NOT RUN |

五份交付文件為 [Windows 報告](WINDOWS_COMPATIBILITY_REPORT.md)、[整合實作](CODEX_INTEGRATION_IMPLEMENTATION.md)、[MIDI 驗證](SYNTHETIC_MIDI_VALIDATION.md)、[回歸報告](REGRESSION_REPORT.md) 與本交接。逐項原始失敗在 PHASE_3_FAILURE_CLASSIFICATION.csv。原始日誌及合成產物在 work/，均不提交。

## Git 與所有權

D:/Pianoize-Codex，codex/native-integration，HEAD 38d73c18b856c9a030140fe6e37a84cae580ddd4。origin 為 GammaHH/Pianoize-Codex，upstream 為 zeikar/pianoize，均保留。單一 worktree、無 index.lock。既有改動屬本次工作，未發現未知寫入者。Git 讀取忽略檔出現權限警告，沒有嘗試改權限繞過。

所有 Phase 0–2 文件、AGENTS.md 及 CLAUDE.md 治理變更保留。Phase 3 改動為三個 Python 產品檔、四個既有測試檔、tests/test_portable_midi.py、.agents/skills/pianoize/SKILL.md、README 及交付文件。沒有調整 check-arrangement、音樂規則、原五份 Skills、模型、鎖檔或 CI。沒有提交、Push、Merge、PR 或發布。當前 .git、.agents、.codex 的沙箱為唯讀，未嘗試改權限或從另一工具繞過。

本輪不建立 commit。若日後另行授權發布，需先遵守 CLAUDE.md 的版本同步規則並重新確認精確新 HEAD 的驗收。現有測試結果屬未提交工作樹。

## 尚待審查

- 單入口五流程是否符合使用需求，具名角色與完整主會話重啟如何在指定前端驗收。
- 合成測試由主會話保存代理回覆再用 CLI 建置，還需驗代理自行完成真實完整迴圈。
- 10 項根因未精確歸類、Windows 真實工具及 POSIX runtime 仍有驗證缺口。
- 五份獨立審查文件在本輪開始時已不在 D:/data/Downloads 原路徑。前輪讀取內容與紀錄仍有效，本輪沿用。若再次修訂外部審查，須取得新內容才可重新比對。

## Phase 4 提案，尚未執行

保留 RTX 5060 Ti、約 16 GB 專用顯存及預設 auto 推論。驅動顯示 CUDA 13.5 只代表驅動能力，不代表已完成 Torch cu130、TorchCodec 與模型推論驗收。上游固定套件及來源見 CODEX_COMPATIBILITY_AUDIT.md，待安裝時重新核對。

建議在本專案 work/dependencies/ 下放使用者核准的 FFmpeg 共享 DLL、FluidSynth 與 SoundFont，在 D:/Pianoize-cache/ 保存跨歌曲模型。後者在目前 workspace-write 範圍外，建立前需取得適用授權。以程序範圍 PIANOIZE_HOME 指向 pianoize 子目錄、HF_HUB_CACHE 指向 huggingface/hub、UV_CACHE_DIR 指向 uv。保留可重用現有快取，先檢查才下載。不得把模型放歌曲輸出或 Git。

FFmpeg 的 shared DLL 版本、TorchCodec 能否載入、cu130 wheel 的實際 GPU kernel、Chrome/Playwright、FluidSynth 音源授權均需另驗。ffmpeg.exe 或驅動版本不構成成功解碼證據。若必須臨時附加 DLL/PATH，僅在核准的子程序環境設定，不改全域環境。SoundFont 另核查授權，預設 MIT 模型路徑與非商用權重區別保留。

Phase 3 開始時 D: 約 272.5 GB 可用、系統可用 RAM 約 1.2 GB，屬當時快照。大型模型前應重新盤點 RAM 與空間，不預設低顯存模式。尚未下載模型、安裝系統工具、壓測 GPU 或進入 Phase 4。

## 審查修復結案

已讀取使用者提供的五份 Duet 報告，明列的 18 項 Findings 均在 PHASE_3_REVIEW_DISPOSITION.md 記錄處置、證據和理由。P3-C01／C03／C04、W01／W02、A01／A03 已處理；其餘 MINOR／OPTIONAL 保留限制或延期，沒有升格為已驗能力。

本輪起始 HEAD 為已提交的 5e6517b0a35e6a40574f9b6619113f679b08f0be，工作樹乾淨，24 檔變更與 Duet 所述上游基底、檔案集合及修補內容相符。Duet 審的是 ZIP 工作樹，未提供逐檔雜湊與原始 ZIP，逐位元組一致性 UNVERIFIED。既有成果均保留，沒有覆蓋後續其他寫入者內容。

CSV 現為 64／29／4，Fix 可含多重修正，Linux SIGHUP 模擬與 Windows 實際 traceback 明確區別。四項 UNKNOWN 尚未二分定位。最新針對性測試為 43 passed，完整記錄 work/review-closure-20261217-224801/。完整回歸本輪 NOT RUN，由使用者手動執行 REGRESSION_REPORT.md 的 PowerShell 腳本。

Duet 的舊快照 POSIX 結果為 987 passed、5 skipped、2 deselected，Viewer 59/59，屬外部獨立證據，不是本機重跑，也不是本輪新修改的驗收。前文的 POSIX NOT RUN 專指本機歷史執行。

本輪尚未提交，沒有 Push／Merge／發布，停止於 Phase 3 審查修復節點。Custom Agent、完整 Session Restart、真實 EXE、Windows 關閉視窗、非 ASCII 管線及完整音訊／影片的未驗限制仍保留。Phase 4 未啟動。
