#!/usr/bin/env python3
"""Add ProofPass to another project: python install.py path/to/project"""
import subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

def main():
    args = [a for a in sys.argv[1:] if a != "--append"]
    if len(args) != 1 or not Path(args[0]).is_dir():
        sys.exit("Use: python install.py path/to/project [--append]")
    target = Path(args[0]).resolve()
    tool, agents = target / "proofpass.py", target / "AGENTS.md"
    source = (HERE / "proofpass.py").read_bytes()
    rules = (HERE / "AGENTS.md").read_bytes()
    if tool.exists() and tool.read_bytes() != source:
        sys.exit("A different proofpass.py already exists. Nothing changed.")
    if not tool.exists():
        tool.write_bytes(source)
    subprocess.run([sys.executable, str(tool), "init"], check=True)
    if not agents.exists():
        agents.write_bytes(rules)
        print("Added AGENTS.md")
    elif b"<!-- proofpass -->" in agents.read_bytes():
        print("AGENTS.md already has ProofPass rules.")
    else:
        yes = "--append" in sys.argv
        if not yes and sys.stdin.isatty():
            yes = input("Add ProofPass rules at the bottom of AGENTS.md? (y/N) ").lower() == "y"
        if yes:
            with agents.open("ab") as file:
                file.write(b"\n\n" + rules)
            print("Rules added at the bottom. Old text kept.")
        else:
            (target / ".proofpass" / "RULES.md").write_bytes(rules)
            print("AGENTS.md not changed, so rules are NOT active. See .proofpass/RULES.md")
    if (target / "GEMINI.md").exists():
        print("Note: you have GEMINI.md. Check that it does not disagree with ProofPass.")

if __name__ == "__main__":
    main()
