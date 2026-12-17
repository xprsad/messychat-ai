import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

class TickproofTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)

    def py(self, *args):
        return subprocess.run([sys.executable, *map(str, args)], cwd=self.dir,
                              capture_output=True, text=True, stdin=subprocess.DEVNULL)

    def start(self):
        shutil.copy(REPO / "tickproof.py", self.dir)
        self.py("tickproof.py", "init")
        self.py("tickproof.py", "add-task", "fix login", "--done", "test passes")

    def check(self, code):
        return self.py("tickproof.py", "run-check", "1", "--", sys.executable, "-c", code)

    def status(self):
        return self.py("tickproof.py", "status").stdout

    def test_no_approval_means_no_run(self):
        self.start()
        self.assertNotEqual(self.check("pass").returncode, 0)
        self.assertIn("UNTESTED", self.status())

    def test_passed_then_failed(self):
        self.start()
        self.py("tickproof.py", "approve", "1")
        self.check("pass")
        self.assertIn("PROVEN", self.status())
        self.assertEqual(self.check("raise SystemExit(3)").returncode, 1)
        self.assertIn("FAILED", self.status())

    def test_new_chat_reads_memory(self):
        self.start()
        self.py("tickproof.py", "init")
        self.assertIn("fix login", self.status())

    def test_secret_is_hidden(self):
        self.start()
        self.py("tickproof.py", "approve", "1")
        self.check("print('API_KEY=abc123secretvalue')")
        proof = next((self.dir / ".tickproof" / "evidence").iterdir()).read_text()
        self.assertNotIn("abc123secretvalue", proof)
        self.assertEqual(json.loads(proof)["exit_code"], 0)

    def test_existing_agents_md(self):
        agents = self.dir / "AGENTS.md"
        agents.write_text("my rules\n")
        self.py(REPO / "install.py", self.dir)
        self.assertEqual(agents.read_text(), "my rules\n")
        self.py(REPO / "install.py", self.dir, "--append")
        self.py(REPO / "install.py", self.dir, "--append")
        self.assertTrue(agents.read_text().startswith("my rules\n"))
        self.assertEqual(agents.read_text().count("<!-- tickproof -->"), 1)

if __name__ == "__main__":
    unittest.main()
