---
name: pianoize
description: Prepare local audio or YouTube songs, arrange vocal, instrumental transcription or piano cover MIDI for two hands, revise or approve a Pianoize score, or make a falling-notes video. 支援歌曲準備、人聲與器樂編曲、鋼琴翻奏、修譜及瀑布流影片。
---

Resolve the checkout three levels above this skill directory. Verify pyproject.toml
and arranging/workflow.md. Resolve all inputs and outputs to absolute paths.
Use the checkout's locked environment and run from its root. On PowerShell use
Get-Command, New-Item -ItemType Directory and literal path arguments. Never
evaluate interpolated shell strings. Respect AGENTS.md and local execution
permissions. Ask before downloads or installations outside the authorized scope.

Read the selected canonical skills/<name>/SKILL.md and its referenced files.
Apply the following Codex bindings to Claude-specific instructions throughout.
Use this checkout for CLAUDE_PLUGIN_ROOT. Never require Claude or its plugin.

- Audio or URL preparation → prepare-song. Keep audio local. Obtain explicit
  consent for optional non-commercial weights. Explain that text and notes
  supplied to a hosted model can leave the machine.
- Explicit cover MIDI → arrange-cover.
- For sung songs explicitly requested as human-playable by both hands, use
  arrange-transcription in playable mode. For sung songs explicitly requested
  as a full arrangement, use arrange-transcription in full mode.
- Otherwise sung source with melody → arrange-vocal.
  Instrumental or explicit transcription → arrange-transcription. Use upstream
  defaults, hand combinations and checks. Ask only when the request is ambiguous.
- Approved arrangement to video → make-video. Do not publish.
- For revision or approval recover the original Skill from notes.md first.

Use this routing contract after resolving revision Dispatch and any explicit
cover request. Mode `default` means the canonical Skill's existing default.

| Request | Workflow | Mode |
|---|---|---|
| audio-or-url | prepare-song | default |
| explicit-cover | arrange-cover | default |
| sung-both-hands-playable | arrange-transcription | playable |
| sung-full | arrange-transcription | full |
| sung-default | arrange-vocal | default |
| instrumental-or-transcription | arrange-transcription | default |
| approved-video | make-video | default |

For arrangements follow arranging/main-session.md. Bind Agent tool and
pianoize:arranger to a separate native spawn_agent with fresh context
(fork_turns=none where available). Give it the selected skill's complete
Dispatch prompt, absolute paths and instructions to read agents/arranger.md
as its canonical role and follow arranging/workflow.md. Map Claude file and
shell tools to local equivalents. No network, memory, unrelated edits or other
songs for the arranger. These are instructions, not sandbox guarantees.
Keep the long dump and score writing with that worker. Stop if delegation fails.

Bind SendMessage to send_message during execution or followup_task after
completion. Relay questions and user replies verbatim. When unreachable,
recover from Dispatch, notes.md and score.txt per main-session steps 5–6.
Preserve previous versions when changing modes. Never infer approval from
a successful check. Report unavailable rendering and wait for human listening
and explicit approval before sending Task: approved.
