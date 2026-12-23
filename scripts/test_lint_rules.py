#!/usr/bin/env python3
"""Run: python3 -m unittest scripts/test_lint_rules.py"""
import sys, pathlib, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lint_rules as lr  # noqa: E402


def rules_file(*rules, revision=1, updated='2026-11-01 10:00 UTC', last_id=None, tail=''):
    last_id = last_id or f'S{max(int(r[0][1:]) for r in rules)}'
    body = '\n'.join(f'- {rid} **{title}** {text}' for rid, title, text in rules)
    return (f'---\nrevision: {revision}\nupdated: {updated}\nlast-id: {last_id}\n---\n\n'
            f'# Rules\n\nIntro.\n\n{body}\n{tail}')


BASE = rules_file(('S1', 'Do one thing.', 'More words.'), ('S2', 'Do another.', 'Text.'))


def lint(current, base=BASE, tags=None):
    return lr.lint({'r.md': current}, {'r.md': base}, tags or {})


class LintRulesTest(unittest.TestCase):
    def test_passes_an_unchanged_file(self):
        self.assertEqual(lint(BASE), [])

    def test_passes_a_change_with_revision_and_updated_raised(self):
        changed = rules_file(('S1', 'Do one thing.', 'Other words.'), ('S2', 'Do another.', 'Text.'),
                             revision=2, updated='2026-11-02 10:00 UTC')
        self.assertEqual(lint(changed), [])

    def test_requires_a_higher_revision_when_the_rules_change(self):
        changed = rules_file(('S1', 'Do one thing.', 'Other words.'), ('S2', 'Do another.', 'Text.'),
                             updated='2026-11-02 10:00 UTC')
        self.assertIn('revision must go above 1', '\n'.join(lint(changed)))

    def test_requires_a_new_updated_when_the_rules_change(self):
        changed = rules_file(('S1', 'Do one thing.', 'Other words.'), ('S2', 'Do another.', 'Text.'),
                             revision=2)
        self.assertIn('updated must change', '\n'.join(lint(changed)))

    def test_flags_an_id_used_twice(self):
        dup = rules_file(('S1', 'A.', 'x'), ('S1', 'B.', 'y'))
        self.assertIn('r.md S1: ID is used twice', lint(dup, base=None))

    def test_flags_an_id_above_last_id(self):
        high = rules_file(('S1', 'A.', 'x'), ('S3', 'B.', 'y'), last_id='S2')
        self.assertIn('above last-id S2', '\n'.join(lint(high, base=None)))

    def test_flags_a_new_rule_that_reuses_a_retired_id(self):
        base = rules_file(('S1', 'A.', 'x'), ('S2', 'B.', 'y'), ('S3', 'C.', 'z'))
        reused = rules_file(('S1', 'A.', 'x'), ('S2', 'New rule.', 'w'), ('S3', 'C.', 'z'),
                            revision=2, updated='2026-11-02 10:00 UTC')
        retired = rules_file(('S1', 'A.', 'x'), ('S3', 'C.', 'z'),
                             revision=2, updated='2026-11-02 10:00 UTC', last_id='S3')
        readded = rules_file(('S1', 'A.', 'x'), ('S2', 'New rule.', 'w'), ('S3', 'C.', 'z'),
                             revision=3, updated='2026-11-03 10:00 UTC')
        self.assertEqual(lint(reused, base=base), [])  # S2 kept its ID, only its text changed
        self.assertIn('reuses a retired ID; take S4', '\n'.join(lint(readded, base=retired)))

    def test_flags_last_id_going_down(self):
        lowered = rules_file(('S1', 'A.', 'x'), revision=2, updated='2026-11-02 10:00 UTC')
        self.assertIn('last-id went down from S2', '\n'.join(lint(lowered)))

    def test_flags_a_citation_of_a_missing_rule(self):
        cites = rules_file(('S1', 'A.', 'The exception is S7.'), ('S2', 'B.', 'y'))
        self.assertIn('r.md: cites S7, which no rule has', lint(cites, base=None))

    def test_ignores_ids_inside_fenced_examples(self):
        fenced = rules_file(('S1', 'A.', 'x'), ('S2', 'B.', 'y'), tail='\n```\nsee S9\n```\n')
        self.assertEqual(lint(fenced, base=None), [])

    def test_flags_concrete_values_in_a_rule(self):
        concrete = rules_file(('S1', 'A.', 'Open http://x.test/orders/7 and order #1042, refund 12.34.'),
                              ('S2', 'B.', 'y'))
        found = '\n'.join(lint(concrete, base=None))
        for what in ('a URL', 'a record number', 'a decimal value'):
            self.assertIn(what, found)

    def test_flags_a_quoted_phrase_not_on_the_allowed_list(self):
        quoted = rules_file(('S1', 'A.', 'Show "Partially refunded".'), ('S2', 'B.', 'y'))
        self.assertIn('quotes "Partially refunded"', '\n'.join(lint(quoted, base=None)))

    def test_allows_a_phrase_a_rule_must_quote(self):
        must = rules_file(('S24', 'A.', 'Start with "Read this whole block before you start".'))
        self.assertEqual(lint(must, base=None), [])

    def test_flags_an_eval_tag_for_a_missing_rule(self):
        self.assertIn('evals/c: tagged S9, which no rule has',
                      lint(BASE, tags={'c': ['step-rules', 'S1', 'S9']}))

    def test_coverage_lists_rules_no_case_is_tagged_with(self):
        self.assertEqual(lr.coverage({'r.md': BASE}, {'c': ['S1']}), {'r.md': ['S2']})

    def test_reads_tags_from_a_case_file(self):
        self.assertEqual(lr.read_tags('name: c\ntags: [step-rules, "S15"]\n'), ['step-rules', 'S15'])


if __name__ == '__main__':
    unittest.main()
