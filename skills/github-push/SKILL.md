---
name: github-push
description: Use this skill whenever the user wants to push a project to GitHub, upload code to GitHub, create a GitHub repo, or says things like "push to GitHub", "upload to GitHub", "create a repo". Always use this skill for any GitHub upload/push/repo creation task.
---

# Skill: github-push

Automates the full workflow of pushing a local project to GitHub safely.

---

## Step 1 — Security Scan

Before doing anything, scan all project files for hardcoded secrets:
- Search for patterns: `api_key`, `api_secret`, `token`, `password`, `secret`, `private_key`, `access_key`, `AUTH_`, `Bearer `, `sk-`, `ghp_`, `glpat-`
- Check `.env` files, config files, source files
- If any hardcoded secret is found: **STOP immediately**, show the file and line, warn the user, and do not proceed until they confirm the issue is resolved.

---

## Step 2 — Detect Language / Framework

Detect from project files:
- `requirements.txt` / `*.py` → Python
- `package.json` / `*.js` / `*.ts` → Node.js / JavaScript
- `*.java` / `pom.xml` / `build.gradle` → Java
- `*.cs` / `*.csproj` → C#
- `*.go` / `go.mod` → Go
- `*.rs` / `Cargo.toml` → Rust
- `*.cpp` / `*.c` / `CMakeLists.txt` → C/C++
- Multiple → list all detected

---

## Step 3 — Auto-generate .gitignore if missing

If `.gitignore` does not exist, create one based on detected language. Examples:

**Python:**
```
__pycache__/
*.py[cod]
*.pyo
.env
.venv/
venv/
env/
*.egg-info/
dist/
build/
.pytest_cache/
*.log
```

**Node.js:**
```
node_modules/
dist/
build/
.env
.env.local
*.log
npm-debug.log*
yarn-error.log*
.DS_Store
```

Always add to any .gitignore:
```
.env
.env.*
*.key
*.pem
*secret*
*password*
```

---

## Step 4 — Auto-generate README.md if missing

If `README.md` does not exist, create one in **English** by inferring from the codebase:
- **Project name**: from folder name (convert to Title Case)
- **Description**: infer from main files, entry points, comments
- **Requirements**: from `requirements.txt`, `package.json`, etc.
- **Usage**: from main scripts, CLI args, entry points

Template:
```markdown
# <Project Name>

<Short description inferred from code>

## Requirements

<List from dependency files>

## Installation

```bash
# Clone the repo
git clone https://github.com/<github-username>/<repo-name>
cd <repo-name>

# Install dependencies
<language-specific install command>
```

## Usage

```bash
<inferred usage command>
```

## License

MIT
```

---

## Step 5 — Ask the User

Ask the user for these three things (suggest defaults in brackets):

1. **Repo name** — suggest kebab-case from folder name (e.g. `my-project-name`)
2. **Visibility** — public or private? (default: private)
3. **Short description** — one sentence about the project

Do not proceed until the user answers.

---

## Step 6 — Initialize Git

Use Python subprocess with `cwd` set to the project folder for ALL git/gh commands.

First, remove lock files if they exist:
```python
import os
lock_files = [".git/config.lock", ".git/index.lock"]
for lf in lock_files:
    full_path = os.path.join(project_folder, lf)
    if os.path.exists(full_path):
        os.remove(full_path)
        print(f"Removed lock file: {lf}")
```

Then initialize git if not already a repo:
```python
import subprocess, os

def run(cmd, cwd):
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Command failed: {cmd}\n{result.stderr}")
    return result.stdout.strip()

project_folder = r"C:\path\to\project"  # set to actual folder

# Init if needed
if not os.path.exists(os.path.join(project_folder, ".git")):
    run(["git", "init"], cwd=project_folder)

# Set the identity for this repo (noreply address keeps the private e-mail out of the history)
github_username = run(["gh", "api", "user", "--jq", ".login"], cwd=project_folder)
run(["git", "config", "user.name", github_username], cwd=project_folder)
run(["git", "config", "user.email", f"{github_username}@users.noreply.github.com"], cwd=project_folder)

# Set default branch to main
run(["git", "checkout", "-b", "main"], cwd=project_folder)
```

---

## Step 7 — Create GitHub Repo

Use the GitHub CLI (`gh`) from PATH. Get the account name once with `gh api user --jq .login`; below it is `<github-username>`.

```python
import shutil
GH = shutil.which("gh")
if GH is None:
    raise RuntimeError("GitHub CLI (gh) not found")
github_username = run([GH, "api", "user", "--jq", ".login"], cwd=project_folder)

visibility_flag = "--public" if visibility == "public" else "--private"

run(
    [GH, "repo", "create", repo_name,
     visibility_flag,
     "--description", description,
     "--source", ".",
     "--remote", "origin",
     "--push"],
    cwd=project_folder
)
```

If repo already exists on GitHub, just add remote and push:
```python
run(["git", "remote", "add", "origin",
     f"https://github.com/{github_username}/{repo_name}.git"],
    cwd=project_folder)
```

---

## Step 8 — Stage, Commit, Push

```python
# Stage all
run(["git", "add", "-A"], cwd=project_folder)

# Generate commit message in English
# Format: "Initial commit: <project description>"
commit_msg = f"Initial commit: {description}"

run(["git", "commit", "-m", commit_msg], cwd=project_folder)

# Push to main
run(["git", "push", "-u", "origin", "main"], cwd=project_folder)
```

If `--push` flag was already used in `gh repo create`, skip the push step.

---

## Step 9 — Show Summary

Print a summary in English:
```
╔══════════════════════════════════════════╗
║         GITHUB PUSH COMPLETE             ║
╠══════════════════════════════════════════╣
║ Repo URL  : https://github.com/<github-username>/<repo-name>
║ Visibility: public / private
║ Branch    : main
║ Files     : <count> files staged
║ Commit    : <short hash> - <commit message>
╚══════════════════════════════════════════╝
```

---

## Error Handling

| Error | Action |
|-------|--------|
| Secret found in files | STOP, show file+line, ask user to fix |
| `gh` not found | Tell the user to install the GitHub CLI from https://cli.github.com |
| Repo already exists on GitHub | Ask user: overwrite remote or push to existing? |
| Git lock files present | Make sure no git process is running, then remove and retry |
| Authentication failure | Ask the user to run `gh auth login` |
| Push rejected (non-fast-forward) | Run `git pull --rebase origin main` then retry push |

---

## Notes

- All output and commit messages must be in **English**
- Always use `cwd=project_folder` in subprocess calls — never `cd` in shell
- Never `git push --force` without explicit user confirmation
- `user.name` is the GitHub account name and `user.email` its noreply address, so that no private e-mail address ends up in the history
