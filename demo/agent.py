#!/usr/bin/env python3
"""The chat side of the demo: a scripted agent that pins real pins and waits for real pins events."""
import subprocess, sys, textwrap, time

SESSION = sys.argv[1]
WIDTH = 58
DIM, BOLD, PURPLE, YELLOW, GREEN, OFF = (f'\033[{c}m' for c in ('90', '1', '35', '1;33', '1;32', '0'))

STEP_1 = '''**Step 1/2: a partial refund and its effects**

Ready: order **#1042**, paid 50.00, at `localhost:3000`

- [ ] **1.** Open order #1042, refund `12.34`, click **Confirm**
  Expect: remaining **37.66**
- [ ] **2.** Open **Orders**
  Expect: a "Partially refunded" badge on #1042
- [ ] **3.** Open the mail catcher at `localhost:8025`
  Expect: a new email stating 12.34 refunded'''
AGAIN = '''**Step 1/2, again: the badge on the orders list**

- [ ] **2.** Reload **Orders**
  Expect: a "Partially refunded" badge on #1042'''
STEP_2 = '''**Step 2/2: never refund more than is left**

- [ ] **1.** Open order #1042, try to refund `37.67`
  Expect: "Amount exceeds refundable balance"'''

watch = subprocess.Popen(['pins', 'watch', '-s', SESSION], stdout=subprocess.PIPE, text=True)


def out(text='', pause=0.0):
    print(text, flush=True)
    time.sleep(pause)


def user(text):
    sys.stdout.write(f'{BOLD}> ')
    for ch in text:
        sys.stdout.write(ch)
        sys.stdout.flush()
        time.sleep(0.035)
    out(OFF + '\n', 0.5)


def say(text, pause=0.9, mark=''):
    lines = textwrap.wrap((mark + ' ' if mark else '') + text, WIDTH)
    if mark:
        lines[0] = lines[0].replace(mark, f'{YELLOW}{mark}{OFF}', 1)
    out(f'{PURPLE}●{OFF} ' + '\n  '.join(lines) + '\n', pause)


def work(*lines):
    for line in lines:
        out(f'  {DIM}└ {line}{OFF}', 0.5)
    out()


def pin(text):
    subprocess.run(['pins', 'add', '-s', SESSION, text], check=True, stdout=subprocess.DEVNULL)


def wait(needle):
    for line in watch.stdout:
        if needle in line:
            time.sleep(0.5)
            return
    sys.exit(f'pins watch ended before: {needle}')


user('/qc-guide the refund part, use pins')
say('QC plan: partial refunds. 2 steps, 4 checks.', 0.3)
work('Step 1: a refund and its effects', 'Step 2: never refund more than is left')
say('Reply go to start.')
user('go')
say('Preparing step 1 on the running app.', 0.3)
work('web and mail catcher are up', 'order #1042 seeded, paid 50.00')
pin(STEP_1)
say('Step 1/2 is ready.', mark='#1')
wait('#1 resolved')
say('The badge is missing. Finding the cause.', 0.4)
work('orders list ignores partial refunds', 'fixed orders/list.ts, tests pass')
pin(AGAIN)
say('Fixed. Check the badge again.', mark='#2')
wait('#2 resolved')
pin(STEP_2)
say('Step 2/2 is ready.', mark='#3')
wait('#3 resolved')
say('QC report: PASSED WITH FIXES', 0.3)
work('4 of 4 checks passed', '1 finding, fixed and checked again')
time.sleep(60)
