"""Tests for the story plan guardrail; independent of PoC2 application imports."""
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_story_plan.py"
spec = importlib.util.spec_from_file_location("story_plan_guardrail", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

SAMPLE = """# CHK-05 — Test

## Summary

- Goal: test

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | APPROVED |
| Approved by | Project owner, 2026-10-23 |
| Current task | Task 1 |
| Last completed task | Task 1 |
| Last verified tests | `python -m unittest x` — PASS 3 tests |
| Last checkpoint commit | Resolve from git log |
| RED commit | already present |
| Locked tests | none |
| Test model | n/a |
| Code model | n/a |
| Planted fault | n/a |
| Requirements | docs/req/checks.md CHK-R01 |
| Packs v2 | docs/reference/packs2.md at commit abc123 |
| Blockers | None |
| **Exact next action** | Task 2: write test |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| CHK-R01 | CHK-05 | tests/test_checks.py | APPROVED |

## Tasks

### Task 1 — test
- [x] Test exists.

## Work log

- **2026-10-23 / Task 1:** `python -m unittest x` PASS 3 tests. Diff reviewed.
"""


class StoryPlanTest(unittest.TestCase):
    def test_approved_checkpoint_passes(self):
        self.assertEqual([], module.validate_plan(SAMPLE, "checkpoint"))

    def test_missing_next_action_rejected(self):
        changed = SAMPLE.replace("| **Exact next action** | Task 2: write test |", "")
        self.assertIn("Missing/empty checkpoint field: Exact next action", module.validate_plan(changed, "ready"))

    def test_unapproved_plan_cannot_build(self):
        changed = SAMPLE.replace("Plan status | APPROVED", "Plan status | DRAFT")
        self.assertTrue(any("status" in e for e in module.validate_plan(changed, "ready")))

    def test_test_not_run_rejected_for_checkpoint(self):
        changed = SAMPLE.replace("`python -m unittest x` — PASS 3 tests", "Not run")
        self.assertTrue(any("Last verified tests" in e for e in module.validate_plan(changed, "checkpoint")))

    def test_done_must_close_tasks(self):
        changed = SAMPLE.replace("Plan status | APPROVED", "Plan status | DONE").replace("- [x] Test exists.", "- [ ] Test exists.")
        self.assertTrue(any("Unchecked" in e for e in module.validate_plan(changed, "done")))

    def test_closed_stories_do_not_need_a_test_lock(self):
        impl = SCRIPT.parents[1] / "impl"
        for path in sorted(impl.glob("*.md")):
            if path.name == "README.md":
                continue
            self.assertEqual([], module.validate_plan(path.read_text(encoding="utf-8"), "done"), path.name)

    def test_story_ids_with_a_digit_count_as_requirement_rows(self):
        changed = SAMPLE.replace("| CHK-R01 |", "| ARCH2-R01 |")
        self.assertEqual([], module.validate_plan(changed, "draft"))

    def test_template_is_draft_only(self):
        template = (SCRIPT.parents[1] / "plan" / "TEMPLATE.md").read_text()
        self.assertEqual([], module.validate_plan(template, "draft"))
        self.assertTrue(module.validate_plan(template, "ready"))

    def test_locked_step_accepts_one_model_family(self):
        changed = self.locked_sample(test_model="Grok", code_model="Grok")
        self.assertEqual([], module.validate_plan(changed, "checkpoint"))

    def test_locked_step_accepts_two_families_and_a_full_hash(self):
        self.assertEqual([], module.validate_plan(self.locked_sample(), "checkpoint"))

    def test_locked_step_accepts_a_recorded_family_waiver_without_requiring_one(self):
        changed = self.locked_sample(test_model="Grok", code_model="Grok")
        changed = changed.replace(
            "| Code model | Grok |",
            "| Code model | Grok |\n| Family waiver | Maintainer, 2026-12-14. Other-model quota empty. |",
        )
        self.assertEqual([], module.validate_plan(changed, "checkpoint"))

    def test_locked_step_rejects_missing_model_names(self):
        changed = self.locked_sample(test_model="n/a", code_model="Grok")
        errors = module.validate_plan(changed, "checkpoint")
        self.assertIn("Record the test writer's model family and the code writer's model family", errors)

    def test_locked_step_rejects_a_short_hash_and_an_unsafe_path(self):
        short = self.locked_sample(red="abc1234", locked="../tests/test_checks.py")
        errors = module.validate_plan(short, "checkpoint")
        self.assertTrue(any("40-character" in error for error in errors))
        self.assertTrue(any("latest locked test commit" in error for error in errors))
        self.assertTrue(any("inside the repository" in error for error in errors))

    def test_locked_files_must_match_the_red_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "tests" / "test_story.py"
            path.parent.mkdir()
            path.write_text("def test_missing():\n    assert False\n")
            subprocess.run(["git", "init", "-b", "main"], cwd=root, check=True, capture_output=True)
            subprocess.run(["git", "add", "tests/test_story.py"], cwd=root, check=True, capture_output=True)
            subprocess.run(
                ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test", "commit", "-m", "red"],
                cwd=root,
                check=True,
                capture_output=True,
            )
            commit = subprocess.run(
                ["git", "rev-parse", "HEAD"], cwd=root, check=True, capture_output=True, text=True
            ).stdout.strip()
            self.assertEqual([], module.git_lock_errors(root, commit, ["tests/test_story.py"]))
            path.write_text("def test_missing():\n    assert True\n")
            errors = module.git_lock_errors(root, commit, ["tests/test_story.py"])
            self.assertTrue(any(commit in error for error in errors))

    def test_replacement_red_lock_is_accepted_when_the_plan_records_the_new_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "tests" / "test_story.py"
            path.parent.mkdir()
            path.write_text("def test_missing():\n    assert False  # observation waits on the wrong event\n")
            subprocess.run(["git", "init", "-b", "main"], cwd=root, check=True, capture_output=True)
            subprocess.run(["git", "add", "tests/test_story.py"], cwd=root, check=True, capture_output=True)
            subprocess.run(
                ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test", "commit", "-m", "red"],
                cwd=root,
                check=True,
                capture_output=True,
            )
            original = subprocess.run(
                ["git", "rev-parse", "HEAD"], cwd=root, check=True, capture_output=True, text=True
            ).stdout.strip()
            path.write_text("def test_missing():\n    assert False  # observation waits until the script finishes\n")
            subprocess.run(["git", "add", "tests/test_story.py"], cwd=root, check=True, capture_output=True)
            subprocess.run(
                ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test", "commit", "-m", "replacement red"],
                cwd=root,
                check=True,
                capture_output=True,
            )
            replacement = subprocess.run(
                ["git", "rev-parse", "HEAD"], cwd=root, check=True, capture_output=True, text=True
            ).stdout.strip()
            self.assertNotEqual(original, replacement)
            self.assertTrue(module.git_lock_errors(root, original, ["tests/test_story.py"]))
            self.assertEqual([], module.git_lock_errors(root, replacement, ["tests/test_story.py"]))
            self.assertEqual(
                [],
                module.validate_plan(self.locked_sample(red=replacement), "checkpoint"),
            )

    def locked_sample(self, red="0123456789abcdef0123456789abcdef01234567", locked="tests/test_checks.py", test_model="Composer", code_model="Opus"):
        changed = SAMPLE
        changed = changed.replace("| RED commit | already present |", f"| RED commit | {red} |")
        changed = changed.replace("| Locked tests | none |", f"| Locked tests | {locked} |")
        changed = changed.replace("| Test model | n/a |", f"| Test model | {test_model} |")
        changed = changed.replace("| Code model | n/a |", f"| Code model | {code_model} |")
        changed = changed.replace(
            "| Planted fault | n/a |",
            "| Planted fault | `python -m unittest tests.test_checks` — FAILED after one planted fault; reverted |",
        )
        return changed


if __name__ == "__main__":
    unittest.main()
