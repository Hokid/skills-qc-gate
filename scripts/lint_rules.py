#!/usr/bin/env python3
"""Lint the rule files (rules/*-rules.md) and the rule IDs its eval cases cite.

Usage: lint_rules.py [--staged] [--coverage]
  (default)   the working tree against HEAD
  --staged    what is staged against HEAD — the pre-commit check
  --coverage  also list rules no eval case is tagged with
"""
import argparse, pathlib, re, subprocess, sys
from dataclasses import dataclass

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Literal phrases a rule has to quote: the exact text it puts in the output, or a list of the
# kind of wording it targets.
ALLOWED_QUOTES = {
    'P4': {'works well', 'fast', 'usually', 'intuitive'},
    'P7': {'and not'},
    'S24': {'Read this whole block before you start'},
}

FRONT = re.compile(r'\A---\n(.*?)\n---\n', re.S)
RULE_START = re.compile(r'^- ([A-Z])(\d+) (\*\*.*)$')
ID_REF = re.compile(r'\b([A-Z])(\d+)\b')
UPDATED = re.compile(r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2} UTC$')
CONCRETE = [
    (re.compile(r'https?://\S+'), 'a URL'),
    (re.compile(r'(?<![\w`])#\d+'), 'a record number'),
    (re.compile(r'(?<![\w.])\d+\.\d+(?!\.?\w)'), 'a decimal value'),
]
QUOTED = re.compile(r'"([^"\n]+)"|“([^”\n]+)”')


@dataclass
class Rule:
    id: str
    num: int
    text: str


@dataclass
class RuleFile:
    meta: dict
    rules: list
    body: str
    prose: str  # everything outside fenced blocks, where IDs are cited


def parse(text):
    m = FRONT.match(text)
    meta = {}
    if m:
        for line in m.group(1).splitlines():
            key, _, value = line.partition(':')
            meta[key.strip()] = value.strip()
    body = text[m.end():] if m else text
    rules, prose, in_fence, current = [], [], False, None
    for line in body.split('\n'):
        if line.startswith('```'):
            in_fence, current = not in_fence, None
            continue
        if in_fence:
            continue
        prose.append(line)
        start = RULE_START.match(line)
        if start:
            current = Rule(start.group(1) + start.group(2), int(start.group(2)), start.group(3))
            rules.append(current)
        elif current and line.startswith('  ') and line.strip():
            current.text += ' ' + line.strip()
        else:
            current = None
    return RuleFile(meta, rules, body, '\n'.join(prose))


def split_id(value):
    m = re.fullmatch(r'([A-Z])(\d+)', value or '')
    return (m.group(1), int(m.group(2))) if m else (None, None)


