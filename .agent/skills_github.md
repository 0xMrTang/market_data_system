---
name: github-operations
description: Using GitHub CLI (gh) to initialize, configure, and push local projects to GitHub. Covers authentication, .gitignore setup, and repository creation.
---

# GitHub Operations Skill

## When to use this skill

Use this skill when you need to:
- Link a local project to a new GitHub repository.
- Authenticate with GitHub using the CLI.
- Set up a standard `.gitignore` for Python/Data projects.
- Create and push to a remote repository in one step.

## Core Workflow: Uploading to GitHub

### 1. Authentication
Check if the user is already logged in:
```bash
gh auth status
```
If not logged in, run:
```bash
gh auth login
```
Follow the browser-based login flow.

### 2. Prepare Local Repository
Before uploading, ensure sensitive or large binary files (like `.db`, `venv/`) are excluded.

#### Create `.gitignore` (Python Example)
```bash
cat <<EOF > .gitignore
venv/
__pycache__/
*.pyc
.pytest_cache/
*.db
.DS_Store
.env
EOF
```

#### Initialize and Commit
```bash
git init
git add .
git commit -m "initial commit"
```

### 3. Create and Push to GitHub
Use the `gh repo create` command to create the remote repository and push the local content simultaneously.

```bash
gh repo create <repo_name> --public --source=. --remote=origin --push
```
- Replace `<repo_name>` with your desired repository name.
- Use `--private` instead of `--public` for private repositories.

---

## Dependency Management Integration
Before pushing, it is best practice to define project dependencies.

### For `uv` Projects
Create `pyproject.toml`:
```toml
[project]
name = "project-name"
version = "0.1.0"
dependencies = [
    "pandas",
    "pydantic",
    "sqlalchemy>=2.0",
]
```

### For standard pip
Create `requirements.txt`:
```bash
pip freeze > requirements.txt
```

## Quick Reference Commands

| Action | Command |
|--------|---------|
| Login | `gh auth login` |
| Logout | `gh auth logout` |
| Create Repo | `gh repo create <name> --source=. --push` |
| Clone Repo | `gh repo clone <owner>/<repo>` |
| Repo List | `gh repo list` |
| View Origin | `git remote -v` |
