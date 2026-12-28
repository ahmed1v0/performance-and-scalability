#!/usr/bin/env python3
"""Check that skill routing, checklist IDs and bundled references stay complete."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "SKILL.md"
REFERENCES = ROOT / "references"


class SkillStructureTests(unittest.TestCase):
    def test_name_and_compact_entrypoint(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: performance-and-scalability\n"))
        self.assertIn("\ndescription: ", text)
        self.assertLess(len(text.splitlines()), 500)

    def test_all_direct_references_exist_and_are_routed(self):
        text = SKILL.read_text(encoding="utf-8")
        linked = set(re.findall(r"\]\((references/[^)]+)\)", text))
        actual = {path.relative_to(ROOT).as_posix() for path in REFERENCES.glob("*.md")}
        self.assertEqual(linked, actual)

    def test_original_concepts_present_once(self):
        ids = [
            int(identifier)
            for path in REFERENCES.glob("*.md")
            for identifier in re.findall(r"^## (\d\d) — ", path.read_text(encoding="utf-8"), re.M)
        ]
        self.assertEqual(sorted(ids), list(range(1, 32)))

    def test_advanced_control_ids_present_once(self):
        text = (REFERENCES / "advanced-workloads.md").read_text(encoding="utf-8")
        ids = [int(identifier) for identifier in re.findall(r"^## A(\d\d) — ", text, re.M)]
        self.assertEqual(ids, list(range(1, 13)))

    def test_both_evaluators_have_usage_and_tests(self):
        for script, reference in (
            ("compare_metrics", "metric-comparison.md"),
            ("compare_campaign", "campaign-evaluator.md"),
        ):
            with self.subTest(script=script):
                usage = (REFERENCES / reference).read_text(encoding="utf-8")
                self.assertIn(f"scripts/{script}.py", usage)
                self.assertTrue((ROOT / "scripts" / f"{script}.py").is_file())
                self.assertTrue((ROOT / "scripts" / f"test_{script}.py").is_file())


if __name__ == "__main__":
    unittest.main()
