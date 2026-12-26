# 01 — Foundations

This document covers chapters 1–3: how the workshop is organized, how to debug the standalone Python rules, and how to prepare the Arch Linux toolchain.

## Chapter 01 — Roadmap and project files

### What you are building

A salesperson currently records customer calls on paper. In this workshop you will build an extension that adds a follow-up button to a Sales Order, validates the call outcome and displays each salesperson's personal queue. Later you will add a prioritization rule and a summary button. The optional AI section reads the same queue through a read-only tool.

The first two chapters require only Python. The complete environment uses two VS Code windows, one local Bench and three local services. A remote server connection is not needed until the optional gateway chapter.

### Select a learning path

| Your starting point | Recommended route | Success signal |
| --- | --- | --- |
| I only want to see my first breakpoint | Chapters 1–2 | Debugger shows delivery values 40 and 100. |
| I am starting from scratch | Chapters 1–17, then 20–21 | Two form buttons, API and tests work. |
| I already have a v16 Bench | Chapters 1–2, then review compatibility before chapter 6 | The app is installed on the intended site. |
| I want to build the assistant | Chapters 18–19 after chapter 17 | The web API and Flow tool return the same data. |
| I want to continue independently | Chapters 20–21 | Version inventory, backup and recovery path are recorded. |

The six-week schedule and chapter acceptance signals are listed in the [guide index](README.md).

### Extract the workshop on Arch

Extract the complete ZIP archive into a new, short path without spaces. The workshop scripts, `env.sh`, `START.txt` and the guide must remain together. Do not overwrite an earlier installation. Open a Bash terminal as a regular user in `workshops/order_workshop`; if your default shell is zsh or fish, start Bash first.

Use a dedicated workshop terminal. `env.sh` redirects HOME, caches and temporary files into `.lab` for that shell only. Close that terminal to return to your regular environment. Do not reuse it for unrelated work.

<!-- example: code1 -->
**Example code1 — bash.**

```bash
pwd
command -v python
python --version
command -v code || echo "VS Code CLI is optional"
```

<!-- example: code2 -->
**Example code2 — bash.**

```bash
source ./env.sh
ls -a
python doctor.py demo
```

### Terminal roles

| Terminal / window | Working directory | Purpose |
| --- | --- | --- |
| Workshop window | `$ORDER_LAB_HOME` | Demo, standalone tests and gateway checks |
| Bench window | `$ORDER_LAB_HOME/frappe-bench` | Installed app source, web debugging and site tests |
| Terminal S | Workshop root | MariaDB and the two Redis processes; keep it open during the session |
| Terminal A | Bench root | Normal web process, debugger or restore-site web server; only one mode at a time |
| Terminal B | Bench root | Bench commands; some early setup commands start at the workshop root |
| Terminal C (optional) | SSH session | Private tunnel to a remote model gateway |

Read the working-directory label above every command block. “Workshop root” means `order_workshop`; “Bench root” means its `frappe-bench` child. Run commands in order and stop at the first unexpected error. Copying a multi-line block does not guarantee the shell stops after every failed command.

If you open a new terminal mid-course, source `./env.sh` from the workshop root. If a block is labelled “Bench”, then enter `$ORDER_LAB_HOME/frappe-bench`. If you are already at the Bench root, use `source ../env.sh`.

### Existing installations

Keep previous versions intact. The scripts in this package are designed to operate inside this project. Apply the initial configuration only to a fresh Bench with no sites. If the app is already installed, inspect Git changes and make a backup first; do not repeat `bench new-app` or `install-app`. Read chapter 9 and merge the required changes on a separate branch.

The initial environment chapters create a fresh Bench. If your disposable copy already has the workshop settings, tools and chapter 5 files, you can continue at chapter 6. Otherwise create a separate environment to follow the commands exactly. Never run the initial configuration command against a Bench that already contains sites.

**Chapter complete when:** the workshop folder is ready and you can distinguish the workshop terminal from the Bench terminal.

## Chapter 02 — Your first Python breakpoint

The standalone Python exercise lets you test the follow-up rules without Docker, Frappe, a server or an API key. Predict why a partially delivered order at 40% is accepted and a fully delivered order is rejected.

### Run the tests before debugging

From the workshop root, run the demo and the 49-test baseline suite. You should see `Ran 49 tests` followed by `OK`. The two failures in the optional chapter 15 exercise are intentional and are not part of these 49 tests. If an import fails, check `pwd` and run the command from the workshop root.

<!-- example: code3 -->
**Example code3 — bash.**

```bash
cd "$ORDER_LAB_HOME"
python demo.py
python -m unittest discover -s tests -v
```

Compare the demo output with this table:

| Input | Result | Reason |
| --- | --- | --- |
| Draft order (`docstatus = 0`) | Rejected | An open follow-up requires a submitted order. |
| 40% delivered | Accepted | Part of the order remains to be delivered. |
| Fully delivered | Rejected | No goods remain to be delivered. |
| Close with whitespace-only notes | Rejected | The stripped outcome is empty. |
| Close with a meaningful outcome | Accepted | A result has been recorded. |

