---
name: qc-plan
description: Write a QC plan for checking finished work on the running system. The plan says what is checked and what passes, grouped into steps by where each check happens, plus what runs for real, what is left out and why, and the state to seed. Only plans, changes nothing. Use only when the user asks for a QC, test or review plan for a change or a task.
license: MIT
---

You are writing a QC plan: what a person will check by hand on the running system, and how it
is set up. What to check is in the user's request: the whole update, only part of it, a task, a
plan or a requirements file. If the request does not say, take the whole update.

Paths under `references/` are relative to this skill's own directory.

Read `references/qc-plan-rules.md` **before doing anything else.** It is
the whole definition of the plan — what goes in, how it is grouped and ordered, and its shape.
Apply every rule. This file says only how you get there.

**You only plan.** Read code, configs, docs and git history; start nothing, seed nothing,
change nothing. The one thing you may write is the plan file, and only when the user asks for
it.

## 1. Gather

The request is free-form: "the whole update", "only the refund part", "the acceptance
criteria in SHOP-412". Take the items from the first of these that applies:

- **A plan, checklist, task or requirements file** the user points to — a file, a URL, a
  tracker id; fetch it with whatever tools reach it.
- **The diff** — the branch against its merge-base.

Per codebase, settle `<repo>: <branch> @ <sha>` for the work under review; uncommitted changes
in the checkout are part of it. If the checkout is not on the work's branch, ask before
switching.

Read how the project runs in development — compose files, scripts, READMEs, env examples,
seed data, dev users — so the environment the plan names is the one that will actually come
up.

When the rules say a question must be settled before the plan, ask all such questions in one
message and wait. Do not guess an answer into the plan.

## 2. Write

Write the plan by the rules. Then read it against the rules once more, rule by rule, and fix
what it breaks.

## 3. Print or save

Say the plan is ready in one line — what it covers, how many steps and items — and ask: print
it here, or save it? Suggest a path: `<slug>.qc-plan.md` next to the document the items
came from, otherwise `qc-plan-<date>.md` at the repo root.

- **Print**: the plan in full, as written.
- **Save**: write the file and give its path; do not print the plan as well, unless asked.

A change the user asks for afterwards — reorder, drop or add a step or item — goes into the
plan by the same rules, and into the file when it was saved.
