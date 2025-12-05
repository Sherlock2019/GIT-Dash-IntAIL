import subprocess
import shlex
from datetime import datetime

# -------------------------------------------------------
# Helper: run shell command
# -------------------------------------------------------
def sh(cmd, repo_path=None):
    """
    Run a shell command, optionally in a specific repository directory.
    
    Args:
        cmd: The command to run
        repo_path: Optional path to repository. If provided, git commands run in that directory.
    """
    if repo_path and cmd.strip().startswith("git "):
        # Add -C flag to run git command in specified directory
        cmd = f"git -C {shlex.quote(str(repo_path))} " + cmd[4:]
    return subprocess.check_output(cmd, shell=True, text=True).strip()


# -------------------------------------------------------
# Branch Balance Score
# -------------------------------------------------------
def get_branch_balance_score(repo_path=None):
    """Score how balanced commits are across branches."""
    try:
        branches = [
            line.strip()
            for line in sh("git branch --format='%(refname:short)'", repo_path).splitlines()
            if line.strip()
        ]
        counts = []
        for branch in branches:
            count = sh(f"git rev-list --count {shlex.quote(branch)}", repo_path)
            counts.append(int(count))
        if not counts:
            return 100, {"top_share": 0.0, "total_commits": 0, "branches": 0}

        total = sum(counts)
        if total == 0:
            return 100, {"top_share": 0.0, "total_commits": 0, "branches": len(branches)}

        top_commits = max(counts)
        share = top_commits / total
        score = round(max(0.0, min(100.0, (1 - min(share, 0.95)) * 100)), 2)
        return score, {
            "top_share": round(share, 3),
            "top_commits": top_commits,
            "total_commits": total,
            "branches": len(branches)
        }
    except:
        return 0, {}


def get_branch_staleness_score(repo_path=None):
    """Score how stale branches are (lower is better)."""
    try:
        refs = sh(
            "git for-each-ref --format='%(refname:short)||%(committerdate:unix)' refs/heads/",
            repo_path
        ).splitlines()
        now = datetime.now()
        ages = []
        for line in refs:
            if "||" not in line:
                continue
            branch, ts = line.split("||", 1)
            ts = ts.strip()
            if not ts.isdigit():
                continue
            last_seen = datetime.fromtimestamp(int(ts))
            ages.append((now - last_seen).days)
        if not ages:
            return 100, 0
        average_age = sum(ages) / len(ages)
        deviation = min(average_age / 30.0, 1)
        score = round(max(0.0, min(100.0, 100 - (deviation * 100))), 2)
        return score, round(average_age, 2)
    except:
        return 0, 0


def get_file_hotspot_score(repo_path=None):
    """Score whether a small number of files dominate recent changes."""
    try:
        file_counts = []
        lines = sh(
            "git log --name-only --pretty=format:'' | grep -v '^$' | sort | uniq -c | sort -nr",
            repo_path
        ).splitlines()
        for line in lines:
            parts = line.strip().split(maxsplit=1)
            if len(parts) != 2:
                continue
            count = int(parts[0])
            file_counts.append({"file": parts[1], "count": count})
        if not file_counts:
            return 100, {"top_share": 0.0, "top_file": None, "total_changes": 0}

        total_changes = sum(item["count"] for item in file_counts)
        if total_changes == 0:
            return 100, {"top_share": 0.0, "top_file": None, "total_changes": 0}

        top_item = file_counts[0]
        share = top_item["count"] / total_changes
        score = round(max(0.0, min(100.0, (1 - min(share, 0.95)) * 100)), 2)
        return score, {
            "top_share": round(share, 3),
            "top_file": top_item["file"],
            "top_changes": top_item["count"],
            "total_changes": total_changes
        }
    except:
        return 0, {}


def load_repo_health(repo_path=None):
    balance_score, balance_meta = get_branch_balance_score(repo_path)
    staleness_score, staleness_meta = get_branch_staleness_score(repo_path)
    hotspot_score, hotspot_meta = get_file_hotspot_score(repo_path)

    return {
        "Branch Balance": {"pct": balance_score, "raw": balance_meta},
        "Branch Staleness": {"pct": staleness_score, "raw": staleness_meta},
        "Hotspot Concentration": {"pct": hotspot_score, "raw": hotspot_meta}
    }
