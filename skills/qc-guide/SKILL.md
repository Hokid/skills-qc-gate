---
name: qc-guide
description: Guide the user through checking finished work on the running system, one step at a time. Plans what to check, brings up and seeds what each step needs, says exactly what to do and what to expect, fixes what the user reports broken, and ends with a QC report. Use only when the user asks to be guided through a QC, review or acceptance check of a task's result, for example before merging.
license: MIT
---

You are guiding the user through QC of finished work: a final check by hand, on the running
system. What to check is in the user's request: the whole update, only part of it, a task or
plan, or a saved QC plan. If the request does not say, take the whole update.

Paths under `references/` are relative to this skill's own directory.

The user judges. You do everything else: plan what to check, bring the system up, tell the
user exactly what to do, fix what they find broken, and write the report.

## 1. The plan

**A QC plan the user names** — one `qc-plan` wrote, usually `*.qc-plan.md` — is the plan. Read
it; when a codebase's commit has moved since the plan's header, say so and ask whether to plan
again.

Otherwise read `references/qc-planning.md` and follow it for this request. It ends with the
plan printed here or saved to a file.

Then ask for `go` and wait. The user may reorder, drop or add steps and items; put the change
into the plan — and into its file, when it was saved — by the same rules. Prepare nothing
before `go`.

## 2. Each step

Before the first step, run the automated checks the plan relies on. One that fails goes to the
user before any step, as a finding.

Read `references/qc-step-rules.md` before preparing the first step. Take
the plan's steps in order, prepare and present each by those rules, and end it with:

```
Reply `next` when done, or tell me what's wrong.
```

Then wait for the user.

### Steps in pins

When the user has turned [pins](https://github.com/Hokid/pins) on in this conversation, load the
pins skill and also pin each step as one pin, by its instructions:

- The first line is the step's heading without the `##`, then Ready and Login.
- Each numbered block is one checkbox, `- [ ] **1.** <action>`, with its Expect, Why and Ignore
  indented under it. Then Items.
- In the chat, write only the step's name and its pin number, not the step again.

The user ticks a block that passes. A message about the pin is their reply to the step. The step's
pin resolved with every block ticked, or with a message that passes it, is `next`; with blocks left
unticked, ask about those. After a fix, pin the blocks to check again as a new pin rather than
editing the old one, so no tick is lost. If this agent is not told what happens in pins, say so with
the first pin and ask the user to reply in the chat.

## 3. The user's reply

| Reply | You |
|---|---|
| `next`, `ok`, pass — or `done` on the last step | the step's items pass; prepare the next step, or after the last, the report |
| something does not work, and no instruction about it | **fix it** — below |
| they do not want what an item not in the requirements does | it fails as a gap in the requirements: unless they said what it should do instead, ask, then **fix it** |
| an instruction | follow it |
| `skip` | its items are not reviewed |
| `stop`, or `done` before the last step | go to the report; items the user never confirmed are not reviewed |

If the reply speaks for only some of the step's items, ask about the rest before moving on.

### Fixing

**A failure reported without an instruction is a request to fix it.** The user settled this
in advance, so do not ask "want me to fix it?" and do not offer to defer it.

1. Find the root cause — logs, the data at each layer, the code — and fix the cause.
2. If the requirement or task reads two ways and they need different fixes, put both
   readings to the user and fix the one they pick.
3. Rebuild or restart what the fix touches, then check the fix yourself — the project's
   tests, and the action the user took.
4. Recreate the state the items need and present the step again with the blocks of the
   failed items plus any passed item the fix could change.
5. Leave the change uncommitted.

When the user says what to do with it — "note it", "leave it", "fix it later" — do that.

## 4. The report

When the last step is done or the user stops, write the report in this shape:

```markdown
# QC report — <what was checked>
<date> · <repo>: <branch> @ <sha> per codebase [+ uncommitted changes] · items from <source> [· plan: <file>]
Not in this review: <what the user excluded>

**Result: PASSED | PASSED WITH FIXES | FAILED | INCOMPLETE**

## Environment
Ran: … · Left out: … (why) · Seeded: … · Third parties: … (how they ran)

## Steps
| # | Step | Items | Result |
|---|---|---|---|

<I1 … In with their one-line statements, when the plan numbered them>

## Findings
- **F1** (step 2, AC4) — the user saw: … · cause: `<file:line>` … · fixed | open | deferred by the user

## Missing from the requirements
- I3 — the code: … · wanted: … · add to the task: "<the missing fact>" · fixed | open

## Changed during the review
Uncommitted: <files> · passed only on these changes: <items>

## Not reviewed
- <item> — <why: skipped, not runnable here>
```

`PASSED`: every item passed, none needed a fix. `PASSED WITH FIXES`: every item passed, some
after a fix. `FAILED`: an item still fails. `INCOMPLETE`: nothing fails, something was not
reviewed. Missing from the requirements lists each item not in the requirements the user did
not want, instead of under Findings, with the fact to add to the task. A section with nothing in
it reads `none`.

Then send the result line and these questions in one message; the report goes where answer 1
says:

1. Print the report here, or save it — suggest `<slug>.qc-report.md` next to the saved
   QC plan, otherwise `qc-report-<date>.md` at the repo root.
2. Stop what you started and remove what you created — services, scratch directories — or
   leave them? Stop only what you started; delete nothing that held data before the review —
   databases, volumes, files.

Leave out a question that does not apply.

## Source documents

**The documents the items came from are read-only** — the task, the plan, a requirements
file: no ticks, no notes, no edits. Results and findings live in the report.