def lint(current, base, tags):
    """current/base: {file name: text}, base text None for a new file; tags: {case: [tag]}."""
    errors, ids, prefixes = [], {}, {}
    parsed = {name: parse(text) for name, text in current.items()}

    for name, rf in parsed.items():
        def err(msg, rid=None):
            errors.append(f'{name}{" " + rid if rid else ""}: {msg}')

        if not rf.meta.get('revision', '').isdigit():
            err('frontmatter needs an integer revision')
        if not UPDATED.match(rf.meta.get('updated', '')):
            err('frontmatter needs updated: YYYY-MM-DD HH:MM UTC')
        prefix, last = split_id(rf.meta.get('last-id'))
        if prefix is None:
            err('frontmatter needs last-id, e.g. S12')
            continue
        if prefix in prefixes:
            err(f'ID prefix {prefix} is also used by {prefixes[prefix]}')
        prefixes[prefix] = name

        seen = set()
        for r in rf.rules:
            if not r.id.startswith(prefix):
                err(f'ID does not start with this file\'s prefix {prefix}', r.id)
            if r.id in seen:
                err('ID is used twice', r.id)
            seen.add(r.id)
            if r.num > last:
                err(f'ID is above last-id {prefix}{last}; raise last-id to it', r.id)
            for pattern, what in CONCRETE:
                for hit in pattern.findall(r.text):
                    err(f'states {what} ({hit}); rules state only the general case', r.id)
            allowed = ALLOWED_QUOTES.get(r.id, set())
            for q in QUOTED.findall(r.text):
                quote = q[0] or q[1]
                if quote not in allowed:
                    err(f'quotes "{quote}"; rules state only the general case', r.id)
        ids[name] = seen

        old_text = base.get(name)
        if old_text is None:
            continue
        old = parse(old_text)
        _, old_last = split_id(old.meta.get('last-id'))
        old_ids = {r.id for r in old.rules}
        if old_last is not None:
            if last < old_last:
                err(f'last-id went down from {prefix}{old_last}')
            for r in rf.rules:
                if r.id not in old_ids and r.num <= old_last:
                    err(f'a new rule reuses a retired ID; take {prefix}{max(last, old_last) + 1}',
                        r.id)
        if old.body != rf.body:
            old_rev, rev = old.meta.get('revision', ''), rf.meta.get('revision', '')
            if old_rev.isdigit() and rev.isdigit() and int(rev) <= int(old_rev):
                err(f'the rules changed, so revision must go above {old_rev}')
            if old.meta.get('updated') == rf.meta.get('updated'):
                err('the rules changed, so updated must change')

    known = set().union(*ids.values()) if ids else set()
    for name, rf in parsed.items():
        for p, n in ID_REF.findall(rf.prose):
            if p in prefixes and f'{p}{n}' not in known:
                errors.append(f'{name}: cites {p}{n}, which no rule has')
    for case, case_tags in sorted(tags.items()):
        for tag in case_tags:
            p, _ = split_id(tag)
            if p in prefixes and tag not in known:
                errors.append(f'evals/{case}: tagged {tag}, which no rule has')
    return errors


def coverage(current, tags):
    tagged = {t for case_tags in tags.values() for t in case_tags}
    return {name: [r.id for r in parse(text).rules if r.id not in tagged]
            for name, text in current.items()}


def git(*args):
    return subprocess.run(['git', '-C', str(ROOT), *args],
                          capture_output=True, text=True)


def read_tags(text):
    m = re.search(r'^tags:\s*\[(.*?)\]', text, re.M)
    return [t.strip().strip('"\'') for t in m.group(1).split(',') if t.strip()] if m else []


def load(staged):
    root = pathlib.Path(git('rev-parse', '--show-toplevel').stdout.strip())
    rel = ROOT.relative_to(root)

    def at(rev, path):
        out = git('show', f'{rev}:{(rel / path).as_posix()}')
        return out.stdout if out.returncode == 0 else None

    if staged:
        listed = git('ls-files', '--', 'rules', 'evals').stdout.split()
        paths = [pathlib.Path(p).relative_to(rel) if pathlib.Path(p).is_relative_to(rel)
                 else pathlib.Path(p) for p in listed]
        read = lambda p: at('', p)  # noqa: E731 — `git show :path` reads the index
    else:
        paths = [p.relative_to(ROOT) for p in ROOT.glob('rules/*')]
        paths += [p.relative_to(ROOT) for p in ROOT.glob('evals/*/case.yaml')]
        read = lambda p: (ROOT / p).read_text()  # noqa: E731

    rule_paths = [p for p in paths if p.parent.as_posix() == 'rules'
                  and p.name.endswith('-rules.md')]
    case_paths = [p for p in paths if p.name == 'case.yaml' and p.parts[0] == 'evals']
    current = {p.name: read(p) for p in rule_paths}
    base = {p.name: at('HEAD', p) for p in rule_paths}
    tags = {p.parent.name: read_tags(read(p)) for p in case_paths}
    return current, base, tags


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--staged', action='store_true')
    ap.add_argument('--coverage', action='store_true')
    args = ap.parse_args()
    current, base, tags = load(args.staged)
    errors = lint(current, base, tags)
    for e in errors:
        print(e, file=sys.stderr)
    if args.coverage:
        for name, missing in coverage(current, tags).items():
            print(f'{name}: no eval case for {len(missing)} rules: {" ".join(missing) or "none"}')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
