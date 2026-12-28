import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch


openai_module = types.ModuleType("openai")
openai_module.OpenAI = type(
    "OpenAI",
    (),
    {"__init__": lambda self, *args, **kwargs: None, "models": None},
)
sys.modules.setdefault("openai", openai_module)

import code_agent


class CodeAgentSafetyTests(unittest.TestCase):
    def test_run_cmd_blocks_shell_operators(self):
        result = code_agent.run_cmd("echo safe && echo unsafe")
        self.assertIn("Blocked shell operators", result)

    def test_run_cmd_blocks_destructive_git_reset(self):
        result = code_agent.run_cmd("git reset --hard")
        self.assertIn("Blocked unsafe command", result)

    def test_write_file_rejects_outside_repository(self):
        with tempfile.TemporaryDirectory() as directory:
            outside = str(Path(directory) / "outside.txt")
            result = code_agent.write_file(outside, "test")
            self.assertIn("outside the repository", result)

    def test_write_file_honors_dry_run(self):
        with patch.object(code_agent, "DRY_RUN", True):
            result = code_agent.write_file("test-output.txt", "test")
            self.assertIn("DRY-RUN", result)

    def test_mutating_tool_requires_confirmation(self):
        agent = code_agent.CodeImprovementAgent()
        agent.confirmed_mutations = {"analyze the repository"}
        result = agent._guard_mutating_tool("write_file", {"path": "x.txt", "content": "x"})
        self.assertIn("no explicit confirmation", result)

    def test_mutating_tool_accepts_explicit_confirmation(self):
        agent = code_agent.CodeImprovementAgent()
        agent.confirmed_mutations = {"yes, apply the proposed change"}
        result = agent._guard_mutating_tool("write_file", {"path": "x.txt", "content": "x"})
        self.assertEqual("", result)

    def test_create_branch_rejects_invalid_name(self):
        with patch.object(code_agent, "is_git_repo", return_value=True):
            result = code_agent.create_branch("../outside")
            self.assertEqual("Invalid branch name.", result)


if __name__ == "__main__":
    unittest.main()
