# P2B｜原生能力實測

2026-12-16。A 為目前 Desktop 會話的 collaboration 工具，B 為 npm 安裝的 codex-cli 0.178.0 本地 app-server，使用獨立 CODEX_HOME、原有信任政策、無模型回合。兩者的能力不能相互推定。未啟動另一個付費 CLI 對話。

DOCUMENTED 表示官方載明，SOURCE VERIFIED 表示看過本專案原始碼，RUNTIME AVAILABLE 表示介面可見，RUNTIME VERIFIED 表示觀察到指定結果，UNVERIFIED 表示證據不足，BLOCKED 表示本次有具體阻礙。

| # | 能力 | 證據與結果 |
|---|---|---|
| 1 | Repository Skill | B RUNTIME VERIFIED / PASS。skills/list 實際傳回 pianoize:p2-nonce、scope=repo、enabled=true、pluginId=null。應使用實際列舉名稱 |
| 2 | 明確叫用 | A 明確指定 $pianoize:p2-nonce 及路徑備援，新代理回 P2-ROUTED-581。追問確認初始清單無此項且用 Get-Content。明確讀檔 PASS，單靠名稱路由 UNVERIFIED |
| 3 | 自訂角色探索 | DOCUMENTED。已放 .codex/agents/p2_reader.toml。B config/read 的 agents 為 null，收到未信任專案停用本地設定的警告。無成功列舉證據，BLOCKED。未變更信任 |
| 4 | 角色選取 | A spawn_agent 參數沒有 agent_type，未見可選 p2_reader 的欄位。指定角色 BLOCKED，不能外推其他 CLI 版本 |
| 5 | 初次派工 | A RUNTIME VERIFIED / PASS。spawn_agent(probe) 回 piano-742 |
| 6 | 追問及即時訊息 | A RUNTIME VERIFIED / PASS。已完成的 probe 接受 followup_task，未重傳字串，回 247-onaip。對執行中的 recovery 用 send_message 要求前綴，收到 MSG-459 |
| 7 | 完成或關閉 | 完成後續派 PASS。強制關閉後的身分恢復 UNVERIFIED。A 未暴露 send_input、resume_agent，沒有假定它們在其他前端不存在 |
| 8 | 主會話重啟 | B 首次輸入 EOF 太早，回報 dropping message。新程序逐筆等回覆成功。僅驗程序重開，原聊天 thread 重啟及跨重啟子代理 ID NOT RUN，未中斷使用者主會話 |
| 9 | 檔案恢復 | A RUNTIME VERIFIED / PASS。fork_turns=none 新代理只讀中文空格目錄兩個檔案，回 arrange-cover、right-hand-playable.md、left-hand-cover.md、k37-q82。簡化 fixture 只驗資訊交接，未解析真譜 |
| 10 | 權限繼承 | A probe 報 danger-full-access、network enabled、never，與主會話一致。可見設定 PASS，強制隔離與拒絕控制 UNVERIFIED |
| 11 | 記憶 | B experimentalFeature/list 顯示 memories=false、external_agent_memory_import=false，config/read memories=null。A 使用者 config.toml 指定鍵搜尋無命中。未驗角色覆寫或資料留存。B multi_agent=true、multi_agent_v2=false 只代表此設定 |
| 12 | 根目錄 | PASS。無 CLAUDE_PLUGIN_ROOT，從五份原始 SKILL.md 所在位置上溯均找到 D:\Pianoize-Codex、pyproject.toml 與 arranging/workflow.md。指令見[盤點](ENVIRONMENT_INVENTORY.md) |

