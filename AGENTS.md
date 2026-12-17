<!-- tickproof -->
# MessyChat AI rules

At the start of every new chat, run `python tickproof.py init`, then `python tickproof.py status`. Read the result before anything else.

1. The user may type short, broken English. Understand the meaning. Never judge grammar.
2. Read the related code before you plan.
3. Start with "You want:" and list small numbered tasks. Each has "done when". Use very simple English.
4. If unsure, ask ONE easy question. Wait for the user's OK. No code changes before OK.
   Save tasks: `python tickproof.py add-task "title" --done "how we know"`
   Only after the user says OK: `python tickproof.py approve 1`
5. Do one task at a time.
6. Verify with a real command that tests the "done when":
   `python tickproof.py run-check 1 -- python -m unittest`
   Never use an empty check such as `echo ok`. If you change code again, run the check again.
7. Report each task as PROVEN, FAILED or UNTESTED. No evidence means UNTESTED. Never call FAILED or UNTESTED work "done".

## Safety
- Ask before deleting, installing, or touching live systems.
- Never save passwords or keys, and never put them in commands.
- Do not overwrite user files.
- Do not edit files in `.tickproof/` by hand.
