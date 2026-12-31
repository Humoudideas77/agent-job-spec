#!/usr/bin/env python3
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import agent_job  # noqa: E402


class AgentJobTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_init_creates_both_files(self):
        self.assertEqual(agent_job.cmd_init(self.tmp), 0)
        self.assertTrue((self.tmp / "AGENT_JOB.json").exists())
        self.assertTrue((self.tmp / "AGENT_JOB.md").exists())

    def test_init_refuses_overwrite(self):
        self.assertEqual(agent_job.cmd_init(self.tmp), 0)
        self.assertEqual(agent_job.cmd_init(self.tmp), 1)

    def test_check_fails_on_empty_template(self):
        agent_job.cmd_init(self.tmp)
        self.assertEqual(agent_job.cmd_check(self.tmp), 1)

    def test_check_passes_on_filled_example(self):
        example = ROOT / "examples"
        self.assertEqual(agent_job.cmd_check(example), 0)

    def test_check_fails_when_markdown_diverges(self):
        agent_job.write_pair(
            self.tmp,
            {
                "may_decide": ["a"],
                "needs_human": ["b"],
                "exception_register": [
                    "x -> owner: A; deadline: same day; fallback: manual"
                ],
                "stop_conditions": ["c"],
                "measure_from_day_one": ["d"],
                "freeze_permissions": [],
            },
        )
        md = (self.tmp / "AGENT_JOB.md").read_text(encoding="utf-8")
        (self.tmp / "AGENT_JOB.md").write_text(
            md.replace("- a", "- different"), encoding="utf-8"
        )
        self.assertEqual(agent_job.cmd_check(self.tmp), 1)

    def test_check_fails_when_exception_has_no_named_owner(self):
        agent_job.write_pair(
            self.tmp,
            {
                "may_decide": ["a"],
                "needs_human": ["b"],
                "exception_register": ["something odd happens"],
                "stop_conditions": ["c"],
                "measure_from_day_one": ["d"],
                "freeze_permissions": [],
            },
        )
        self.assertEqual(agent_job.cmd_check(self.tmp), 1)

    def test_exception_register_validation(self):
        good = {
            "exception_register": [
                "x -> owner: A; deadline: same day; fallback: manual"
            ]
        }
        bad = {"exception_register": ["x -> owner: A"]}
        self.assertEqual(agent_job.invalid_exception_items(good), [])
        self.assertEqual(len(agent_job.invalid_exception_items(bad)), 1)

    def test_missing_files_fail(self):
        self.assertEqual(agent_job.cmd_check(self.tmp), 1)


if __name__ == "__main__":
    unittest.main()