官方依據為 [Skills](https://developers.openai.com/codex/skills)、[Subagents](https://developers.openai.com/codex/subagents)、[App Server](https://developers.openai.com/codex/app-server)。SOURCE VERIFIED 的恢復契約見 [main-session.md 第 5、6 步](../arranging/main-session.md) 與 [workflow.md](../arranging/workflow.md)。本次未審閱已安裝二進位的 Rust 原始碼。

## 本機重現紀錄

共用 $base 與 Invoke-ProbeRun 見[基線](BASELINE_VALIDATION.md)。第一次以檔案重導，僅初始化，退出碼 0 仍未成功。第二次同一輸入，每個 id 回應到達才送下一筆，四個 id 都有回應。警告仍保留。未存取帳戶密鑰。


```powershell
$ErrorActionPreference='Stop'
$root="$base/模擬 probe"
New-Item -ItemType Directory "$root/.agents/skills/p2-nonce","$root/.codex/agents","$root/song","$base/home"|Out-Null
@'
---
name: p2-nonce
description: Synthetic test of explicit skill routing only.
---
Reply with P2-ROUTED-581.
'@|Set-Content "$root/.agents/skills/p2-nonce/SKILL.md"
@'
name = "p2_reader"
description = "Synthetic fixture reader"
developer_instructions = "Report synthetic fixture markers only."
sandbox_mode = "read-only"
'@|Set-Content "$root/.codex/agents/p2_reader.toml"
@'
## Dispatch
Skill: arrange-cover
Right hand: right-hand-playable.md
Left hand: left-hand-cover.md
Fixture: k37
'@|Set-Content "$root/song/notes.md"
'fixture-only bar 1 = q82'|Set-Content "$root/song/score.txt"

$base=Join-Path (Get-Location) 'work/p2-20261216-232911'
$py="$env:LOCALAPPDATA/Programs/Python/Python312/python.exe"
$cli=(Get-ChildItem "$env:APPDATA/npm/node_modules/@openai" -Recurse -Filter codex.exe|Select-Object -First 1).FullName
function Invoke-ProbeRun($name,$path,$line,$cwd=(Get-Location).Path){
$path=(Get-Item -LiteralPath $path -ErrorAction Stop).FullName
$log="$base/$name-$(Get-Date -Format yyyyMMdd-HHmmssfff)"
if(Test-Path "$log.*"){throw 'existing'}
$exit=$null;$complete=$false
"$cwd | $path $line" | Set-Content "$log.invocation"
$p=Start-Process -RedirectStandardInput "$base/input.jsonl" -WindowStyle Hidden -Wait -PassThru -FilePath $path -WorkingDirectory $cwd -ArgumentList $line -RedirectStandardOutput "$log.out" -RedirectStandardError "$log.err" -ErrorAction Stop
$complete=$p.HasExited
if($complete){$exit=$p.ExitCode}
"completed=$complete exit=$exit"|Tee-Object "$log.status"
Get-Item "$log.out","$log.err"|ForEach-Object {"$($_.Name) $($_.Length)"}
}
$env:CODEX_HOME="$base/home"
$root="$base/模擬 probe"
$requests=@(
@{id=1;method='initialize';params=@{clientInfo=@{name='p2probe';version='1'};capabilities=@{experimentalApi=$true}}}
@{method='initialized';params=@{}}
@{id=2;method='skills/list';params=@{cwds=@($root);forceReload=$true}}
@{id=3;method='config/read';params=@{cwd=$root;includeLayers=$false}}
@{id=4;method='experimentalFeature/list';params=@{}}
)
$requests|ForEach-Object {$_|ConvertTo-Json -Depth 6 -Compress}|Set-Content "$base/input.jsonl" -Encoding utf8NoBOM
Invoke-ProbeRun rpc $cli 'app-server --listen stdio://' $root

$base=Join-Path (Get-Location) 'work/p2-20261216-232911'
$py="$env:LOCALAPPDATA/Programs/Python/Python312/python.exe"
$cli=(Get-ChildItem "$env:APPDATA/npm/node_modules/@openai" -Recurse -Filter codex.exe|Select-Object -First 1).FullName
$env:CODEX_HOME="$base/home"
$root="$base/模擬 probe"
$log="$base/interactive-$(Get-Date -Format yyyyMMdd-HHmmssfff)"
if(Test-Path "$log.*"){throw 'collision'}
$si=[Diagnostics.ProcessStartInfo]::new($cli,'app-server --listen stdio://')
$si.WorkingDirectory=$root
$si.UseShellExecute=$false
$si.CreateNoWindow=$true
$si.RedirectStandardInput=$si.RedirectStandardOutput=$si.RedirectStandardError=$true
$si.StandardInputEncoding=$si.StandardOutputEncoding=[Text.UTF8Encoding]::new($false)
$exit=$null;$complete=$false
"$cli $($si.Arguments)"|Set-Content "$log.invocation"
$p=[Diagnostics.Process]::Start($si)
$err=$p.StandardError.ReadToEndAsync()
try{
foreach($q in Get-Content "$base/input.jsonl"){
$p.StandardInput.WriteLine($q)
$id=($q|ConvertFrom-Json).id
if(!$id){continue}
do{$t=$p.StandardOutput.ReadLineAsync();if(!$t.Wait(10000) -or !$t.Result){throw 'no response'};$t.Result|Add-Content "$log.out"}until(($t.Result|ConvertFrom-Json -AsHashtable).id -eq $id)
}
}finally{$p.StandardInput.Close();$complete=$p.WaitForExit(15000);if($complete){$exit=$p.ExitCode;$err.Result|Set-Content "$log.err"};"completed=$complete exit=$exit"|Tee-Object "$log.status"}
```

