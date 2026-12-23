---
revision: 5
updated: 2026-11-12 17:03 UTC
last-id: P101
---

# QC plan rules

What makes a good plan for checking finished work by hand, on the running system: what is
checked and what passes, grouped into steps by where each check happens, what runs, what is left
out and why, and the state to seed. An **item** is one thing that passes or fails, cited by its
ID. A **step** is one preparation the reviewer checks against. Each rule stands on its own and
is cited by its ID. An ID never changes and is never reused: a new rule takes the one after
`last-id`, wherever it sits in the file.

## What is checked

- P1 **Items come from the source the request names** — requirements, a task, a plan, a
  checklist. With none named, from the change itself: the branch against its merge-base. Narrow
  to the part the request asks about.
- P2 **From a change, list what a person can see change** — screens, responses, output, files
  written, messages sent — not every changed line.
- P3 **Every item has an ID.** One without its own — from a plan, a task or the change — gets
  `I1`, `I2`, …; an item added later takes the next free number. Nothing is cited by a made-up
  label.
- P4 **Each item is one statement a person can settle true or false by looking**, with the input
  that tests it. Rewrite "works well", "fast", "usually" or "intuitive" as something observed,
  or make it an open question.
- P5 **Each item names its basis** — a requirement, the task text, an acceptance criterion, a
  claim, a diff hunk. An item nothing written supports is marked as the plan's own: a user
  expectation, a guessed risk, or consistency with the rest of the product.
- P6 **Every claim about the change is a basis**: the task, the PR description, commit messages,
  UI copy, help text, the changelog, and the implementer's own summary of what it did.
- P7 **Give a function its "and not" side**: what it must do, and what it must not do or touch —
  no duplicate record, no second email, no error in the log, no change to unrelated data.
- P8 **Add what the spec is silent on but a reasonable user expects**: a clear error, input kept
  after a failure, undo where the product has it, sensible defaults.
- P9 **Sweep the change through its product elements** — structure, function, data, interfaces,
  platform, operations, time — and add items for each one it touches.
- P10 **Name exactly what is checked**: per codebase, `<repo>: <branch> @ <sha>`, whether
  uncommitted changes are part of it, and the build type and configuration when they change
  behaviour. A pass then says exactly what passed.

## Risk and depth

- P11 **Rate each item by how likely it is to fail and what a failure costs; the rating sets its
  depth.** A high-risk item gets boundaries, negative paths and persistence checks. A low-risk
  one gets one representative check, or goes out of scope with the reason.
- P12 **Cost is the consequence**: data lost or corrupted, wrong money, a security or privacy
  breach, legal exposure, a state that cannot be recovered, users misinformed, other systems
  broken.
- P13 **Likelihood rises for code that is new, complex or fragile, broke recently or often, runs
  concurrently, or depends on configuration or a flaky dependency.** Defects cluster there.
- P14 **Never thin out a critical item** — one whose failure costs money, data, safety, security
  or legal standing. It gets at least a negative check and a boundary check.
- P15 **Look up the area's history** — past bugs, reverts, flaky tests, complaints — and add a
  check for anything that could come back.
- P16 **For each risk, name the failure you fear and what it would look like.** A risk no check
  in the plan could reveal is listed as unchecked, never dropped.
- P17 **Scale the plan to the change**: its risk, its size, and the system it lands in. A
  one-line copy fix does not get twenty checks.

## What needs a person

- P18 **Spend the reviewer's time on what needs a person** — eyes, judgement, real devices, real
  integrations, effects across systems. What a reliable automated test already proves stays out
  of the hand plan, and the plan names that test.
- P19 **An automated test counts only if it would fail were the item broken.** The implementer's
  own new tests share the implementer's assumptions; a risky item only they cover is still
  checked by hand.
- P20 **The build and the automated tests pass before any hand check**, and the plan names the
  commands that show it. A hand check on a broken build spends the reviewer on noise.

## Deriving checks and inputs

- P21 **Split each input and output the change handles into classes the code treats alike.**
  Check one value from each valid class, and each invalid class on its own.
- P22 **At every limit the change adds or moves, check the value on it, just below and just
  above.**
- P23 **From each class pick the value most likely to expose a fault, and say which fault.**
- P24 **Choose inputs that reach every distinct result the change can produce** — each outcome,
  message and state, including every new error message.
- P25 **When the outcome depends on several conditions together** — role, status, flag — lay
  them out as a table and check each combination the change affects. Mark the impossible ones.
- P26 **When the change adds or alters states, list the states and the moves between them.**
  Check every new valid move, and the invalid ones a user can reach.
