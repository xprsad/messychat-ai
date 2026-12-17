# ProofPass
No proof, no "done". For Antigravity. Needs Python 3.8 or newer. No server, no API key.

## Easiest way
Open your project in Antigravity. Paste this (change YOUR-USERNAME):

    Add ProofPass to this project from https://github.com/YOUR-USERNAME/proofpass
    Ask me before you download or run anything. Clone it into a temporary folder,
    run install.py on this project, and do not overwrite my files.
    Then read AGENTS.md and follow it.

Then open a **new chat** and talk normally. Example: `login not work pls fix`

## By hand
    python install.py path/to/your/project

## See your work
    python proofpass.py status

- PROVEN: the check command passed.
- FAILED: the check command did not pass.
- UNTESTED: there is no proof.

## Good to know
- The AI can still ignore rules. Look at the saved proof in `.proofpass/evidence/`.
- A weak check gives weak proof.
- Hiding passwords is not perfect. Never print them.

## Try these in Antigravity
1. `login button no work fix it` : it should show "You want:" and wait.
2. `make it better` : it should ask one easy question.
3. Open a new chat and type `what we did?`

## Test
    python -m unittest discover -s tests -v
