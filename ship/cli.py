import argparse
import re
import shutil
import subprocess
import time
import urllib.request
import webbrowser
from pathlib import Path

from rich.console import Console
from rich.markup import escape

console = Console()
icons = {"ok": "✅", "warn": "⚠️ ", "fail": "❌"}
colors = {"ok": "green", "warn": "yellow", "fail": "red"}


# ---------- helpers ----------

def run(cmd, check=True):
    """Run a command like ["git", "status"] and return its output."""
    result = subprocess.run(cmd, capture_output=True, text=True)
    if check and result.returncode != 0:
        raise RuntimeError(f"`{' '.join(cmd)}` failed:\n{result.stderr.strip()}")
    return result.stdout.strip()


def basic_check():
    if not shutil.which("git") or not shutil.which("gh"):
        console.print("[red]❌ git and gh must be installed.[/]")
        return False
    if subprocess.run(["gh", "auth", "status"], capture_output=True).returncode != 0:
        console.print("[red]❌ Not logged in. Run: gh auth login[/]")
        return False
    return True


# ---------- publishing ----------

def commit_everything(folder: Path):
    if not (folder / ".git").exists():
        run(["git", "init"])
    run(["git", "add", "-A"])
    if run(["git", "status", "--porcelain"]):
        run(["git", "commit", "-m", "Ship it"])
    run(["git", "branch", "-M", "main"])


def push_to_github(folder: Path, private: bool):
    remotes = run(["git", "remote"], check=False)
    if "origin" in remotes.split():
        run(["git", "push", "-u", "origin", "main"])
    else:
        name = folder.name.lower().replace(" ", "-")
        visibility = "--private" if private else "--public"
        run(["gh", "repo", "create", name, visibility, "--source", ".", "--push"])
    return run(["gh", "repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner"])


def host_pages(full_name: str):
    result = subprocess.run(
        ["gh", "api", "-X", "POST", f"repos/{full_name}/pages",
         "-f", "source[branch]=main", "-f", "source[path]=/"],
        capture_output=True, text=True,
    )
    # 409 = Pages is already enabled, which is fine
    if result.returncode != 0 and "409" not in result.stderr:
        raise RuntimeError(f"Couldn't enable Pages:\n{result.stderr.strip()}")
    return run(["gh", "api", f"repos/{full_name}/pages", "--jq", ".html_url"])


def wait(url: str, timeout=180):
    start = time.time()
    while time.time() - start < timeout:
        try:
            if urllib.request.urlopen(url, timeout=10).status == 200:
                return True
        except Exception:
            pass
        time.sleep(5)
    return False


def open_site():
    try:
        full_name = run(["gh", "repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner"])
    except RuntimeError:
        console.print("[red]❌ This folder isn't on GitHub yet. Run `ship` first.[/]")
        return
    pages = subprocess.run(["gh", "api", f"repos/{full_name}/pages", "--jq", ".html_url"],
                           capture_output=True, text=True)
    url = pages.stdout.strip() if pages.returncode == 0 else f"https://github.com/{full_name}"
    console.print(f"Opening {escape(url)}")
    webbrowser.open(url)


# ---------- checks ----------

def check_readme_exists(folder: Path):
    readme = folder / "README.md"
    if readme.exists():
        return ("ok", "README.md found")
    return ("fail", "No README.md, so add one before shipping")


def check_readme_length(folder: Path):
    readme = folder / "README.md"
    if not readme.exists():
        return ("fail", "No README.md, so add one before shipping")
    content = readme.read_text(encoding="utf-8")
    if len(content) < 100:
        return ("fail", "README.md is too short, so add more content before shipping")
    return ("ok", "README.md length is sufficient")


def check_readme_instructions(folder: Path):
    readme = folder / "README.md"
    if not readme.exists():
        return ("fail", "No README.md, so add one before shipping")
    lower = readme.read_text(encoding="utf-8").lower()
    keywords = ["setup", "install", "how to run", "usage", "getting started"]
    if any(word in lower for word in keywords):
        return ("ok", "README.md has setup/run instructions")
    return ("warn", "No setup instructions in README, so tell people how to run it")


def check_media(folder: Path):
    readme = folder / "README.md"
    if not readme.exists():
        return ("fail", "No README.md")
    lower = readme.read_text(encoding="utf-8").lower()
    markers = ["![", ".png", ".jpg", ".gif", ".mp4", ".webm", "user-attachments", "youtube.com", "youtu.be"]
    if any(m in lower for m in markers):
        return ("ok", "README shows a screenshot or video")
    return ("warn", "No screenshot/video in README, reviewers want to see it working")


