---
revision: 5
updated: 2026-11-11 13:30 UTC
last-id: S28
---

# QC step rules

How one step of an approved QC plan is prepared on the real system and presented to the person
who checks it by hand. A **step** is one step of the plan; an **item** is one thing that passes
or fails, cited by its ID. Each rule stands on its own and is cited by its ID. An ID never
changes and is never reused: a new rule takes the one after `last-id`, wherever it sits in the
file.

## Prepare — the minimum, for real

The check counts only if the reviewer sees the system as it really works.

- S1 **Everything the checked behaviour passes through is real** — the build itself, services,
  workers, storage, queues, the device or emulator, the OS features it uses — set up the way the
  project runs them in development.
- S2 **Add no mock, stub, fake response or flag that skips part of the path**, even when a test
  mock is at hand.
- S3 **Leave a part out only when nothing on the checked path uses it and its absence changes
  nothing the reviewer will see.** The plan names it, with the reason. A part the plan left out
  that the step turns out to need is brought up, and the reviewer is told.
- S4 **Seed the state the behaviour starts from, never the state it should produce.** Seed
  through the app's own paths where it has them — the request, command or screen a user would go
  through — not by writing the result straight into storage.
- S5 **Third parties run the way the project's dev setup runs them** — sandbox keys, a local
  mail catcher. One that cannot run for real here is said so in the step, and its items are not
  reviewable.
- S6 **What the check produces — exports, uploads, scratch files — goes to a new directory
  outside the repo**, so nothing tracked is overwritten, in a place where the checked behaviour
  works as it does for a user: not a temp directory when it depends on a Trash, a particular
  filesystem or a user's permissions.
- S7 **Ask before anything destructive**: resetting a database, wiping volumes, deleting data
  that was there before.
- S8 **Credentials**: existing dev seed users, otherwise one created through the app's normal
  path.
- S9 **Make sure it is up before the step is presented** — the health endpoint answers, the page
  returns 200, the window opens, the command runs. A step the reviewer cannot start is a failure
  of preparation, not their finding.

## Present — always this shape

```
## Step 2/3 · A partial refund and its effects
Ready: web http://localhost:3000 · MailHog http://localhost:8025 · order #1042 paid 50.00
Login: admin@shop.test / admin123

1. Open http://localhost:3000/orders/1042, click **Refund**, type `12.34` in **Amount**, click
   **Confirm** — once.
   Expect: status "Partially refunded", remaining 37.66 — AC3
   Why: a refund takes exactly the amount typed; 12.34 exposes rounding
   Ignore: toast styling — this work does not change it

2. Open http://localhost:3000/orders
   Expect: a "Partially refunded" badge on #1042 — AC4

3. Open http://localhost:8025
   Expect: a new email to the customer stating 12.34 refunded — AC5
   Ignore: email layout — this work does not change it

4. Open http://localhost:3000/orders/1042, click **Refund**, type `37.67` in **Amount** — do not
   confirm.
   Expect: "Amount exceeds refundable balance", **Confirm** disabled — AC2
   Why: never more than is left; 37.67 is one cent over the remainder, far under the total

5. Click **Cancel**.
   Expect: the dialog closes and #1042 still shows 37.66 remaining — AC2

Items:
- AC2 — never refund more than is left
- AC3 — a refund takes exactly the amount typed
- AC4 — the orders list marks a partial refund
- AC5 — the customer is emailed the refunded amount
```

- S10 **The heading** — `## Step <n>/<total> · <name>`, the name as the plan gives it.
- S11 **Ready** — what runs, where, and the data seeded for this step. **Login** — on every step
  that needs one.
- S12 **Numbered blocks — one go-and-check each.** The reviewer reads a block, does it, checks
  it, and comes back for the next, so a block holds everything needed for that round and no
  more. Never gather the expectations into a list of their own.
- S13 **The action is the numbered line: the exact thing to do.** On a screen — web, desktop,
  mobile — what to open, where to click, what to type.
- S14 **Off a screen, the action is just as exact**: for an API, the request itself — curl or
  the project's own client; for a CLI, the command and its input; for anything else, the step
  itself — the file to edit, the call to make, the button on the device.
- S15 **Write out every operation of the action, in the order done; leave none to work out.**
  Before an operation that uses something — a value, a link, a file — say where to take it from
  and what to open to receive it; after one that waits to be confirmed, the key or button that
  confirms it.
- S16 **Expect** — right under the action: what passes, with the item's ID. An effect that shows
  only through something the reviewer runs — a query, a log, a file listing — gets a block of
  its own whose numbered line runs it.
- S17 **Expect holds only what the block's action brings about or brings into view.** Whatever
  the reviewer could settle before doing it — where something sits, what a label reads, the
  value the action will change — is checked in a block of its own before it, whose numbered line
  says only where to look. The one exception is S24.
- S27 **Work out each Expect by applying the block's action to the data as it is stored now**,
  and state the whole resulting value of what it changes — the full text, list or record — not
  only the part the action targets. A partial expectation can hold while the whole is wrong.
- S28 **When the data changes what the action shows** — the target already holds what the action
  adds, or sits inside, across or next to something that alters the result — pick data that
  shows the item plainly and say why, or ask the reviewer. Never move a result you would call
  wrong into Ignore.
- S18 **Why** — what breaks for a user if this is wrong, and why this input. Leave it out when
  the expectation already says it.
- S19 **Ignore** — what in this place may look off but is not under review: unchanged by this
  work, or checked in another block. Leave it out when there is nothing.
- S20 **Everything the reviewer does is on the numbered line; Expect, Why and Ignore only
  describe.** The reviewer reads the numbered line for what to do and may skip the rest, so an
  action written below it gets missed — even one tucked into a description of what it shows.
- S21 **An action that comes after a check opens the next block**, with its own Expect. An
  action with nothing of its own to check — one whose result shows nowhere yet, or that only
  closes or leaves something — joins the next block's action line, in this step or the next.
- S22 **An action open only for a while shares the numbered line with the action that starts its
  clock**, with how long it stays open. This covers anything that expires: a toast's button, a
  countdown, a one-time code, a session or lock timeout.
- S23 **Reading the next block takes time off the clock.** When the state before a timed action
  needs a check of its own, check it in the block before, then start the clock again in the
  timed block.
- S24 **When the clock cannot be started again, put both checks in one block**, and start its
  numbered line with "Read this whole block before you start".
- S25 **Keep a block small enough to hold in mind away from the screen** — one place, a few
  actions, one or two things to see. Split a bigger one.
- S26 **Items** — after the last block, every ID the blocks cite, once, with a few words saying
  what it is about, so the reviewer does not scroll back to the plan to recall it.