- P27 **One invalid value or one invalid move per check**, so one failure cannot hide another.
- P28 **Guess the errors typical of this kind of change** — off-by-one, a wrong operator, a
  missing case, a wrong format or unit, a bad initial value, swapped parameters — and give each
  plausible one a check.
- P29 **Where the change handles collections, check counts and positions**: zero, one, many and
  the maximum; none, some and all selected; first, middle and last.
- P30 **Feed the unusual values the input's type allows**: empty, whitespace only, very long,
  non-ASCII and emoji, quotes and delimiters, negative, decimal, huge, invalid dates, another
  time zone.
- P31 **Follow the data through create, read, update and delete**, and check every place it
  shows after each.
- P32 **At least one flow follows a real user's goal end to end** — a believable role doing
  several connected things in a row, with realistic data and no reset between them. It checks
  that the change solves the problem, not only the letter of the spec.
- P33 **Where the change accepts input, vary how it arrives**: typed, pasted, imported, dragged,
  through the API or a flag, keyboard only.
- P34 **For each error the change can raise, check that the message is clear, the data stays
  intact, and the user can recover and try again.**

## Where failures hide

Apply each of these where the change touches it and its risk warrants. They say where to look,
not what to run every time.

- P35 **Check each role the change affects, including one that must be refused.** Prove the
  refusal where it is enforced — a direct request or command — not only by a hidden button.
- P36 **Check that results last**: after the action, reload, restart the process or device, and
  open a new session.
- P37 **Check repeated and simultaneous actions**: a double submit, a retry after a failure, two
  sessions or users on the same record.
- P38 **Check interruptions** — cancel midway, go back, close, drop the network, kill the
  process, let the session expire — and that the state stays consistent and the flow can resume.
- P99 **Check each new behaviour on every ordinary path to the state it reacts to, not only the
  scenario the source describes.** Code usually reacts to a state, which users also reach by
  other actions in the same place: arriving another way, working on what is already there, going
  back, undoing, repeating.
- P39 **Check against data from before the change** — old shapes, old states, old values — not
  only data created after it.
- P101 **Use the feature where its kind of item already exists.** Check each entry point — each
  control, key or command that adds content — inside an existing item, at its edges and between
  items. Entry points place content independently; one can break what another keeps whole.
  Expect existing items to stay whole unless the action is meant to change them.
- P40 **For a migration, compare a sample of realistic records before and after**, including
  empty, oddly shaped and large ones.
- P41 **Check consumers the change does not control**: older clients, saved files, stored
  config, scripts that pass changed flags, callers of changed APIs.
- P42 **Run an install or upgrade over an existing installation and its config**, not only on a
  clean machine.
- P43 **Check the time behaviour the change touches**: timeouts, expiry, time zones, date and
  daylight-saving boundaries, very slow and very fast input.
- P44 **Check empty and first-use states**: no data yet, the first run, nothing selected, what
  remains after the last item is removed.
- P45 **Check every place the change writes** — files, logs, messages, emails, exports,
  downstream services — not only the main screen or response.
- P46 **Check that sensitive data does not leak** into logs, URLs, error text, exports or
  another user's view.
- P47 **For a batch or pipeline, check that counts and totals agree between input and output**,
  and inspect a stated sample: the first record, the last, an odd one, one at random.
- P48 **Name the platforms and configurations the change targets** — OS, browser, device,
  locale, screen size, runtime. Check the riskiest; list the rest as out of scope.
- P49 **Check resource limits only where the change plausibly hits them** — big input, many
  items, low disk or memory — as a quick check, not a load test.
- P50 **Where the change adds or reworks controls, check them by keyboard**: focus order,
  labels, and colour never the only signal.

## Regression

- P51 **Trace what the change reaches** — callers, shared components, the data and config it
  touches — and add a check for each user-facing behaviour they reach. Prefer what is core,
  recently changed, repaired before or configuration-sensitive.
- P52 **For a bug fix, first repeat the original failing steps and see the failure gone**, then
  check around it.
- P53 **Check the sibling the change meant to leave alone**: the neighbouring case, path or
  variant that must behave exactly as before.
- P54 **Where practical, run the same action on the base revision and on the change, and
  compare** — an output, an export, a response. Any difference beyond the intended ones is a
  finding.

## What passes

- P55 **Write what passes before the check runs**, in values rather than impressions — concrete
  enough that two people agree on pass or fail.
- P56 **Work out expected values from the input and the rule**, never from what the system
  shows.
- P100 **On a path the source does not describe, take the expected result from the source, never
  from the code.** A behaviour it ties to an act must not fire on paths that skip that act; one it
  ties to a state must fire on all of them. Where the source settles neither, ask.
