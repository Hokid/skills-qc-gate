#!/usr/bin/env bash
# Records docs/assets/demo.gif. Needs vhs, tmux and pins.
# The pins side is the real TUI on a throwaway store; the chat side is scripted.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
PINS_HOME="$(mktemp -d)"
export PINS_HOME
unset TMUX
trap 'tmux -L qc-gate-demo kill-server 2>/dev/null || true; rm -rf "$PINS_HOME"' EXIT
session="$(pins new)"
t() { tmux -L qc-gate-demo -f /dev/null "$@"; }
t new-session -d -s demo -x 126 -y 35 "stty -echo; tmux -L qc-gate-demo wait-for start; python3 demo/agent.py $session"
t set -g status off
t set -g default-terminal tmux-256color
t set -ga terminal-overrides ',*:Tc'
t set -g pane-border-status top
t set -g pane-border-format ' #{?#{==:#{pane_index},0},your coding agent,pins} '
t split-window -h -l 50% -t demo "pins -s $session"
vhs demo/demo.tape
