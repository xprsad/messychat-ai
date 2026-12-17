#!/usr/bin/env python3
"""MessyChat AI: no proof, no "done". Standard library only."""
import argparse, json, re, shutil, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIR = ROOT / ".tickproof"
TASKS = DIR / "tasks.json"
SECRETS = [
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(-----END [A-Z ]*PRIVATE KEY-----|$)",
    r"\b(sk-[\w-]{8,}|gh[pousr]_\w{16,}|github_pat_\w{16,}|AIza[\w-]{20,}|AKIA[0-9A-Z]{16})",
    r"(?i)bearer\s+[\w.~+/-]{8,}",
    r"(?i)(password|passwd|secret|token|api[_-]?key)[\w-]*[\"']?(\s*[=:]\s*|\s+)[\"']?[^\s\"',]+",
    r"(?<=://)[^/\s:@]+:[^/\s@]+(?=@)",
]

def clean(text):
    for pattern in SECRETS:
        text = re.sub(pattern, "[HIDDEN]", text)
    return text

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def load():
    if not TASKS.exists():
        sys.exit("Run first: python tickproof.py init")
    return json.loads(TASKS.read_text(encoding="utf-8"))

def result(task):
    if task["exit_code"] is None:
        return "UNTESTED"
    return "PROVEN" if task["exit_code"] == 0 else "FAILED"

def save(tasks):
    TASKS.write_text(json.dumps(tasks, indent=2), encoding="utf-8")
    lines = ["# MessyChat AI memory", ""]
    for t in tasks:
        ok = "approved" if t["approved"] else "waiting for OK"
        lines.append(f"- {t['id']}. [{result(t)}] {t['title']} | done when: {t['done']} | {ok}")
    (DIR / "memory.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

def init():
    (DIR / "evidence").mkdir(parents=True, exist_ok=True)
    ignore = DIR / ".gitignore"
    if not ignore.exists():
        ignore.write_text("evidence/\n", encoding="utf-8")
    if not TASKS.exists():
        save([])
    print("MessyChat AI is ready.")

def find(tasks, number):
    for t in tasks:
        if t["id"] == number:
            return t
    sys.exit(f"No task {number}.")

def run_check(tasks, task, command, timeout):
    if not task["approved"]:
        sys.exit("Not approved. Ask the user for OK first.")
    if command[:1] == ["--"]:
        command = command[1:]
    if not command:
        sys.exit("Give a command after --")
    program = shutil.which(command[0]) or command[0]
    try:
        done = subprocess.run([program, *command[1:]], cwd=ROOT, capture_output=True,
                              text=True, errors="replace", timeout=timeout)
        output, code = done.stdout + done.stderr, done.returncode
    except subprocess.TimeoutExpired:
        output, code = f"Stopped after {timeout} seconds.", 124
    except OSError as error:
        output, code = str(error), 127
    proof = {"task": task["id"], "command": clean(subprocess.list2cmdline(command)),
             "output": clean(output)[-20000:], "exit_code": code, "time": now()}
    name = f"task{task['id']}-{datetime.now(timezone.utc):%Y%m%d-%H%M%S-%f}.json"
    (DIR / "evidence").mkdir(exist_ok=True)
    (DIR / "evidence" / name).write_text(json.dumps(proof, indent=2), encoding="utf-8")
    task["exit_code"] = code
    save(tasks)
    print(proof["output"])
    print(f"{result(task)} (exit {code}). Proof: .tickproof/evidence/{name}")
    return 0 if code == 0 else 1

def main():
    parser = argparse.ArgumentParser(description="MessyChat AI")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("init")
    sub.add_parser("status")
    add = sub.add_parser("add-task")
    add.add_argument("title")
    add.add_argument("--done", required=True)
    sub.add_parser("approve").add_argument("id", type=int)
    check = sub.add_parser("run-check")
    check.add_argument("--timeout", type=int, default=120)
    check.add_argument("id", type=int)
    check.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.action == "init":
        return init()
    tasks = load()
    if args.action == "add-task":
        number = len(tasks) + 1
        tasks.append({"id": number, "title": clean(args.title), "done": clean(args.done),
                      "approved": False, "exit_code": None})
        save(tasks)
        print(f"Added task {number}.")
    elif args.action == "status":
        print((DIR / "memory.md").read_text(encoding="utf-8"))
    elif args.action == "approve":
        find(tasks, args.id)["approved"] = True
        save(tasks)
        print(f"Approved task {args.id}.")
    else:
        return run_check(tasks, find(tasks, args.id), args.command, args.timeout)

if __name__ == "__main__":
    sys.exit(main())