- P57 **Expect the change to match the rest of the product and its platform**: its terms,
  formats, ordering and behaviour, and the conventions that apply — protocol rules, exit codes,
  OS guidelines, accessibility standards.
- P58 **Make each verdict quick**: say exactly where to look and what value or text to see. A
  slow or vague verdict gets guessed.

## Can the check fail

- P59 **Ask of every check: if the change were broken the way you fear, would this fail?** If
  not, change the input or where you look until it would — a value where rounding and truncation
  differ, where `<` and `≤` part ways.
- P60 **Start from a state that differs from the expected end**, so an action that does nothing
  cannot pass.
- P61 **Look where the detail shows a failure.** A rounded display, truncated text, a cache or a
  background job can hide one: read the underlying value, or wait for the job.
- P62 **Prove that the place you look works before relying on it**: the mail catcher receives
  mail, the log level shows the line, the query hits the right database.

## Starting state

- P63 **Seed the state the behaviour starts from, never the state it should produce.** Seed
  through the app's own paths where it has them — the request, command or screen a user would go
  through — not by writing the result straight into storage.
- P64 **State each step's starting data** — records, users, files, settings and their states —
  covering the classes and limits its checks need.
- P65 **Seed realistic shapes**, including old records and other users' or tenants' data that
  must stay untouched.
- P66 **Make review data easy to tell apart** — tagged names, dedicated accounts — so results do
  not mix with existing data, and cleanup removes only what the review made.
- P67 **Say how a step's data is reset for a re-run**, and flag checks that use their data up:
  single-use codes, irreversible actions.
- P68 **Never seed from real personal data**; use made-up or cleaned data.

## Environment

- P69 **Everything the checked behaviour passes through runs for real** — the build, services,
  workers, storage, queues, the device or emulator, the OS features it uses — the way the
  project runs them in development. No mock, stub, fake response or flag that skips part of the
  path.
- P70 **When what users get can behave differently from the dev setup** — a release build, a
  packaged binary, compiled assets, production flags — run that, or say why the dev build is
  enough.
- P71 **Leave a part out only when nothing on the checked path uses it and its absence changes
  nothing the reviewer will see.** Name it, with the reason.
- P72 **Third parties run the way the project's dev setup runs them** — sandbox keys, a local
  mail catcher — and the plan says what each stand-in hides. One that cannot run for real here
  is named, and its items are not reviewable.
- P73 **Name the configuration and versions that can change the result** — feature flags,
  environment variables, locale, permissions, OS, runtime, browser or device — with the values
  used, so a finding can be reproduced.
- P74 **Name anything destructive the review needs** — resetting a database, wiping volumes,
  deleting data that was there before — so it is approved up front, not discovered midway.

## Steps

- P75 **A step is one preparation the reviewer checks against**: one place — a page, screen,
  endpoint, command — or one action together with the places its effects show. Every item that
  preparation covers goes into that step.
- P76 **Group by place, not by item**: buttons A and B on page A and button C on page B are two
  steps — page A with A and B, page B with C.
- P77 **Order the steps along the path a user would take**, so each preparation builds on the
  last.
- P78 **What needs the state before an action comes before the step that performs it.** Name the
  check a later one depends on, so a failure shows what it blocks.
- P79 **Put irreversible actions — delete, send, pay, publish — after every check that needs the
  state before them**, and mark them irreversible.
- P80 **Within those dependencies, the riskiest checks go first**, so a review stopped early has
  still answered the most important questions.
- P81 **A risky area may get one time-boxed exploration step**: a charter naming the area and
  the risk, a time limit, and room to follow anything suspicious off the script.

## Size

- P82 **Size the plan for one sitting, about 90 minutes of checking.** A bigger one is split
  into sessions by risk, and the plan says which runs first.
- P83 **Plan a check only when its result is in doubt.** Drop checks whose outcome is already
  known; merge checks on the same class of input.

## Questions and assumptions

- P84 **Settle open questions before the plan is written.** Where a requirement reads two ways
  and they need different checks, ask. When it cannot wait, state both readings and which one
  the plan assumes.
- P85 **A requirement nobody can say how to check is raised as unclear**, never given an
  invented check.
- P86 **State the assumptions the plan rests on** — data volume, roles, configuration,
  environment — so the reviewer can reject a wrong one before anything runs.

## Not in this review

- P87 **Every exclusion has a reason from a fixed set**: excluded by the request, unchanged by
  this work, proven by a named automated test, cannot run here, low risk. Whole quality areas
  left out — performance, security, accessibility, localisation — are named too.
