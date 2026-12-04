## Shipper
Shipper is a CLI tool I created to make commiting/creating a repo/hosting simplier and easier. The unique features include checking for a readme, making sure readme has atleast over 200 letters, making sure no secrets such as .env are also commited and with shipper there will be no need for checking and commiting manually.

## Cons of shipper
Shipper cannot write commit messages so they just come out as "ship it" rather than actually stating the change.
It's still in development so Im expecting a few several errors 
That's about it for shipper everything else shipper takes care of it

## How to use
### 1. Install (one time)

You need **Python 3.10+**, **git**, and the **GitHub CLI** (`gh`).

```bash
pipx install git+https://github.com/myxghty/shipper
gh auth login        
```

> No pipx? replace pipx with pip

### 2. Go to your project

```bash
cd my-project
```

### 3. Check it

```bash
ship check
```

runs only the checks without commiting:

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
4. Turn on GitHub Pages (if there's an `index.html`).
5. Wait until the site is live and print the link.

```
Shipped! https://yourname.github.io/my-project/
```

### Commands

| Command | What it does |
|---|---|
| `ship` | Check, then publish to GitHub + Pages |
| `ship check` | Only run the checks |
| `ship open` | Open the live site (or the repo) in your browser |
| `ship --private` | Publish as a private repo (Pages is skipped) |
| `ship --help` | Show help |

## Try it in seconds
1. Click **Open in Codespaces** below
2. In the terminal:
   ```bash
   pip install -e .
   cd demo
   ship check        
   ship --dry-run   
   ```
[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/myxghty/shipper)

## AI Disclosue
AI was used in assissting for the making of the git commands.

Made by [Shesanth M](https://github.com/myxghty)