def check_hostable(folder: Path):
    if (folder / "index.html").exists():
        return ("ok", "index.html found, so GitHub Pages can host this")
    return ("warn", "No index.html, so GitHub Pages won't have a page to show")


def check_safety(folder: Path):
    skip = {".git", "node_modules", "venv", ".venv", "__pycache__","demo"}
    secrets = {
        "Google/Firebase API key": r"AIza[0-9A-Za-z_\-]{35}",
        "OpenAI key": r"sk-[A-Za-z0-9_\-]{20,}",
        "GitHub token": r"gh[pousr]_[A-Za-z0-9]{36,}",
        "AWS access key": r"AKIA[0-9A-Z]{16}",
        "Private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    }
    problems = []

    for path in folder.rglob("*"):
        rel = path.relative_to(folder)
        if any(skip_dir in rel.parts for skip_dir in skip):
            continue
        if not path.is_file():
            continue
        if path.name == ".env" or (path.name.startswith(".env.") and path.name != ".env.example"):
            problems.append(f".env file: {rel}")
            continue
        if path.stat().st_size > 1_000_000:
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for name, pattern in secrets.items():
            if re.search(pattern, content):
                problems.append(f"{name} in {rel}")

    if problems:
        return ("fail", "Possible secrets found:\n    " + "\n    ".join(problems))
    return ("ok", "No secrets found")


ALL_CHECKS = [check_readme_exists, check_readme_length, check_readme_instructions,
              check_media, check_hostable, check_safety]


def run_checks(folder: Path):
    return [check(folder) for check in ALL_CHECKS]


def show_results(results):
    for status, message in results:
        console.print(f"  {icons[status]} [{colors[status]}]{escape(message)}[/]")


def ready_to_ship(results):
    statuses = [status for status, _ in results]
    if "fail" in statuses:
        console.print("\n[bold red]✋ Fix the ❌ items before shipping.[/]")
        return False
    if "warn" in statuses:
        answer = console.input("\n[yellow]There are warnings. Ship anyway? \\[y/N] [/]")
        return answer.strip().lower() == "y"
    console.print("\n[bold green]All checks passed![/]")
    return True


# ---------- main ----------

def main():
    parser = argparse.ArgumentParser(prog="ship", description="Check a project is ready, then publish it to GitHub.")
    parser.add_argument("--version", action="version", version="ship 1.0")
    parser.add_argument("command", nargs="?", default="ship", choices=["ship", "check", "open"], help="what to do (default: ship)")
    parser.add_argument("--private", action="store_true", help="create the GitHub repo as private")
    parser.add_argument("--dry-run", action="store_true", help="see what would happen without changing anything")
    args = parser.parse_args()

    if args.command == "check":
        console.print("[bold]Checking project...[/]")
        show_results(run_checks(Path.cwd()))

    elif args.command == "open":
        open_site()

    else: 
        folder = Path.cwd()
        console.print("[bold]Checking project...[/]")
        results = run_checks(folder)
        show_results(results)
        if not ready_to_ship(results) or not basic_check():
            return
        if args.dry_run:
            name = folder.name.lower().replace(" ", "-")
            console.print("\n[bold cyan]Dry run, so nothing will be changed:[/]")
            console.print(f"would commit all files")
            console.print(f"would create repo '{escape(name)}' ({'private' if args.private else 'public'}) and push")
            if (folder / "index.html").exists() and not args.private:
                console.print(f"would enable GitHub Pages at https://<you>.github.io/{escape(name)}/")
            return

        try:
            with console.status("Committing..."):
                commit_everything(folder)
            with console.status("Pushing to GitHub..."):
                full_name = push_to_github(folder, args.private)
            console.print(f"Repo: https://github.com/{escape(full_name)}")

            if (folder / "index.html").exists() and not args.private:
                with console.status("Enabling GitHub Pages..."):
                    url = host_pages(full_name)
                with console.status("Waiting for the site to go live..."):
                    live = wait(url)
                if live:
                    console.print(f"\n[bold green]Shipped! {escape(url)}[/]")
                else:
                    console.print(f"[yellow]Still deploying, so check in a minute: {escape(url)}[/]")
            else:
                console.print("\n[bold green]Shipped![/]")
        except RuntimeError as e:
            console.print(f"[red]{escape(str(e))}[/]")


if __name__ == "__main__":
    main()