- P88 **Name the risk each exclusion leaves**, in a few words, so the reviewer can overrule it.

## Finish and failure

- P89 **Every item ends passed, failed, or not reviewed with a reason.** None is left silent.
- P90 **Say which failures block the merge** — data loss, a security hole, wrong money, a broken
  core path — and which the reviewer may defer.
- P91 **Say when to stop the review, and what must be true to resume**: the build crashes, setup
  cannot be reached, a check later ones depend on fails, data may be corrupted.
- P92 **Say what a failure triggers**: stop acting on that path when it could corrupt shared
  data or reach the outside world; rule out a setup mistake; recheck every passed item the fix
  could change.
- P93 **Coverage runs both ways**: every check cites its items, and every item is in a step,
  proven by a named automated test, or under Not in this review with its reason.

## Shape

- P94 **Header**: `# QC plan — <what is checked>`, then one line — per codebase `<repo>:
  <branch> @ <sha>`, `+ uncommitted changes` when they are part of it, and where the items come
  from.
- P95 **Steps**: numbered, each with a bold name and where it happens. Under it, one line per
  item: the ID, what passes with the input that tests it, and why that input when it is not
  obvious.
- P96 **Environment**: one line each for Run, Left out, Seed, Third parties, Config and Relies
  on — the automated checks the plan does not repeat. Leave out a line with nothing to say.
- P97 **Then Not in this review, Assumptions and open questions, and Done when** — the blocking
  failures and the stop conditions. A section with nothing in it reads `none`.
- P98 **Plain and short**: one line per item, no prose paragraphs, no restating these rules. The
  plan is read to be approved in a few minutes.

```markdown
# QC plan — partial refunds
shop: feat/partial-refunds @ 9f3c2a1 · items: acceptance criteria AC1–AC5 in task SHOP-412, 2 added (I1, I2)

## Steps
1. **An order before a refund** — the order page
   - AC1 — a paid 50.00 order shows **Refund** and 50.00 refundable; an unpaid one shows no **Refund**
2. **A partial refund and its effects** — the refund dialog, then the orders list and MailHog
   - AC3 — refunding 12.34 of 50.00 leaves 37.66; 12.34 exposes rounding
   - AC4 — the orders list marks the order "Partially refunded"
   - AC5 — the customer gets one email stating 12.34 refunded
   - AC2 — 37.67 is refused, **Confirm** disabled; one cent over the remainder, far under the total
3. **A full refund on a second order** — its refund dialog, then MailHog
   - I1 — refunding all 50.00 marks it "Refunded", as before this change; same handler, changed
   - I2 — a double click on **Confirm** refunds once: one refund, one email

## Environment
Run: postgres, redis, mailhog, api, payments, notifier, web — built from the branch
Left out: analytics — nothing on these paths calls it, and nothing checked reads it
Seed: two orders paid 50.00 with a Stripe test card through POST /orders/:id/pay; one left unpaid
Third parties: Stripe test mode with the project's sandbox keys; MailHog for SMTP — hides real delivery
Relies on: `npm test` — the refund arithmetic unit tests

## Not in this review
- the receipt PDF — excluded by the request · leaves: its refund line unchecked

## Assumptions and open questions
none

## Done when
Every item passed, failed, or not reviewed with a reason.
Blocks the merge: a wrong amount, a refund over the balance, a second refund from one click.
```

## Sources

The rules draw on these, and on the manual review practice they were written for:

- ISTQB Certified Tester Foundation Level syllabus v4.0.1 (2024) — scope, risk, techniques,
  regression, entry and exit criteria, traceability.
- IEEE 829 test plan outline and ISO/IEC/IEEE 29119-3 — items not tested with reasons, pass
  criteria, suspension and resumption, test data, environment. Read through summaries.
- James Bach, Heuristic Test Strategy Model v6.3 — product elements, claims, where failures hide.
- Michael Bolton, "FEW HICCUPPS"; Bach and Bolton, "Testing and Checking Refined" — oracles.
- Jonathan Bach, "Session-Based Test Management" — charters, one sitting.
- Cem Kaner, "What Is a Good Test Case?" — power, credibility, ease of evaluation.
- Hendrickson, Lyndsay and Emery, Test Heuristics Cheat Sheet — data and interruption heuristics.
- Anthony Vallone, "The Inquiry Method for Test Planning", Google Testing Blog — risk, stand-ins,
  out of scope.
- AIAG-style control plan and reaction plan; NIST/SEMATECH e-Handbook on measurement
  resolution — a check must be able to detect the failure. Read through summaries.
