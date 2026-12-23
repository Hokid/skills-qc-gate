# QC Gate

**Get a clear test plan for every AI-written change, and a guide that walks you through it.**

AI writes code faster than you can check it. The tests pass, but does it do what you wanted?
Finding out means working out what to check, getting the app into the right state, and remembering
the cases that break. These skills take that work off you, so all that's left is to look and decide.

- 🎯 **Know what to check.** Get a short plan built from the task and the code change.
- 🧪 **Test the real thing.** The app is running and the data is ready before each step. No mocks.
- 👣 **Just follow along.** Every step says what to do and what you should see.
- 🔧 **Fix as you go.** Say what's wrong; it gets fixed, and you check only that part again.
- 📋 **Keep the proof.** Finish with a report of what passed, what was fixed and what wasn't checked.

![A QC session: a plan, a step with three checks, a missing badge reported and fixed, and the final report](docs/assets/demo.gif)

> 💡 On the right is [pins](https://github.com/Hokid/pins), a small terminal app I built to make
> working with agents a bit more visual. It's completely optional: without it, the same steps show up
> in your chat. But I'd say give it a try 😉
>
> *(The chat side of this demo is scripted.)*

## 🧩 Skills

| Skill | Use it when | You get |
|---|---|---|
| 📝 **`qc-plan`** | You want to know what to check | A QC plan: the steps, what passes, and what is left out and why. Nothing is changed. |
| 🧭 **`qc-guide`** | You want to check it now | The same plan, or one you saved, then a guided run through it and a QC report. |

Each skill works on its own, so you can install only one.

## 🚀 Install

**Any agent that reads [Agent Skills](https://agentskills.io):**

```bash
npx skills add Hokid/skills-qc-gate
```

**Claude Code, as a plugin:**

```
/plugin marketplace add Hokid/skills-qc-gate
/plugin install qc-gate@qc-gate
```

<details>
<summary><b>Antigravity CLI, Copilot CLI, Codex, GitHub CLI</b></summary>

```bash
agy plugin install https://github.com/Hokid/skills-qc-gate
copilot plugin marketplace add Hokid/skills-qc-gate
codex plugin marketplace add Hokid/skills-qc-gate
gh skill install Hokid/skills-qc-gate qc-guide
```

</details>

## ▶️ Use

Say what to check, in your own words:

```
Use qc-guide to check the whole update
Use qc-guide to check only the refund part
Use qc-plan for the acceptance criteria in SHOP-412
```

<details>
<summary><b>Or call the skill directly</b></summary>

| Agent | Call |
|---|---|
| Claude Code, as a plugin | `/qc-gate:qc-guide the whole update` |
| Claude Code, with `npx skills` | `/qc-guide the whole update` |
| Antigravity CLI, Copilot CLI | `/qc-guide the whole update` |
| Codex CLI | `$qc-guide the whole update` |

</details>

### What a step looks like

> **Step 1/2: a partial refund and its effects**
>
> Ready: order #1042, paid 50.00, at `localhost:3000`
>
> **1.** Open order #1042, click **Refund**, type `12.34`, click **Confirm**.<br>
> ✅ Expect: remaining 37.66
>
> **2.** Open **Orders**.<br>
> ✅ Expect: a "Partially refunded" badge on #1042
>
> Reply `next` when done, or tell me what's wrong.

### How a session goes

1. 📝 **Plan.** Read it, reorder or drop steps, then reply `go`.
2. ⚙️ **Setup.** Services are started and data is seeded for the step.
3. 👀 **Check.** Follow the step, then reply `next` or say what's wrong.
4. 🔧 **Fix.** The cause is found and fixed, and you check that part again. Fixes stay uncommitted.
5. 📋 **Report.** Print it or save it.

## 📌 Optional: steps in a side pane

Prefer a checklist beside the chat? With [pins](https://github.com/Hokid/pins) installed, ask your
agent to use pins. Each step then opens as a checklist in its own pane: tick what passes, and send a
message about what doesn't.

Your agent hears you from the pane only in Claude Code. In other agents, reply in the chat.

## 🛠️ Make it yours

The rules for a good plan and a good step live in [`rules/`](rules), each with a fixed ID. The files
in `skills/*/references/` are generated from them:

```bash
scripts/sync_skills.py   # regenerate after editing rules/ or skills/qc-plan/SKILL.md
scripts/check.sh         # every check that needs no model
```

## 📄 License

MIT
