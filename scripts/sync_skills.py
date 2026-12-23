#!/usr/bin/env python3
"""Generate each skill's references/ from the single sources.

Usage: sync_skills.py [--check]
  (default)  write the copies
  --check    change nothing; exit 1 if a copy is missing, stale or unexpected
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def body(path):
    return path.read_text().split('\n---\n', 1)[1].lstrip('\n')


def outputs():
    plan_rules = (ROOT / 'rules/qc-plan-rules.md').read_text()
    step_rules = (ROOT / 'rules/qc-step-rules.md').read_text()
    # Installers can copy one skill alone, so qc-guide carries the planning procedure itself.
    return {
        'skills/qc-plan/references/qc-plan-rules.md': plan_rules,
        'skills/qc-guide/references/qc-plan-rules.md': plan_rules,
        'skills/qc-guide/references/qc-step-rules.md': step_rules,
        'skills/qc-guide/references/qc-planning.md':
            '# Writing the QC plan\n\n' + body(ROOT / 'skills/qc-plan/SKILL.md'),
    }


def main():
    check = '--check' in sys.argv[1:]
    want, bad = outputs(), []
    for rel, text in want.items():
        path = ROOT / rel
        if path.exists() and path.read_text() == text:
            continue
        bad.append(rel)
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
    extra = [p.relative_to(ROOT).as_posix() for p in ROOT.glob('skills/*/references/*')
             if p.relative_to(ROOT).as_posix() not in want]
    for rel in bad:
        print(f'{rel}: {"out of date, run scripts/sync_skills.py" if check else "written"}')
    for rel in extra:
        print(f'{rel}: no source generates it')
    return 1 if extra or (check and bad) else 0


if __name__ == '__main__':
    sys.exit(main())
