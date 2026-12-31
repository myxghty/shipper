# Shipper

[![PyPI](https://img.shields.io/pypi/v/ship-gh)](https://pypi.org/project/ship-gh/)
[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/myxghty/shipper)

Shipper is a CLI tool I made to make committing, creating a repo and hosting simpler. One command checks your project is ready, then publishes it to github and hosts website(if included) on github.

> Install it as **`ship-gh`**, run it as **`ship`**.

## Features
Checks you have a README with enough detail (at least 100 characters) and setup instructions
Checks your README has a screenshot or video
Blocks secrets from being committed
Creates the GitHub repo, pushes, hosts the website and waits until the site is live
Running it again just pushes your new changes

## Try it in 60 seconds
1. Click **Open in Codespaces** above (or install locally, below)
2. In the terminal:
   ```bash
   pip install -e .
   cd demo
   ship check       
   ship --dry-run    
   ```

## How to use

### 1. Install (only one time)
You need **Python 3.10+**, **git** and the **GitHub CLI** (`gh`).
```bash
pipx install ship-gh
gh auth login
```
> No pipx? Use `pip install ship-gh`.

### 2. Go to your project
```bash
cd my-project
```

### 3. Check it
```bash
ship check
```
Runs only the checks, without committing anything:
```
Checking project...
  ✅ README.md found
  ✅ README.md has setup/run instructions
  ⚠️  No screenshot/video in README, reviewers want to see it working
  ✅ index.html found, so GitHub Pages can host this
  ✅ No secrets found
```

### 4. Ship it
```bash
ship
```
`ship` will:
1. Run all the checks. **❌ problems stop it**, and for ⚠️ warnings it asks before continuing.
2. Commit your files.
3. Create a GitHub repo named after the folder and push your code. If the repo already exists, it just pushes.
4. Hosts the website (if there's an `index.html`).
5. Wait until the site is live and print the link.
```
Shipped! https://yourname.github.io/my-project/
```

### Commands
| Command | What it does |
|---|---|
| `ship` | Check, then publish to GitHub + Pages |
| `ship check` | Only run the checks |
| `ship --dry-run` | Show what shipping would do, without changing anything |
| `ship open` | Open the live site (or the repo) in your browser |
| `ship --private` | Publish as a private repo (Pages is skipped) |
| `ship --help` | Show help |

## Limitations
- Commit messages are always "Ship it" rather than stating the change.
- It's still in development, so expect a few bugs.

## AI disclosure
AI was used in assisting for the github commands.

---
Made by [Shesanth M](https://github.com/myxghty)

## Shipped by shipper
Yes even this