#!/usr/bin/env python3
"""Run: python3 -m unittest scripts/test_skills.py"""
import json, pathlib, re, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPEC_FIELDS = {'name', 'description', 'license', 'compatibility', 'metadata', 'allowed-tools'}


class SkillsTest(unittest.TestCase):
    def each(self):
        for path in sorted(ROOT.glob('skills/*/SKILL.md')):
            _, front, body = path.read_text().split('---\n', 2)
            fields = dict(re.findall(r'^([\w-]+): *(.*)$', front, re.M))
            with self.subTest(skill=path.parent.name):
                yield path.parent, fields, body

    def test_frontmatter_follows_the_agent_skills_spec(self):
        for folder, fields, _ in self.each():
            self.assertLessEqual(set(fields), SPEC_FIELDS)
            self.assertEqual(fields['name'], folder.name)
            self.assertRegex(fields['name'], r'^[a-z0-9]+(-[a-z0-9]+)*$')
            self.assertTrue(1 <= len(fields['description']) <= 1024)
            # Unquoted, a colon and space makes the YAML invalid in strict parsers.
            self.assertNotIn(': ', fields['description'])

    def test_every_referenced_file_is_bundled(self):
        for folder, _, body in self.each():
            for ref in re.findall(r'`(references/[^`]+\.md)`', body):
                self.assertTrue((folder / ref).is_file(), ref)

    def test_text_uses_no_agent_specific_variable(self):
        for folder, _, _ in self.each():
            for path in folder.rglob('*.md'):
                self.assertNotRegex(path.read_text(), r'\$\{?(CLAUDE_|ARGUMENTS)')

    def test_manifests_carry_one_name_and_version(self):
        manifests = [json.loads((ROOT / p).read_text()) for p in
                     ('plugin.json', '.claude-plugin/plugin.json', '.antigravity-plugin/plugin.json')]
        for key in ('name', 'version', 'description'):
            self.assertEqual(len({m[key] for m in manifests}), 1, key)


if __name__ == '__main__':
    unittest.main()