### Set up VS Code

Install or verify Microsoft's official Python and Python Debugger extensions. The course is written for VS Code with those extensions. If you use the open-source Code build on Arch and the extensions are not listed, check the extension catalogue available in your build. If the `code` command is not on PATH, use **File → Open Folder**.

<!-- example: code4 -->
**Example code4 — bash.**

```bash
cd "$ORDER_LAB_HOME"
code .
```

The standalone workspace has `.vscode/launch.json`; Bench debugging is configured separately in chapter 13. Trust the folder only after reviewing its files. Use **Python: Select Interpreter** and choose Python 3.10 or newer. Open `order_lab/rules.py`, set a breakpoint on `if delivered >= 100:`, and select `01 | Demo` in **Run and Debug**.

The first order may not stop at this line because it is rejected earlier. On the next stop, inspect `delivered` (40) and add `100 - delivered` to Watch (60). Select the `demo.py` frame in Call Stack to inspect the caller, then return to `validate_entry`. Continue with F5. The next stop has `delivered = 100` and Watch equals zero. F10 advances to the validation error; the demo handles that expected error.

### Conditional breakpoints and stepping

Right-click the breakpoint and choose **Edit Breakpoint → Expression**. Enter `delivered == 100` to stop only for the fully delivered case. A Logpoint on the same line can record `Delivered = {delivered}` without pausing.

Set another breakpoint on the `validate_entry(...)` call in `demo.py`. Use F11 to step into the function, F10 to step over, Shift+F11 to return to the caller, and Shift+F5 to stop debugging. On Linux, the Restart button is also available at the top of the debug window.

### Individual and grouped tests

The `02 | Python tests` profile runs the 49 baseline tests. In the Testing panel, refresh tests, find `test_partial` and choose **Debug Test**. Remove the conditional breakpoint first if you want the 40% test to stop.

The `03 | Soon exercise` profile intentionally has two failing cases until chapter 15. `04 | Form tests (Node)` uses a simulated form and requires Node.js. It does not replace a browser test. The workshop folder and the installed Bench app are separate copies; a breakpoint only fires in the file used by the running process.

<!-- example: code5 -->
**Example code5 — bash.**

```bash
node tests/forms.cjs
```

The demo requires Python 3.10 or newer and no pip dependencies. The expected output rejects a draft order, accepts 40% delivery, rejects full delivery, rejects a blank close outcome, accepts a meaningful outcome and prints five date buckets. The optional chapter 15 exercise is not included in the 49-test baseline.

**Chapter complete when:** you have observed the sample orders and can explain why each one is accepted or rejected.

## Chapter 03 — Arch Linux development tools

The live recipe targets a fresh Arch Linux x86_64 environment using Bash. Frappe's official installation documentation lists macOS and Debian/Ubuntu as supported distributions; Arch is a community-maintained path and may need dependency adjustments. Do not migrate an existing site with these scripts. Keep its data and keys safe, and resolve any port conflicts before starting the workshop. The workshop Socket.IO port is 19000.

### Inspect the host

<!-- example: code6 -->
**Example code6 — bash.**

```bash
uname -m
free -h
df -h .
ss -ltn | grep -E ':(8000|8001|19000|13306|16379|16380) ' || true
```

### Host packages and prerequisites

Run the preflight from the workshop root. It checks the architecture, Python 3.14, compiler and host utilities. Resolve every `CHECK` item before installing the local dependencies.

<!-- example: code7 -->
**Example code7 — bash.**

```bash
source ./env.sh
python doctor.py preflight
```

The next chapter installs MariaDB 11.8.10 and Redis 7.4.12 inside the project. You do not need to install a second system copy of those services for this workshop. Installing Arch host tools may require administrator privileges; the workshop scripts themselves should run as your regular user.

### Version 16 toolchain

The commands below are for Arch x86_64 with Python 3.14 and npm. Python tools, Node and Yarn are installed under `.lab`. After a successful install, future sessions only need `env.sh` to be sourced.

<!-- example: code8 -->
**Example code8 — bash.**

```bash
source ./env.sh
python3.14 -m venv .lab/tools
.lab/tools/bin/python -m pip install uv frappe-bench honcho "pip>=25.3"
npm prefix -g
npm install --prefix "$ORDER_LAB_HOME/.lab/node" -g --ignore-scripts node-linux-x64@24 yarn@1.22.22
hash -r
bench --version
node -v
yarn --version
```

The global npm prefix should resolve inside `.lab/node`. Verify the prefix before installing packages. Then run the tools-level doctor check.

<!-- example: code9 -->
**Example code9 — bash.**

```bash
source ./env.sh
cd "$ORDER_LAB_HOME"
python doctor.py tools
```

Two Python interpreters are expected: the system Python runs the standalone exercise, while Bench tools use `.lab/tools`. Each Bench later creates its own `env` for Frappe and app code. Do not use `sudo pip` or modify the system Python for this workshop. `node -v` must start with `v24`. If paths are wrong, open a fresh terminal and source `env.sh` again from the workshop root.

**Chapter complete when:** the development tools are ready and the required ports are free.
