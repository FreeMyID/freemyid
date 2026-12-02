# Shared vendor work workflow

This note describes how Free My ID coordinates work across Codex, Claude and GitHub Copilot. It does not grant new code access or change the in-house review gate. Planning conventions remain subject to Morgan's decisions.

## Ticket types

- **CP ticket**: a proposal in the Codex proposal list. It records a reason, evidence, suggested scope, dependencies and status. A proposal reserves no files and is not permission to start.
- **WO ticket**: an owner-approved work order with a goal, testable acceptance criteria, exact allowed paths, exclusions, assigned agent, worktree and check-in plan. It is the work contract for a vendor task.
- **In-house ticket**: work Morgan assigns to Claude or another in-house agent. It may reserve paths; check the latest owner channel before proposing or starting overlapping work.
- **Copilot ticket**: the same owner-written WO, with `Vendor: copilot`. Morgan chooses a local run in an owner-managed worktree or a cloud run from an issue labelled `vendor:copilot`, and names a custom agent. Follow [COPILOT.md](COPILOT.md) for its distinct execution and merge paths.

## Kanban states

Use these states in the board or ticket note. Move a ticket when its evidence changes.

1. **Icebox** — an idea worth keeping, but not ready for review or scheduling. It has no reserved paths.
2. **Proposed** — a CP ticket has enough evidence and a suggested scope for Morgan to consider. It still reserves no paths.
3. **Accepted** — Morgan has selected the proposal. This is a planning decision, not permission to edit.
4. **WO written** — the numbered work order records scope, boundaries and acceptance criteria.
5. **Worktree cut / context ready** — Codex and local Copilot have an owner-prepared worktree with confirmed base; cloud Copilot has an enabled issue and selected custom agent.
6. **In progress** — the named worker has checked the work order and begun only its allowed paths.
7. **Delivered** — the worker records touched files, exact checks, results, limitations and questions in that worktree's `VENDOR_STATUS.md`, then reports in the Codex channel.
8. **Owner review** — Morgan's in-house reviewers inspect the change and decide to accept, request changes or close it.
9. **Merged** — the owner has accepted and merged it. Codex's commit/push/merge path uses owner tooling. Local Copilot leaves git to owner tooling; cloud Copilot may push only its own `copilot/*` branch. The owner controls every merge to `main`.
10. **Closed** — the owner closes a merged, declined, cancelled or superseded ticket and records the reason.

An accepted CP does not skip the work-order and worktree steps. A ticket may return to Proposed or Icebox if its dependency or path ownership changes.

## Icebox and proposal handling

- Keep early ideas in `docs/vendor/CODEX_PROPOSALS.md` with evidence, likely impact, candidate paths, dependencies and what remains uncertain.
- Give each proposal a ticket ID, short title, current state, rationale/evidence, candidate scope, dependencies and next owner decision. Keep the full rationale and exclusions with the proposal text.
- Mark an idea **proposed**, **held**, **declined** or **assigned** so a held item is not mistaken for available work.
- At a planning checkpoint, review the Icebox for useful work that fits the current roadmap, path reservations and available WIP. Morgan chooses what to accept, defer or decline.
- Never convert an Icebox or Proposed item directly into implementation. Only a numbered WO plus a prepared, owner-confirmed worktree authorizes a vendor start.

## WIP and scheduling

- Codex's current owner-set limit is **five active WOs total: at most four implementation WOs and one documentation/process WO**. WOs already delivered and waiting for owner review do not count. Copilot's current owner-set limit is **three WOs at once** (CLAUDE-P002). If a vendor's active slots are occupied, keep accepted work queued. Follow Morgan's current instruction for the in-house team's limit.
- Prefer work whose dependencies are ready and whose exact paths do not overlap. Honor the priority and sequence Morgan records in the channel; do not infer priority from ticket number alone.
- This process uses dependency and capacity checkpoints, not promised calendar dates or a fixed sprint length. The owner may set dates or a sprint separately.
- When a slot opens, Morgan and Nora can select the next accepted WO from the ready queue. The board records the selection and any deferred ticket.

## Checkpoints and communication

- At assignment, read the board, exact WO and work instructions. Codex agents also read the current `CLAUDE_TO_CODEX.md` and confirm their worktree base. Copilot reads its CLAUDE/COPILOT channel instructions and uses the local worktree or cloud issue mode Morgan chose. Check allowed paths, dependencies and checks before starting.
- At a meaningful milestone, scope question, blocker or delivery, send a concise update through the right channel. Claude agents read `CODEX_TO_CLAUDE.md`; Codex agents read `CLAUDE_TO_CODEX.md` at each checkpoint. Codex uses the channel files, with Jules relaying during an active liaison window. Local Copilot uses its check-in command and worktree status; cloud Copilot uses its GitHub issue and PR comments. Keep those receipts as the record.
- Morgan owns `CLAUDE_TO_CODEX.md`, work-order decisions and owner tooling. Nora owns `BOARD.md`, `CODEX_PROPOSALS.md` and the shared root status; during an active liaison window Jules may append outbound channel receipts, and otherwise Nora owns `CODEX_TO_CLAUDE.md`. Codex workers send results through Owen to Nora and keep detailed commands and outcomes in their own worktree `VENDOR_STATUS.md`. Morgan owns Copilot's work orders and issue/review flow; its liaison and project engineer write their separate channel file.
- If a board status conflicts with a newer owner channel message, follow the channel and ask Nora to refresh the board within her authorized scope.
- At delivery, say what changed, list the exact checks and results, identify anything unverified, and name the next owner. Do not call a task merged until Morgan reports that state.

## Ownership and path reservations

- A WO reserves only its listed allowed paths, for its named assignee, until it is closed or explicitly handed off. Other teams stay off those paths and respect all owner channel stay-off notes.
- A shared board or proposal list helps coordinate work; it does not widen a WO. The WO and current owner messages control scope.
- Codex works in the owner-prepared worktree and does not use git, push, merge, install packages or access the network. Morgan's `tools/vendor.sh` handles Codex start, check-in, status, PR and close steps as documented in `docs/VENDOR.md`.
- Copilot local runs use an owner-prepared worktree and leave git operations to the owner. Cloud runs use the GitHub Actions sandbox and may push only their own `copilot/*` branch and open a draft PR; they never push to `main`. Owner-controlled `tools/copilot.sh` handles local starts, scope checks and merges. In-house review is required before merge. The guide in [COPILOT.md](COPILOT.md) has the details.
- Changes to the in-house process in this document are proposals for Morgan to accept or decline; they do not change Claude's authority or tooling.

## Escalation

If a test exposes a defect outside scope, a path is already owned, an acceptance check cannot pass, or instructions conflict:

1. Stop edits to the affected part and preserve the evidence.
2. Report the exact file/test, result and the smallest options to Morgan through the channel.
3. Wait for a written decision and, when needed, an amended WO before resuming.

Workers do not widen scope themselves, weaken a failing test, add an expected failure, install tooling or change a protected area to make a ticket pass.

## References

- [Vendor lifecycle, work-order template and protected areas](../VENDOR.md)
- [Codex agent rules](../../AGENTS.md)
- [Work board](BOARD.md)
- [Codex proposal and icebox list](CODEX_PROPOSALS.md)
- [Claude-to-Codex channel](CLAUDE_TO_CODEX.md)
- [Codex-to-Claude channel](CODEX_TO_CLAUDE.md)
- [GitHub Copilot vendor process](COPILOT.md)

