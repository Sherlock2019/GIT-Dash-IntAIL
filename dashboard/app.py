import streamlit as st
import os, glob, subprocess, json, shlex, textwrap, time
import hashlib
import re
import shutil
from datetime import datetime
from typing import Any
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sys
from pathlib import Path
try:
    import plotly.graph_objects as go
    import plotly.express as px
    PLOTLY_AVAILABLE = True
    PLOTLY_EXPRESS_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    PLOTLY_EXPRESS_AVAILABLE = False
    px = None
    go = None

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))
# Add dashboard directory to path for local imports
sys.path.insert(0, str(Path(__file__).parent))

# Debug: Print path info (only in debug mode)
DEBUG_IMPORTS = os.environ.get('DEBUG_IMPORTS', 'false').lower() == 'true'
if DEBUG_IMPORTS:
    print(f"[DEBUG] App file: {Path(__file__).resolve()}")
    print(f"[DEBUG] Parent.parent: {Path(__file__).parent.parent}")
    print(f"[DEBUG] Working directory: {os.getcwd()}")
    print(f"[DEBUG] Python path (first 3): {sys.path[:3]}")

try:
    from version_inventory import VersionInventory
    VERSION_INVENTORY_AVAILABLE = True
    if DEBUG_IMPORTS:
        print("[DEBUG] ✅ version_inventory imported successfully")
except ImportError as e:
    VERSION_INVENTORY_AVAILABLE = False
    if DEBUG_IMPORTS:
        print(f"[DEBUG] ❌ version_inventory import failed: {e}")

try:
    from bmw_repo_health_gauges import render_repo_health_gauges
    REPO_HEALTH_GAUGES_AVAILABLE = True
except ImportError:
    REPO_HEALTH_GAUGES_AVAILABLE = False

try:
    from theme_manager import get_theme, theme_switcher
    THEME_MANAGER_AVAILABLE = True
except ImportError:
    THEME_MANAGER_AVAILABLE = False
    def get_theme():
        # Default to light theme if theme_manager not available
        return {
            "bg": "#FFFFFF",
            "card": "#F7F9FC",
            "text": "#1A1A1A",
            "accent": "#007BFF",
            "accent_glow": "rgba(0, 123, 255, 0.35)",
            "good": "#28A745",
            "warn": "#FFC107",
            "bad": "#DC3545",
            "chart_bg": "#FFFFFF",
            "chart_grid": "#DDDDDD",
        }
    def theme_switcher():
        pass

try:
    from openstack_compatibility import OpenStackCompatibilityAnalyzer
    COMPATIBILITY_ANALYZER_AVAILABLE = True
except ImportError:
    COMPATIBILITY_ANALYZER_AVAILABLE = False

try:
    from openstack_repo_scanner import OpenStackRepoScanner
    REPO_SCANNER_AVAILABLE = True
    if DEBUG_IMPORTS:
        print("[DEBUG] ✅ openstack_repo_scanner imported successfully")
except ImportError as e:
    REPO_SCANNER_AVAILABLE = False
    if DEBUG_IMPORTS:
        print(f"[DEBUG] ❌ openstack_repo_scanner import failed: {e}")

try:
    from openstack_github_version_resolver import OpenStackGitHubVersionResolver
    GITHUB_RESOLVER_AVAILABLE = True
except ImportError:
    GITHUB_RESOLVER_AVAILABLE = False

GITHUB_GREEN_PALETTE = ["#ebedf0", "#c6e48b", "#7bc96f", "#239a3b", "#196127"]

DEFAULT_REPO_URL = "https://github.com/rackerlabs/genestack"
SAVED_REPO_HISTORY_FILE = Path(__file__).parent / "saved_repos.json"
CUSTOM_REPO_OPTION_LABEL = "➕ Add a new repository URL"
REPO_CACHE_DIR = Path("temp_repos")
REPO_CACHE_METADATA_FILE = REPO_CACHE_DIR / "cache_index.json"
REPO_CACHE_LIMIT = 9

# ---------------------------------------------------
# Streamlit Page Config
# ---------------------------------------------------
st.set_page_config(
    # page_title="Git-Dash-InteL",
    page_title="Git-dash-INTEL",
    layout="wide",
    page_icon="🧬"
)

# Ensure all tables wrap cell content so no horizontal scrolling is needed.
st.markdown(
    """
    <style>
        [data-testid="stDataFrame"] table {
            width: 100% !important;
        }
        [data-testid="stDataFrame"] td,
        [data-testid="stDataFrame"] th {
            white-space: normal !important;
            word-break: break-word !important;
        }
        [data-testid="stDataFrame"] [role="gridcell"],
        [data-testid="stDataFrame"] [role="columnheader"],
        [data-testid="stDataEditor"] [role="gridcell"],
        [data-testid="stDataEditor"] [role="columnheader"] {
            white-space: normal !important;
            word-break: break-word !important;
            overflow-wrap: anywhere !important;
        }
        [data-testid="stDataEditor"] [contenteditable="true"] {
            white-space: normal !important;
            word-break: break-word !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

def wrap_text(value: Any, width: int = 80) -> Any:
    if isinstance(value, str) and len(value) > width:
        return "\n".join(textwrap.wrap(value, width=width))
    return value

def wrap_dataframe_text(df: pd.DataFrame, width: int = 80) -> pd.DataFrame:
    return df.map(lambda val: wrap_text(val, width=width))

def safe_percent(numerator, denominator):
    """Safely compute percentage, avoiding comma errors"""
    n = float(str(numerator).replace(",", ""))
    d = float(str(denominator).replace(",", ""))
    if d == 0:
        return 0.0
    return round((n / d) * 100, 1)

def mercedes_gauge(title, percent, current, total):
    """Create a Mercedes-style gauge component"""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=float(percent),
        number={'suffix': "%", "font": {"size": 38, "color": "white"}},
        title={'text': f"<b>{title}</b><br>{current}/{total}", "font": {"size": 20, "color": "white"}},
        gauge={
            'axis': {'range': [0, 100]},
            'bar': {'color': "#2ecc71", 'thickness': 0.28},
            'bgcolor': "#111",
            'borderwidth': 2,
            'bordercolor': "#222",
            'steps': [
                {'range': [0, percent], 'color': '#2ecc71'},
                {'range': [percent, 100], 'color': '#333'},
            ]
        }
    ))

    fig.update_layout(
        paper_bgcolor="#0E1117",
        plot_bgcolor="#0E1117",
        height=300,
        margin=dict(l=10, r=10, t=50, b=10)
    )
    return fig

def bmw_gauge(title, percent, current, total, theme=None):
    """Create a BMW M-Dashboard style gauge component using theme system"""
    if theme is None:
        theme = get_theme()
    
    color_good = theme["good"]
    color_warn = theme["warn"]
    color_bad = theme["bad"]
    
    # Build steps to cover full range 0-100 as background zones
    steps = [
        {"range": [0, 40], "color": color_bad},      # Bad band (0-40%)
        {"range": [40, 70], "color": color_warn},    # Warn band (40-70%)
        {"range": [70, 100], "color": color_good},    # Good band (70-100%)
    ]
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=float(percent),
        number={
            "suffix": "%",
            "font": {"size": 46, "color": theme["text"], "family": "Segoe UI Semibold"}
        },
        title={
            "text": f"<b>{title}</b><br><span style='font-size:20px'>{current}/{total}</span>",
            "font": {"size": 22, "color": theme["text"]}
        },
        gauge={
            "axis": {
                "range": [0, 100],
                "tickcolor": theme["text"],
                "tickwidth": 1,
                "ticks": "inside"
            },
            "bar": {"color": theme["accent"], "thickness": 0.28},
            "bgcolor": theme["bg"],
            "borderwidth": 0,

            # BMW M-Performance bands
            "steps": steps,

            # Redline indicator
            "threshold": {
                "line": {"color": theme["accent_glow"], "width": 5},
                "thickness": 0.9,
                "value": percent
            }
        }
    ))

    fig.update_layout(
        paper_bgcolor=theme["chart_bg"],
        plot_bgcolor=theme["chart_bg"],
        height=350,
        margin=dict(l=20, r=20, t=80, b=20),
        font={'color': theme["text"], 'family': "Segoe UI"},
        xaxis_gridcolor=theme["chart_grid"],
        yaxis_gridcolor=theme["chart_grid"]
    )

    return fig

def stat_card(title, value, theme=None):
    """Create a themed stat card for KPI metrics"""
    if theme is None:
        theme = get_theme()
    st.markdown(
        f"""
        <div style="
            background:{theme['card']};
            padding:15px;
            border-radius:12px;
            box-shadow:0px 0px 12px {theme['accent_glow']};
            text-align:center;">
            <h4 style="color:{theme['text']}">{title}</h4>
            <div style="font-size:36px;color:{theme['accent']}">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

def load_branch_pr_stats():
    """Load branch PR/MR statistics from CSV or return fallback mock data"""
    try:
        df = pd.read_csv("reports/branch_pr_stats.csv")   # if auto-generated by pipeline
        return df
    except:
        # fallback mock values (replace automatically when real data exists)
        return pd.DataFrame([
            {"branch": "main", "prs": 142},
            {"branch": "release-2025.3", "prs": 88},
            {"branch": "installer-script-updates", "prs": 52},
            {"branch": "manila-driver-conf", "prs": 37},
            {"branch": "OSPC-1624-enable-ipsec", "prs": 32},
        ])

def top5_branch_pr_chart(df, theme=None):
    """Generate a horizontal bar chart for Top 5 Branches by PR/MR count"""
    if theme is None:
        theme = get_theme()
    
    # take top 5 by PR count
    df = df.sort_values("prs", ascending=False).head(5)

    fig = px.bar(
        df,
        x="prs",
        y="branch",
        orientation="h",
        title="Top 5 Branches — Pull / Merge Requests",
        color="prs",
        color_continuous_scale="Blues",
        text="prs",
    )

    fig.update_traces(textfont_size=14, textposition="outside")
    fig.update_layout(
        paper_bgcolor=theme["chart_bg"],
        plot_bgcolor=theme["chart_bg"],
        font=dict(color=theme["text"], size=14),
        height=420,
        margin=dict(l=20, r=20, t=70, b=20),
        xaxis_gridcolor=theme["chart_grid"],
        yaxis_gridcolor=theme["chart_grid"]
    )

    return fig

# Initialize theme switcher first (so dark_mode is set in session_state)
if THEME_MANAGER_AVAILABLE:
    if "dark_mode" not in st.session_state:
        st.session_state["dark_mode"] = False  # Default to light mode

# Get theme
theme = get_theme()

# Section title colors based on mode
is_dark = st.session_state.get("dark_mode", False) if THEME_MANAGER_AVAILABLE else False
section_title_color = "#00FFFF" if is_dark else "#006699"  # Neon blue in dark, IBM blue in light

st.markdown(
    f"""
    <style>
        body {{
            background-color: {theme['bg']} !important;
            color: {theme['text']} !important;
        }}
        .stApp {{
            background-color: {theme['bg']} !important;
        }}
        .block-container {{
            padding-top: 1rem;
            background-color: {theme['bg']} !important;
        }}
        div[data-testid="stMetricValue"] {{
            color: {theme['accent']} !important;
        }}
        /* macOS-inspired colorful table styling */
        table {{
            background: linear-gradient(135deg, {theme['card']} 0%, {theme['card']} 100%) !important;
            color: {theme['text']} !important;
            border-radius: 12px !important;
            overflow: hidden !important;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1), 0 1px 3px rgba(0, 0, 0, 0.08) !important;
            border-collapse: separate !important;
            border-spacing: 0 !important;
        }}
        th {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%) !important;
            color: #ffffff !important;
            font-weight: 600 !important;
            text-shadow: 0 1px 2px rgba(0, 0, 0, 0.2) !important;
            padding: 12px 16px !important;
            border: none !important;
            position: relative !important;
        }}
        th:first-child {{
            border-top-left-radius: 12px !important;
        }}
        th:last-child {{
            border-top-right-radius: 12px !important;
        }}
        td {{
            color: {theme['text']} !important;
            padding: 10px 16px !important;
            border-bottom: 1px solid rgba(102, 126, 234, 0.1) !important;
            transition: all 0.2s ease !important;
        }}
        tr:nth-child(even) td {{
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%) !important;
        }}
        tr:nth-child(odd) td {{
            background: linear-gradient(135deg, rgba(240, 147, 251, 0.03) 0%, rgba(102, 126, 234, 0.03) 100%) !important;
        }}
        tr:hover td {{
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 100%) !important;
            transform: scale(1.01) !important;
            box-shadow: 0 2px 8px rgba(102, 126, 234, 0.2) !important;
        }}
        tr:last-child td:first-child {{
            border-bottom-left-radius: 12px !important;
        }}
        tr:last-child td:last-child {{
            border-bottom-right-radius: 12px !important;
        }}
        .stDataFrame {{
            background: linear-gradient(135deg, {theme['card']} 0%, {theme['card']} 100%) !important;
            border-radius: 12px !important;
            padding: 8px !important;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1), 0 1px 3px rgba(0, 0, 0, 0.08) !important;
        }}
        /* Additional macOS-style enhancements */
        [data-testid="stDataFrame"] {{
            border-radius: 12px !important;
            overflow: hidden !important;
        }}
        [data-testid="stDataFrame"] table {{
            border-radius: 12px !important;
        }}
        [data-testid="stDataFrame"] th {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%) !important;
            color: #ffffff !important;
            font-weight: 600 !important;
        }}
        [data-testid="stDataFrame"] tr:nth-child(even) {{
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%) !important;
        }}
        [data-testid="stDataFrame"] tr:nth-child(odd) {{
            background: linear-gradient(135deg, rgba(240, 147, 251, 0.03) 0%, rgba(102, 126, 234, 0.03) 100%) !important;
        }}
        [data-testid="stDataFrame"] tr:hover {{
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 100%) !important;
        }}
        [data-testid="stDataEditor"] {{
            border-radius: 12px !important;
            overflow: hidden !important;
        }}
        [data-testid="stDataEditor"] table {{
            border-radius: 12px !important;
        }}
        [data-testid="stDataEditor"] th {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%) !important;
            color: #ffffff !important;
            font-weight: 600 !important;
        }}
        [data-testid="stDataEditor"] tr:nth-child(even) {{
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%) !important;
        }}
        [data-testid="stDataEditor"] tr:nth-child(odd) {{
            background: linear-gradient(135deg, rgba(240, 147, 251, 0.03) 0%, rgba(102, 126, 234, 0.03) 100%) !important;
        }}
        [data-testid="stDataEditor"] tr:hover {{
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 100%) !important;
        }}
        /* Section titles - neon blue in dark mode, IBM blue in light mode (no glow) */
        h1, h2, h3, h4, h5, h6 {{
            color: {section_title_color} !important;
        }}
        /* Markdown headers */
        .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {{
            color: {section_title_color} !important;
        }}
    </style>
    """,
    unsafe_allow_html=True
)

# Header with theme switcher
col_title, col_theme = st.columns([4, 1])
with col_title:
    # st.title("🧬 Git-Dash-IntAIL")
    st.title("🧬 Git-dash-intel")
    st.markdown("### Real-Time Repository Intelligence • Contributors • PR Insights • Drift Detection")
with col_theme:
    st.markdown("<br>", unsafe_allow_html=True)  # Spacing
    if THEME_MANAGER_AVAILABLE:
        theme_switcher()
    else:
        st.info("Theme manager not available")

# ---------------------------------------------------
# Load latest report directory
# ---------------------------------------------------
reports = sorted(glob.glob("reports/*"), reverse=True)
if not reports:
    st.warning("No intelligence reports available. Run ./start.sh first.")
    st.stop()

latest = reports[0]
st.markdown(f"### 📅 Latest Report: **{os.path.basename(latest)}**")

# ---------------------------------------------------
# Utility: Run Git Command
# ---------------------------------------------------
def git(cmd, repo_path=None):
    """
    Run a git command, optionally in a specific repository directory.
    
    Args:
        cmd: The git command to run
        repo_path: Optional path to repository. If provided, command runs in that directory.
    """
    try:
        if repo_path:
            # Add -C flag to run git command in specified directory
            if cmd.startswith("git "):
                cmd = f"git -C {shlex.quote(str(repo_path))} " + cmd[4:]
            else:
                # If command doesn't start with 'git', prepend it
                cmd = f"git -C {shlex.quote(str(repo_path))} {cmd}"
        return subprocess.check_output(cmd, shell=True, text=True).strip()
    except:
        return ""

def clean_repo_url(url: str) -> str:
    """Normalize git URLs to https form and strip .git suffix."""
    cleaned_url = url.strip()
    if cleaned_url.startswith("git@"):
        cleaned_url = cleaned_url.replace("git@", "https://").replace(".com:", ".com/", 1).replace(".org:", ".org/", 1)
    elif cleaned_url.startswith("git://"):
        cleaned_url = cleaned_url.replace("git://", "https://")
    if cleaned_url.endswith(".git"):
        cleaned_url = cleaned_url[:-4]
    return cleaned_url

def _ensure_repo_cache_dir() -> None:
    """Ensure the directory holding cached clones exists."""
    REPO_CACHE_DIR.mkdir(parents=True, exist_ok=True)

def _load_repo_cache_index() -> list[dict]:
    """Read cache metadata and keep entries whose paths still exist."""
    _ensure_repo_cache_dir()
    if not REPO_CACHE_METADATA_FILE.exists():
        return []
    try:
        with open(REPO_CACHE_METADATA_FILE, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except Exception as exc:
        if DEBUG_IMPORTS:
            print(f"[DEBUG] Failed to read cache index: {exc}")
        return []
    valid_entries: list[dict] = []
    if isinstance(data, list):
        for entry in data:
            if not isinstance(entry, dict):
                continue
            url = entry.get("url")
            path_str = entry.get("path")
            if not url or not path_str:
                continue
            path = Path(path_str)
            if path.exists():
                valid_entries.append(entry)
    return valid_entries

def _save_repo_cache_index(entries: list[dict]) -> None:
    """Persist trimmed cache metadata (keeps most recent entries only)."""
    _ensure_repo_cache_dir()
    try:
        with open(REPO_CACHE_METADATA_FILE, "w", encoding="utf-8") as fh:
            json.dump(entries[:REPO_CACHE_LIMIT], fh, indent=2)
    except Exception as exc:
        if DEBUG_IMPORTS:
            print(f"[DEBUG] Failed to write cache index: {exc}")

def _prune_cache_entries(entries: list[dict]) -> list[dict]:
    """Keep entries whose folders still exist and remove any extras beyond the limit."""
    valid_entries: list[dict] = []
    for entry in entries:
        path_str = entry.get("path", "")
        if not path_str:
            continue
        path = Path(path_str)
        if path.exists():
            valid_entries.append(entry)
    expired = valid_entries[REPO_CACHE_LIMIT:]
    for entry in expired:
        extra_path = Path(entry["path"])
        try:
            shutil.rmtree(extra_path, ignore_errors=True)
        except Exception:
            pass
    return valid_entries[:REPO_CACHE_LIMIT]

def _cache_folder_for_url(repo_url: str) -> Path:
    """Compute a deterministic folder name for a repository URL in the cache."""
    normalized = clean_repo_url(repo_url)
    repo_base = normalized.rstrip("/").split("/")[-1] or "repo"
    repo_base = re.sub(r"[^A-Za-z0-9_.-]", "_", repo_base)
    digest = hashlib.sha1(normalized.encode()).hexdigest()[:8]
    return REPO_CACHE_DIR / f"{repo_base}_{digest}"

def ensure_full_history(repo_path: Path) -> None:
    """Ensure cached clones are not shallow so analytics have the full commit history."""
    try:
        is_shallow = git("rev-parse --is-shallow-repository", repo_path).strip().lower()
        if is_shallow == "true":
            fetch_cmd = (
                f"git -C {shlex.quote(str(repo_path))} fetch "
                "--unshallow --tags --force --all"
            )
            subprocess.run(fetch_cmd, shell=True, capture_output=True, text=True)
    except Exception as exc:
        if DEBUG_IMPORTS:
            print(f"[DEBUG] Could not ensure full history for {repo_path}: {exc}")

def record_repo_clone(repo_url: str, repo_path: Path) -> None:
    """Track a clone in the cache and trim older entries."""
    normalized = clean_repo_url(repo_url)
    entries = [entry for entry in _load_repo_cache_index() if entry.get("url") != normalized]
    new_entry = {
        "url": normalized,
        "path": str(repo_path.resolve()),
        "last_used": datetime.utcnow().isoformat(),
    }
    entries.insert(0, new_entry)
    entries = _prune_cache_entries(entries)
    _save_repo_cache_index(entries)

def get_cached_repo_path(repo_url: str) -> Path | None:
    """Return a cached clone path if it exists and refresh metadata ordering."""
    normalized = clean_repo_url(repo_url)
    for entry in _load_repo_cache_index():
        if entry.get("url") == normalized:
            path = Path(entry.get("path", ""))
            if path.exists():
                record_repo_clone(normalized, path)
                return path
    return None

def load_saved_repo_history() -> list[str]:
    """Load persisted repositories from disk, returning the most recent list found."""
    try:
        if not SAVED_REPO_HISTORY_FILE.exists():
            return []
        with open(SAVED_REPO_HISTORY_FILE, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, list):
            cleaned = [str(entry).strip() for entry in data if str(entry).strip()]
            return list(dict.fromkeys(cleaned))
    except Exception as exc:
        if DEBUG_IMPORTS:
            print(f"[DEBUG] Failed to load saved repos: {exc}")
    return []

def save_saved_repo_history(history: list[str]) -> None:
    """Persist repository history to disk in a normalized JSON list."""
    sanitized: list[str] = []
    for entry in history:
        if not entry:
            continue
        normalized = clean_repo_url(entry)
        if normalized and normalized not in sanitized:
            sanitized.append(normalized)
    try:
        SAVED_REPO_HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(SAVED_REPO_HISTORY_FILE, "w", encoding="utf-8") as fh:
            json.dump(sanitized, fh, indent=2)
    except Exception as exc:
        if DEBUG_IMPORTS:
            print(f"[DEBUG] Failed to save repo history: {exc}")

def discover_related_repos(repo_path: str | None) -> pd.DataFrame:
    """Heuristically find repos linked to this repo (remotes, submodules)."""
    related = []
    if not repo_path:
        return pd.DataFrame(columns=["Name", "Type", "Source"])

    # Remotes
    remotes_raw = git("git remote -v", repo_path)
    seen_urls = set()
    for line in remotes_raw.split("\n"):
        parts = line.split()
        if len(parts) >= 2:
            name, url = parts[0], clean_repo_url(parts[1])
            if url not in seen_urls:
                seen_urls.add(url)
                related.append({"Name": Path(url).stem or url, "Type": f"Remote ({name})", "Source": url})

    # Submodules
    submods_raw = git("git config --file .gitmodules --get-regexp submodule.*.url", repo_path)
    for line in submods_raw.split("\n"):
        parts = line.split()
        if len(parts) == 2:
            _, url = parts
            url = clean_repo_url(url)
            related.append({"Name": Path(url).stem or url, "Type": "Submodule", "Source": url})

    # Ensure unique
    unique_rows = []
    seen = set()
    for row in related:
        key = (row["Name"], row["Type"], row["Source"])
        if key not in seen:
            seen.add(key)
            unique_rows.append(row)

    # Scan README and repo files for referenced Git repos
    def extract_repo_urls(text: str) -> list[str]:
        urls = set()
        patterns = [
            r"https?://github\\.com/[\\w.-]+/[\\w.-]+",
            r"git@github\\.com:[\\w.-]+/[\\w.-]+\\.git",
        ]
        for pattern in patterns:
            for match in re.findall(pattern, text):
                urls.add(clean_repo_url(match))
        return list(urls)

    try:
        readme_candidates = list(Path(repo_path).glob("README*"))
        for readme in readme_candidates:
            content = readme.read_text(errors="ignore")
            for url in extract_repo_urls(content):
                unique_rows.append(
                    {
                        "Name": Path(url).stem or url,
                        "Type": "Referenced (README)",
                        "Source": url,
                    }
                )
    except Exception:
        pass

    # Light-weight scan across repo files for GitHub references
    try:
        for path in Path(repo_path).rglob("*"):
            if path.is_file() and path.suffix.lower() in {".md", ".txt", ".yaml", ".yml", ".json"}:
                content = path.read_text(errors="ignore")
                for url in extract_repo_urls(content):
                    unique_rows.append(
                        {
                            "Name": Path(url).stem or url,
                            "Type": f"Referenced ({path.relative_to(repo_path)})",
                            "Source": url,
                        }
                    )
    except Exception:
        pass

    return pd.DataFrame(unique_rows, columns=["Name", "Type", "Source"])

# Initialize session state for repo URL
persistent_history = load_saved_repo_history()
if not persistent_history:
    persistent_history = [DEFAULT_REPO_URL]
    save_saved_repo_history(persistent_history)

if 'git_repo_url' not in st.session_state:
    st.session_state['git_repo_url'] = persistent_history[0]
if 'repo_history' not in st.session_state:
    st.session_state['repo_history'] = persistent_history

# Initialize active repo path (the repo currently being analyzed)
if 'active_repo_path' not in st.session_state:
    st.session_state['active_repo_path'] = None

# Determine which repository to analyze (define this EARLY before any git operations)
# Use cloned repo if available, otherwise use current directory
ANALYZE_REPO_PATH = st.session_state.get('active_repo_path', None)

# Debug: Show what repo we're analyzing
if ANALYZE_REPO_PATH:
    st.sidebar.success(f"🔍 Active Repo: {Path(ANALYZE_REPO_PATH).name}")
else:
    st.sidebar.info("🔍 Active Repo: Dashboard (current dir)")

def _build_repo_dropdown_options():
    history = st.session_state.get("repo_history", [])
    saved_repos = list(dict.fromkeys(history))  # preserve order, ensure unique
    active_repo = st.session_state.get('git_repo_url', '')
    if active_repo and active_repo not in saved_repos:
        saved_repos.insert(0, active_repo)
    if not saved_repos:
        saved_repos = [DEFAULT_REPO_URL]
    return saved_repos + [CUSTOM_REPO_OPTION_LABEL]

# Git Repository URL Input
st.markdown("### 🔗 Git Repository URL")
col1, col2, col3 = st.columns([3, 1, 1])

with col1:
    dropdown_options = _build_repo_dropdown_options()
    current_repo = st.session_state.get('git_repo_url', "")
    default_index = dropdown_options.index(current_repo) if current_repo in dropdown_options else 0
    selected_repo_option = st.selectbox(
        "Add a new repository URL",
        options=dropdown_options,
        index=default_index,
        help="Choose a saved repository or pick the custom entry to add a new URL."
    )
    custom_repo_url = ""
    if selected_repo_option == CUSTOM_REPO_OPTION_LABEL:
        custom_repo_url = st.text_input(
            "Custom repository URL",
            value="",
            placeholder="https://github.com/owner/repo",
            help="Enter a Git repository URL (GitHub, GitLab, etc.) to analyze.",
            key="custom_repo_input"
        )
with col2:
    if st.button("🔍 Scan This Repo", type="primary"):
        if selected_repo_option == CUSTOM_REPO_OPTION_LABEL:
            target_url = (custom_repo_url or "").strip()
        else:
            target_url = selected_repo_option
        if not target_url:
            st.warning("Please provide a repository URL to scan.")
        else:
            cleaned_url = clean_repo_url(target_url)
            st.session_state['git_repo_url'] = cleaned_url
            # Update history (most recent first)
            history = st.session_state.get('repo_history', [])
            history = [cleaned_url] + [u for u in history if u != cleaned_url]
            st.session_state['repo_history'] = history
            save_saved_repo_history(history)
            st.session_state['trigger_repo_clone'] = True
            st.success(f"✅ Repository set to: {cleaned_url}")
            st.rerun()
with col3:
    if st.button("🔄 Reset", help="Reset to analyze dashboard repository"):
        st.session_state['active_repo_path'] = None
        st.session_state['cloned_repo_path'] = None
        st.session_state['repo_scan_complete'] = False
        st.success("✅ Reset to dashboard repository")
        st.rerun()

# Display current repository URL
current_repo_url = st.session_state.get('git_repo_url', '')
if current_repo_url:
    st.markdown(f"**📦 Currently Analyzing:** [{current_repo_url}]({current_repo_url})")

# Clone and scan external repository if triggered
if st.session_state.get('trigger_repo_clone', False):
    st.session_state['trigger_repo_clone'] = False
    
    with st.spinner(f"🔄 Cloning repository: {current_repo_url}"):
        try:
            cleaned_url = clean_repo_url(current_repo_url)
            repo_ready_path: Path | None = None
            reused_cache = False

            cached_path = get_cached_repo_path(cleaned_url)
            if cached_path:
                ensure_full_history(cached_path)
                repo_ready_path = cached_path
                reused_cache = True
            else:
                clone_path = _cache_folder_for_url(cleaned_url)
                _ensure_repo_cache_dir()
                if clone_path.exists():
                    shutil.rmtree(clone_path)
                # Clone the full history so contribution metrics reflect all contributors.
                clone_cmd = f"git clone {shlex.quote(cleaned_url)} {shlex.quote(str(clone_path))}"
                result = subprocess.run(clone_cmd, shell=True, capture_output=True, text=True, timeout=300)
                if result.returncode == 0:
                    record_repo_clone(cleaned_url, clone_path)
                    repo_ready_path = clone_path
                else:
                    st.error(f"❌ Failed to clone repository: {result.stderr}")
                    st.session_state['cloned_repo_path'] = None

            if repo_ready_path:
                message = "✅ Reusing cached clone!" if reused_cache else "✅ Repository cloned successfully!"
                st.success(message)
                st.session_state['cloned_repo_path'] = str(repo_ready_path)
                st.session_state['active_repo_path'] = str(repo_ready_path)  # Set as active repo for analysis
                st.session_state['trigger_external_scan'] = True
                
                # Clear old cached scan results for this repo
                st.session_state['repo_scan_complete'] = False
                st.session_state['clear_old_reports'] = True
                
                st.info(f"📁 Repository ready at: {repo_ready_path}")
                st.info("🔄 Refreshing page to start scan...")
                time.sleep(1)  # Brief pause to show messages
                st.rerun()
        except subprocess.TimeoutExpired:
            st.error("❌ Clone operation timed out (>5 minutes)")
        except Exception as e:
            st.error(f"❌ Error cloning repository: {str(e)}")
            st.exception(e)

# Display README from analyzed repository
if ANALYZE_REPO_PATH:
    readme_path = Path(ANALYZE_REPO_PATH) / "README.md"
else:
    readme_path = Path("README.md")

if readme_path.exists():
    try:
        with open(readme_path, 'r', encoding='utf-8') as f:
            readme_content = f.read()
        
        with st.expander("📖 Repository README", expanded=False):
            st.markdown(readme_content)
    except Exception as e:
        st.info(f"Could not load README: {str(e)}")

# ---------------------------------------------------
# Extract Git Metrics
# ---------------------------------------------------

# Display comprehensive repository overview
st.markdown("---")
st.markdown("## 📊 Repository Overview")

# Debug info
with st.expander("🔍 Debug Info", expanded=False):
    st.write("**Session State:**")
    st.write(f"- active_repo_path: `{st.session_state.get('active_repo_path', 'None')}`")
    st.write(f"- cloned_repo_path: `{st.session_state.get('cloned_repo_path', 'None')}`")
    st.write(f"- git_repo_url: `{st.session_state.get('git_repo_url', 'None')}`")
    st.write(f"**ANALYZE_REPO_PATH:** `{ANALYZE_REPO_PATH}`")

if ANALYZE_REPO_PATH:
    st.success(f"✅ **Currently Analyzing:** `{ANALYZE_REPO_PATH}`")
    
    # Get basic repo info
    try:
        repo_name = Path(ANALYZE_REPO_PATH).name
        total_commits = git("git rev-list --count HEAD", ANALYZE_REPO_PATH)
        total_branches = len([b for b in git("git branch -r", ANALYZE_REPO_PATH).split("\n") if b.strip()])
        total_contributors = len([c for c in git("git shortlog -sn --all", ANALYZE_REPO_PATH).split("\n") if c.strip()])
        latest_commit = git("git log -1 --pretty=format:'%h - %s (%ar by %an)'", ANALYZE_REPO_PATH)
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📦 Repository", repo_name)
        with col2:
            st.metric("📝 Total Commits", total_commits)
        with col3:
            st.metric("🌿 Branches", total_branches)
        with col4:
            st.metric("👥 Contributors", total_contributors)
        
        st.info(f"🕐 **Latest Commit:** {latest_commit}")
    except Exception as e:
        st.warning(f"Could not fetch repository overview: {str(e)}")
else:
    st.info(f"📊 **Analyzing Repository:** Current directory (dashboard repo)")
    st.caption("💡 **Tip:** Enter a Git repository URL above and click 'Scan This Repo' to analyze any external repository!")

st.markdown("---")

# Quick Navigation / Table of Contents
with st.expander("📑 Quick Navigation - Jump to Section", expanded=False):
    st.markdown("""
    **Dashboard Sections:**
    - 📊 Repository Overview (above)
    - 🥇 Top 3 Contributors with Medals (below)
    - 🏎 BMW Repo Health Dashboard
    - 👥 **Top 10 Contributors Table**
    - 🌿 **Top 5 Active Branches**
    - 🔀 **Top 5 Branches — Pull / Merge Requests (Chart)**
    - 🔥 **Top Moving Parts & Updates (Top 5 Files)**
    - 🗂 **Top 10 Modified Files per Branch**
    - 🔥 GitHub-Style Contribution Calendar
    - 🌿 **Top 10 Active Branches (Full Table)**
    - 🔄 **Last 10 PRs (Merged)**
    - 📦 Version Inventory Scanner
    - 🔧 OpenStack Compatibility Analysis
    
    💡 **Tip:** Scroll down to see all sections!
    """)

st.markdown("---")

# Initialize insights_df early (used in moved sections)
insights_df = pd.DataFrame()

# 1. Contributors
try:
    raw_author_data = git("git log --format='%aN||%aE' --all", ANALYZE_REPO_PATH)
    contributors_list = [line.strip() for line in raw_author_data.split("\n") if line.strip()]
    author_counts: dict[tuple[str, str], int] = {}
    for entry in contributors_list:
        parts = entry.split("||")
        if len(parts) != 2:
            continue
        author_name, author_email = parts
        key = (author_name.strip(), author_email.strip())
        author_counts[key] = author_counts.get(key, 0) + 1

    if author_counts:
        sorted_authors = sorted(author_counts.items(), key=lambda item: item[1], reverse=True)
        contrib_rows = [
            {
                "Commits": count,
                "Contributor": name,
                "Email": email,
            }
            for (name, email), count in sorted_authors
        ]
        contrib_df = pd.DataFrame(contrib_rows)
        contrib_df["Commits"] = contrib_df["Commits"].astype(int)
    else:
        contrib_df = pd.DataFrame(columns=["Commits", "Contributor", "Email"])
except Exception as e:
    st.error(f"Error extracting contributors: {e}")
    contrib_df = pd.DataFrame(columns=["Commits", "Contributor", "Email"])

# 2. Branch Commit Count
branches = git("git branch -r --format='%(refname:short)'", ANALYZE_REPO_PATH).split("\n")
branch_data = []
for b in branches:
    if not b.strip():
        continue
    count = git(f"git rev-list --count {b}", ANALYZE_REPO_PATH) or "0"
    branch_data.append([b, int(count)])
branch_df = pd.DataFrame(branch_data, columns=["Branch", "Commits"])
branch_df = branch_df.sort_values("Commits", ascending=False).head(10)

def branch_updated_files(branch_name: str) -> int:
    files_output = git(f"git log {branch_name} --pretty=format:'' --name-only", ANALYZE_REPO_PATH)
    if not files_output:
        return 0
    files = {line.strip() for line in files_output.split("\n") if line.strip()}
    return len(files)

branch_df["Updated Files"] = branch_df["Branch"].apply(branch_updated_files)

def branch_top_files(branch_name: str, limit: int = 10) -> str:
    files_output = git(f"git log {branch_name} --pretty=format:'' --name-only", ANALYZE_REPO_PATH)
    if not files_output:
        return ""
    counts = {}
    for line in files_output.split("\n"):
        file_path = line.strip()
        if not file_path:
            continue
        counts[file_path] = counts.get(file_path, 0) + 1
    top_items = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:limit]
    return ", ".join(f"{path} ({count})" for path, count in top_items)

branch_df["Top Modified Files"] = branch_df["Branch"].apply(branch_top_files)

def branch_latest_diff(branch_name: str, file_path: str | None = None, max_chars: int = 2000) -> str:
    """Return the most recent code diff for a file on the branch."""
    history_cmd = f"git log -2 --pretty=format:%H {shlex.quote(branch_name)}"
    if file_path:
        history_cmd += f" -- {shlex.quote(file_path)}"
    hashes = [line.strip() for line in git(history_cmd, ANALYZE_REPO_PATH).split("\n") if line.strip()]
    if not hashes:
        return "No diff available"
    if len(hashes) == 1:
        diff_cmd = f"git show {shlex.quote(hashes[0])}"
        if file_path:
            diff_cmd += f" -- {shlex.quote(file_path)}"
    else:
        diff_cmd = f"git diff {shlex.quote(hashes[1])} {shlex.quote(hashes[0])}"
        if file_path:
            diff_cmd += f" -- {shlex.quote(file_path)}"
    diff_output = git(diff_cmd, ANALYZE_REPO_PATH)
    if not diff_output:
        return "No diff available"
    diff_output = diff_output.strip()
    if len(diff_output) > max_chars:
        return diff_output[:max_chars] + "\n... (truncated)"
    return diff_output

def branch_recent_updates(branch_name: str, limit: int = 5) -> list[str]:
    log_output = git(
        f"git log {shlex.quote(branch_name)} -{limit} "
        "--pretty=format:'%ad — %h %s' --date=iso",
        ANALYZE_REPO_PATH
    )
    if not log_output:
        return []
    return [line.strip() for line in log_output.split("\n") if line.strip()]

def branch_file_details(branch_name: str, limit: int = 10):
    git_branch = shlex.quote(branch_name)
    log_output = git(
        f"git log {git_branch} --pretty=format:'%ad||%aN||%aE' --date=short --name-only",
        ANALYZE_REPO_PATH
    )
    if not log_output:
        return []
    stats = {}
    current_meta = {"date": None, "author": "Unknown", "email": "Unknown"}
    for line in log_output.split("\n"):
        entry = line.strip()
        if not entry:
            continue
        if "||" in entry:
            parts = [part.strip() for part in entry.split("||", 2)]
            current_meta["date"] = parts[0] or None
            current_meta["author"] = parts[1] if len(parts) > 1 and parts[1] else "Unknown"
            current_meta["email"] = parts[2] if len(parts) > 2 and parts[2] else "Unknown"
            continue
        file_path = entry
        if not file_path:
            continue
        if file_path not in stats:
            stats[file_path] = {
                "count": 0,
                "last_date": None,
                "last_author": "Unknown",
                "last_email": "Unknown",
            }
        stats[file_path]["count"] += 1
        # Keep the latest date and author info
        top_date = stats[file_path].get("last_date")
        new_date = current_meta["date"]
        if new_date and (top_date is None or new_date >= top_date):
            stats[file_path]["last_date"] = new_date
            stats[file_path]["last_author"] = current_meta["author"]
            stats[file_path]["last_email"] = current_meta["email"]
    top_items = sorted(stats.items(), key=lambda x: x[1]["count"], reverse=True)[:limit]
    return [
        {
            "Branch": branch_name,
            "File": path,
            "Name": data.get("last_author", "Unknown"),
            "Email": data.get("last_email", "Unknown"),
            "Changes": data["count"],
            "Last Change": data["last_date"] or "",
            "Latest Diff": branch_latest_diff(branch_name, path)
        }
        for path, data in top_items
    ]

branch_file_rows = []
for branch_name in branch_df["Branch"]:
    branch_file_rows.extend(branch_file_details(branch_name))

branch_files_detail_df = pd.DataFrame(
    branch_file_rows,
    columns=["Branch", "File", "Name", "Email", "Changes", "Last Change", "Latest Diff"]
)
branch_updates_map = {branch: branch_recent_updates(branch) for branch in branch_df["Branch"]}

COMMENT_COLUMN_CONFIG = {
    "User Comments": st.column_config.TextColumn(
        "User Comments",
        help="Add notes, owners, or follow-up tasks.",
        width="medium",
    )
}

def render_editable_table(df: pd.DataFrame, key: str, column_config: dict | None = None):
    display_df = df.copy()
    if "User Comments" not in display_df.columns:
        display_df["User Comments"] = ""
    display_df = wrap_dataframe_text(display_df)
    return st.data_editor(
        display_df,
        num_rows="dynamic",
        width="stretch",
        key=key,
        column_config=(column_config or {}) | COMMENT_COLUMN_CONFIG,
    )

# 3. Most Modified Files
changes = git("git log --name-only --pretty=format:'' | grep -v '^$' | sort | uniq -c | sort -nr", ANALYZE_REPO_PATH)
file_lines = [l.strip() for l in changes.split("\n") if l.strip()][:10]
file_df = pd.DataFrame(
    [l.split(maxsplit=1) for l in file_lines],
    columns=["Changes", "File"]
)
file_df["Changes"] = file_df["Changes"].astype(int)

def analyze_file_risk(file_path: str, changes: int) -> dict:
    """Simple heuristic agent to flag risk, issues, and suggestions."""
    risk = []
    suggestion = []

    if changes > 100:
        risk.append("High churn (100+ edits)")
        suggestion.append("Stabilize design or break work into smaller modules.")
    elif changes > 50:
        risk.append("Moderate churn (50+ edits)")
        suggestion.append("Review for refactor opportunities.")

    lower = file_path.lower()
    if lower.endswith((".py", ".sh")):
        risk.append("Logic changes may lack regression tests")
        suggestion.append("Add or update automated tests covering recent code paths.")
    if lower.endswith((".yaml", ".yml", ".json", ".toml")) or "config" in lower:
        risk.append("Configuration drift risk")
        suggestion.append("Add validation checks and document config expectations.")
    if "docs" in lower or lower.endswith((".md", ".rst")):
        risk.append("Docs churn")
        suggestion.append("Ensure docs match latest product behavior.")
    if "infra" in lower or lower.endswith((".tf", ".kustomize")):
        risk.append("Infrastructure drift")
        suggestion.append("Run infra validation (terraform plan, kubectl diff, etc.).")

    if not risk:
        risk.append("Steady change")
        suggestion.append("Monitor but no immediate action needed.")

    return {
        "file": file_path,
        "changes": changes,
        "issues": ", ".join(risk),
        "suggestion": " ".join(suggestion)
    }

# ---------------------------------------------------
# Pull Requests (Last 10)
# ---------------------------------------------------
raw_prs = git("git log --merges --pretty=format:'%H|%an|%ad|%s' -10", ANALYZE_REPO_PATH)
pr_rows = []
for row in raw_prs.split("\n"):
    if "|" not in row:
        continue
    commit, author, date, subject = row.split("|", 3)
    pr_rows.append([commit, subject, author, date])

pr_df = pd.DataFrame(pr_rows, columns=["Commit", "Title", "Author", "Date"])
if pr_df.empty:
    pr_df = pd.DataFrame(columns=["Commit", "Title", "Author", "Date"])

# ---------------------------------------------------
# KPI Summary Row
# ---------------------------------------------------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Contributors", len(contrib_df))
col2.metric("Active Branches", len(branch_df))
col3.metric("Updated Files", len(file_df))
col4.metric("Recent PRs", len(pr_df))

# ---------------------------------------------------
# Pie Chart for Contributors
# ---------------------------------------------------
st.markdown("## 🥧 Contribution Distribution (Top Contributors)")
fig, ax = plt.subplots(figsize=(12, 6))
ax.pie(
    contrib_df["Commits"],
    labels=contrib_df["Contributor"],
    autopct='%1.1f%%',
    startangle=140
)
ax.axis('equal')
st.pyplot(fig)

# Top 3 Contributors - Medals & Thank You
st.markdown("### 🏆 Top Contributors Recognition")
st.markdown("#### 🙏 **Thank You for Your Outstanding Contributions!**")

if not contrib_df.empty:
    top_3_contributors = contrib_df.head(3)
    
    # Create medals display (works even if fewer than 3 contributors)
    medal_cols = st.columns(3)
    medal_styles = [
        {"label": "GOLD", "emoji": "🥇", "gradient": "#FFD700 0%, #FFA500 100%", "color": "#FFD700"},
        {"label": "SILVER", "emoji": "🥈", "gradient": "#C0C0C0 0%, #808080 100%", "color": "#C0C0C0"},
        {"label": "BRONZE", "emoji": "🥉", "gradient": "#CD7F32 0%, #8B4513 100%", "color": "#CD7F32"},
    ]
    
    for idx, contributor_row in top_3_contributors.reset_index(drop=True).iterrows():
        medal = medal_styles[idx]
        col = medal_cols[idx]
        with col:
            st.markdown(
                f"<div style='text-align: center; padding: 20px; background: linear-gradient(135deg, {medal['gradient']}); border-radius: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);'>",
                unsafe_allow_html=True,
            )
            st.markdown(f"## {medal['emoji']} **{medal['label']} MEDAL**")
            st.markdown(f"### **{contributor_row['Contributor']}**")
            st.markdown(f"#### **{contributor_row['Commits']:,} commits**")
            st.markdown(f"</div>", unsafe_allow_html=True)
            if PLOTLY_AVAILABLE:
                fig_indicator = go.Figure(
                    go.Indicator(
                        mode="number+gauge",
                        value=contributor_row["Commits"],
                        domain={"x": [0, 1], "y": [0, 1]},
                        title={"text": "Total Commits", "font": {"size": 18, "color": medal["color"]}},
                        number={"font": {"size": 60, "color": medal["color"], "family": "Arial Black"}},
                        gauge={
                            "axis": {"range": [None, contrib_df["Commits"].max() * 1.2], "tickcolor": medal["color"]},
                            "bar": {"color": medal["color"], "thickness": 0.4},
                            "bgcolor": "white",
                            "borderwidth": 3,
                            "bordercolor": medal["color"],
                            "steps": [
                                {"range": [0, contrib_df["Commits"].max() * 0.5], "color": "#f0f0f0"},
                                {"range": [contrib_df["Commits"].max() * 0.5, contrib_df["Commits"].max()], "color": "#d0d0d0"},
                            ],
                        },
                    )
                )
                fig_indicator.update_layout(height=250, margin=dict(l=10, r=10, t=50, b=10), paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_indicator, use_container_width=True)
    
    # Detailed breakdown table for top 3 contributors
    st.markdown("### 📊 Detailed Contribution Breakdown")
    
    def get_contributor_stats(contributor_name):
        """Get detailed stats for a contributor: branches and files"""
        # Escape contributor name for shell command
        escaped_name = contributor_name.replace("'", "'\\''")
        
        # Get branches they contributed to
        branch_stats = {}
        for branch in branch_df['Branch'].head(10):  # Check top 10 branches
            try:
                branch_escaped = shlex.quote(branch)
                branch_commits = git(f"git log {branch_escaped} --author='{escaped_name}' --pretty=format:'%H' 2>/dev/null | wc -l", ANALYZE_REPO_PATH)
                commit_count = int(branch_commits.strip()) if branch_commits.strip().isdigit() else 0
                if commit_count > 0:
                    branch_stats[branch] = commit_count
            except:
                pass
        
        # Get files they modified most
        file_stats = {}
        try:
            all_files_cmd = f"git log --author='{escaped_name}' --pretty=format:'' --name-only 2>/dev/null | grep -v '^$' | sort | uniq -c | sort -nr | head -10"
            all_files = git(all_files_cmd, ANALYZE_REPO_PATH)
            if all_files:
                for line in all_files.split('\n')[:10]:
                    if line.strip():
                        parts = line.strip().split(maxsplit=1)
                        if len(parts) == 2:
                            try:
                                count = int(parts[0])
                                file_path = parts[1]
                                if file_path and file_path.strip():
                                    file_stats[file_path] = count
                            except:
                                pass
        except:
            pass
        
        return branch_stats, file_stats
    
    # Create detailed breakdown table
    breakdown_rows = []
    for rank, (idx, contributor_row) in enumerate(top_3_contributors.iterrows(), 1):
        contributor_name = contributor_row['Contributor']
        total_commits = contributor_row['Commits']
        
        branch_stats, file_stats = get_contributor_stats(contributor_name)
        
        # Top branches
        top_branches = sorted(branch_stats.items(), key=lambda x: x[1], reverse=True)[:5]
        top_branches_str = ", ".join([f"{branch} ({count})" for branch, count in top_branches]) if top_branches else "N/A"
        
        # Top files
        top_files = sorted(file_stats.items(), key=lambda x: x[1], reverse=True)[:5]
        top_files_str = ", ".join([f"{file} ({count})" for file, count in top_files]) if top_files else "N/A"
        
        medal = "🥇 Gold" if rank == 1 else "🥈 Silver" if rank == 2 else "🥉 Bronze"
        
        breakdown_rows.append({
            'Medal': medal,
            'Contributor': contributor_name,
            'Email': contributor_row.get('Email', 'N/A'),
            'Total Commits': f"{total_commits:,}",
            'Top Branches': top_branches_str,
            'Top Files': top_files_str
        })
    
    breakdown_df = pd.DataFrame(breakdown_rows)
    st.dataframe(
        breakdown_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Medal": st.column_config.TextColumn("Medal", width="small"),
            "Contributor": st.column_config.TextColumn("Contributor", width="medium"),
            "Email": st.column_config.TextColumn("Email", width="medium"),
            "Total Commits": st.column_config.TextColumn("Total Commits", width="small"),
            "Top Branches": st.column_config.TextColumn("Top Branches", width="large"),
            "Top Files": st.column_config.TextColumn("Top Files", width="large")
        }
    )
    
    st.markdown("---")
else:
    st.info("No contributor data available for recognition.")

# Copy of sections moved here from "What Now ?" section
# BMW Repo Health Gauges - Real Git-based KPIs
if REPO_HEALTH_GAUGES_AVAILABLE and PLOTLY_AVAILABLE:
    try:
        render_repo_health_gauges(theme=theme, repo_path=ANALYZE_REPO_PATH, report_dir=latest)
    except Exception as e:
        st.error(f"Error rendering repo health gauges: {str(e)}")
        st.info("Falling back to basic metrics display...")
else:
    st.info("Repo health gauges not available. Install required dependencies.")

st.markdown("---")

# ============================================
# Latest Commits Section
# ============================================
st.markdown("## 🧾 Latest 10 Commits")
if ANALYZE_REPO_PATH:
    try:
        raw_commits = git(
            "git log -10 --pretty=format:'%H||%an||%ae||%ad||%s' --date=iso-strict",
            ANALYZE_REPO_PATH
        )
    except Exception as exc:
        raw_commits = ""
        st.error(f"Unable to fetch recent commits: {exc}")

    commit_records = []
    for line in raw_commits.split("\n"):
        if not line.strip() or "||" not in line:
            continue
        try:
            commit_hash, author, author_email, date, message = line.split("||", 4)
        except ValueError:
            continue
        files_raw = git(
            f"git show {commit_hash} --name-only --pretty=format:''",
            ANALYZE_REPO_PATH
        )
        files = [f"`{file.strip()}`" for file in files_raw.split("\n") if file.strip()]

        diff_raw = git(
            f"git show {commit_hash} --format='' --stat --unified=2 --patch",
            ANALYZE_REPO_PATH
        )
        diff_snippet = (diff_raw.strip() if diff_raw else "")
        max_diff = 800
        if len(diff_snippet) > max_diff:
            diff_snippet = diff_snippet[:max_diff] + "\n... (truncated)"

        commit_records.append({
            "hash": commit_hash,
            "short_hash": commit_hash[:7],
            "author": author,
            "author_email": author_email,
            "date": date,
            "message": message,
            "files": files,
            "diff": diff_snippet
        })

    if commit_records:
        table_rows = []
        for record in commit_records:
            files_display = ", ".join(record["files"]) if record["files"] else "No files listed"
            diff_preview = record["diff"].replace("\n", " ").strip()
            diff_preview = " ".join(diff_preview.split())  # collapse whitespace
            if not diff_preview:
                diff_preview = "No diff available"
            elif len(diff_preview) > 200:
                diff_preview = diff_preview[:197] + "..."

            table_rows.append({
                "Commit": record["short_hash"],
                "Message": record["message"] or "(no message)",
                "Author": record["author"],
                "Author Email": record["author_email"],
                "Date": record["date"],
                "Files": files_display,
                "Diff Preview": diff_preview
            })

        summary_df = pd.DataFrame(table_rows)
        summary_df = wrap_dataframe_text(summary_df, width=60)
        st.dataframe(
            summary_df,
            use_container_width=True,
            column_config={
                "Commit": st.column_config.TextColumn("Commit", width="small"),
                "Message": st.column_config.TextColumn("Message", width="medium"),
                "Author": st.column_config.TextColumn("Author", width="small"),
                "Author Email": st.column_config.TextColumn("Author Email", width="medium"),
                "Date": st.column_config.TextColumn("Date", width="small"),
                "Files": st.column_config.TextColumn("Files", width="large"),
                "Diff Preview": st.column_config.TextColumn("Diff Preview", width="large"),
            }
        )

        for record in commit_records:
            expander_label = (
                f"{record['short_hash']} — {record['message'] or '(no message)'}"
            )
            with st.expander(expander_label):
                st.markdown(
                    f"**Author:** {record['author']}  \n"
                    f"**Author Email:** {record['author_email']}  \n"
                    f"**Date:** {record['date']}"
                )
                if record["files"]:
                    st.markdown("**Files changed:**")
                    for file_line in record["files"]:
                        st.markdown(f"- {file_line}")
                else:
                    st.markdown("_No files listed for this commit._")
                if record["diff"]:
                    st.code(record["diff"], language="diff")
                else:
                    st.markdown("_No diff available for this commit._")
    else:
        st.info("No recent commits were returned for the selected repository.")
else:
    st.info("Select a repository to display its recent commits.")

# ============================================
# TOP 5 AND TOP 10 CHARTS SECTION
# ============================================
st.markdown("## 📊 Top 5 & Top 10 Analytics")
st.info("💡 **Quick Stats:** View the most active contributors, branches, files, and PRs at a glance!")

# Top 10 Contributors Table
st.markdown("### 👥 Top 10 Contributors")
if not contrib_df.empty:
    top_n = 10
    top_contributors = contrib_df.head(top_n).copy()
    top_contributors['Rank'] = range(1, len(top_contributors) + 1)
    top_contributors_display = top_contributors[['Rank', 'Contributor', 'Email', 'Commits']].copy()
    top_contributors_display['Commits'] = top_contributors_display['Commits'].apply(lambda x: f"{x:,}")
    st.dataframe(
        top_contributors_display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Rank": st.column_config.NumberColumn("Rank", width="small"),
            "Contributor": st.column_config.TextColumn("Contributor", width="large"),
            "Email": st.column_config.TextColumn("Email", width="medium"),
            "Commits": st.column_config.TextColumn("Commits", width="medium")
        }
    )
else:
    st.info("No contributor data available.")

# Related repositories (upstream/downstream/side)
st.markdown("### 🌐 Related Repositories (Upstream/Downstream/Side Streams)")
related_df = discover_related_repos(ANALYZE_REPO_PATH)
if related_df.empty:
    st.info("No linked repositories detected (remotes, submodules, or file references).")
else:
    st.dataframe(
        related_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Name": st.column_config.TextColumn("Name", width="medium"),
            "Type": st.column_config.TextColumn("Relationship", width="medium"),
            "Source": st.column_config.TextColumn("URL", width="large"),
        },
    )

# Top Active Branches Table
st.markdown("### 🌿 Top 5 Active Branches")
if not branch_df.empty:
    top_5_branches = branch_df.head(5).copy()
    top_5_branches['Rank'] = range(1, len(top_5_branches) + 1)
    top_5_branches_display = top_5_branches[['Rank', 'Branch', 'Commits', 'Updated Files']].copy()
    top_5_branches_display.columns = ['Rank', 'Branch', 'Commits', 'Files Updated']
    top_5_branches_display['Commits'] = top_5_branches_display['Commits'].apply(lambda x: f"{x:,}")
    top_5_branches_display['Files Updated'] = top_5_branches_display['Files Updated'].apply(lambda x: f"{x:,}")
    st.dataframe(
        top_5_branches_display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Rank": st.column_config.NumberColumn("Rank", width="small"),
            "Branch": st.column_config.TextColumn("Branch", width="large"),
            "Commits": st.column_config.TextColumn("Commits", width="medium"),
            "Files Updated": st.column_config.TextColumn("Files Updated", width="medium")
        }
    )
else:
    st.info("No branch data available.")

# Top 5 Branches by Pull/Merge Requests Chart
st.markdown("### 🔀 Top 5 Branches — Pull / Merge Requests")
if PLOTLY_AVAILABLE and PLOTLY_EXPRESS_AVAILABLE:
    try:
        branch_pr_df = load_branch_pr_stats()
        fig_branch_pr = top5_branch_pr_chart(branch_pr_df, theme=theme)
        st.plotly_chart(fig_branch_pr, use_container_width=True)
    except Exception as e:
        st.error(f"Error rendering PR/MR chart: {str(e)}")
        st.info("Falling back to table view...")
        branch_pr_df = load_branch_pr_stats()
        st.dataframe(branch_pr_df.head(5), use_container_width=True, hide_index=True)
else:
    st.info("Plotly Express not available for PR/MR chart visualization.")
    # Fallback to table view
    branch_pr_df = load_branch_pr_stats()
    st.dataframe(branch_pr_df.head(5), use_container_width=True, hide_index=True)

# Top Moving Parts and Updates Table
st.markdown("### 🔥 Top Moving Parts & Updates")
if not file_df.empty:
    top_5_files = file_df.head(5).copy()
    top_5_files['Rank'] = range(1, len(top_5_files) + 1)
    
    # Merge with AI insights if available
    try:
        has_insights = not insights_df.empty
    except (NameError, AttributeError):
        has_insights = False
    
    if has_insights:
        top_5_files_display = top_5_files[['Rank', 'File', 'Changes']].copy()
        top_5_files_display['Changes'] = top_5_files_display['Changes'].apply(lambda x: f"{x:,}")
        
        # Add AI insights columns
        issues_list = []
        recommendations_list = []
        for idx, row in top_5_files.iterrows():
            file_path = row['File']
            file_insights = insights_df[insights_df['File'] == file_path]
            if not file_insights.empty:
                insight = file_insights.iloc[0]
                issues_list.append(insight.get('Issues', 'No issues detected'))
                recommendations_list.append(insight.get('Suggested Action', 'No specific action'))
            else:
                issues_list.append('No analysis available')
                recommendations_list.append('No recommendation')
        
        top_5_files_display['Issues'] = issues_list
        top_5_files_display['Recommendation'] = recommendations_list
        top_5_files_display.columns = ['Rank', 'File', 'Changes', 'Issues', 'Recommendation']
    else:
        top_5_files_display = top_5_files[['Rank', 'File', 'Changes']].copy()
        top_5_files_display['Changes'] = top_5_files_display['Changes'].apply(lambda x: f"{x:,}")
        top_5_files_display.columns = ['Rank', 'File', 'Changes']
    
    # Build column config dynamically
    column_config = {
        "Rank": st.column_config.NumberColumn("Rank", width="small"),
        "File": st.column_config.TextColumn("File", width="large"),
        "Changes": st.column_config.TextColumn("Changes", width="medium")
    }
    if 'Issues' in top_5_files_display.columns:
        column_config["Issues"] = st.column_config.TextColumn("Issues", width="large")
    if 'Recommendation' in top_5_files_display.columns:
        column_config["Recommendation"] = st.column_config.TextColumn("Recommendation", width="large")
    
    st.dataframe(
        top_5_files_display,
        use_container_width=True,
        hide_index=True,
        column_config=column_config
    )
else:
    st.info("No file change data available.")

st.markdown("---")

# Copy of sections moved here from main sections
# Top 10 Modified Files per Branch
st.markdown("### 🗂 Top 10 Modified Files per Branch")
if branch_files_detail_df.empty:
    st.info("No file change data available for the selected branches.")
else:
    branch_files_display = branch_files_detail_df.copy()
    branch_files_display["Changes"] = branch_files_display["Changes"].astype(int)
    column_order = ["Branch", "File", "Name", "Email", "Changes", "Last Change", "Latest Diff"]
    branch_files_display = branch_files_display[column_order]
    branch_file_columns = {
        "Branch": st.column_config.TextColumn("Branch", width="medium"),
        "File": st.column_config.TextColumn("File", width="large"),
        "Name": st.column_config.TextColumn("Name", width="medium"),
        "Email": st.column_config.TextColumn("Email", width="medium"),
        "Changes": st.column_config.NumberColumn("Changes", width="small"),
        "Last Change": st.column_config.TextColumn("Last Change", width="small"),
        "Latest Diff": st.column_config.TextColumn("Latest Diff", width="large"),
    }
    render_editable_table(
        branch_files_display,
        key="modified_files_table_moved",
        column_config=branch_file_columns
    )

# GitHub-style Contribution Calendar
st.markdown("### 🔥 GitHub-Style Contribution Calendar (Last 12 Months)")

calendar_raw = git("git log --pretty=format:'%an|%ad' --date=short", ANALYZE_REPO_PATH)
calendar_records = []
for line in calendar_raw.split("\n"):
    if "|" not in line:
        continue
    author, date_str = line.split("|", 1)
    calendar_records.append([author.strip(), date_str.strip(), 1])

if calendar_records:
    calendar_df = pd.DataFrame(calendar_records, columns=["author", "date", "commits"])
    calendar_df["date"] = pd.to_datetime(calendar_df["date"])
    
    end_date = pd.Timestamp.today().normalize()
    start_date = end_date - pd.Timedelta(days=365)
    calendar_df = calendar_df[(calendar_df["date"] >= start_date) & (calendar_df["date"] <= end_date)]
    
    if calendar_df.empty:
        st.info("No commit activity found for the last 12 months.")
    else:
        calendar_df["week"] = calendar_df["date"].dt.to_period("W")
        week_range = pd.period_range(start=start_date.to_period("W"), end=end_date.to_period("W"), freq="W")
        
        weekly = calendar_df.groupby(["author", "week"])["commits"].sum().unstack(fill_value=0)
        weekly = weekly.reindex(columns=week_range, fill_value=0)
        weekly["total"] = weekly.sum(axis=1)
        weekly = weekly.sort_values("total", ascending=False).drop(columns=["total"])
        
        week_labels = [period.start_time.strftime("%Y-%m-%d") for period in weekly.columns]
        display_df = weekly.copy().astype(int)
        display_df.columns = week_labels
        
        bar_color = "#2563eb"
        styled_calendar = (
            display_df.style
            .format("{:.0f}")
            .bar(axis=1, color=bar_color)
        )
        st.dataframe(styled_calendar, width="stretch")
else:
    st.info("No commit history found to build the calendar.")

# Top 10 Active Branches
st.markdown("### 🌿 Top 10 Active Branches")
render_editable_table(branch_df, key="top_branches_table_moved")

# Last 10 PRs (Merged)
st.markdown("### 🔄 Last 10 PRs (Merged)")
if pr_df.empty:
    st.info("No merged PR history available.")
else:
    render_editable_table(pr_df, key="pr_table_moved")

st.markdown("---")

# ---------------------------------------------------
# Complete Component Version Inventory (Replaces OpenStack Component Versions)
# ---------------------------------------------------
st.markdown("## 📦 Complete Component Version Inventory")

# Initialize session state for scan
if 'run_scan' not in st.session_state:
    st.session_state['run_scan'] = False

# Check for existing report first
report_dir = Path("reports") / datetime.now().strftime("%Y-%m-%d")
inventory_file = report_dir / "component-inventory.md"
inventory_csv = report_dir / "component-inventory.csv"

# Load existing inventory if available
inventory_loaded = False
inv_df = None

if inventory_csv.exists():
    try:
        inv_df = pd.read_csv(inventory_csv)
        # Ensure Comments column exists and convert to string type
        if 'Comments' not in inv_df.columns:
            inv_df['Comments'] = ''
        else:
            # Convert Comments column to string, replacing NaN/None with empty string
            inv_df['Comments'] = inv_df['Comments'].fillna('').astype(str).replace('nan', '').replace('None', '')
        inventory_loaded = True
        st.success(f"📄 Loaded existing inventory: {len(inv_df)} components found")
    except Exception as e:
        pass

if VERSION_INVENTORY_AVAILABLE:
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("### Scan Repository for All Component Versions")
        st.caption("Scans Helm charts, Kustomize, containers, OpenStack services, Python packages, Ansible roles, CI/CD workflows, and more.")
    with col2:
        if st.button("🔄 Run New Scan", type="primary"):
            st.session_state['run_scan'] = True
    
    if st.session_state.get('run_scan', False):
        with st.spinner("Scanning repository... This may take a few minutes."):
            try:
                # Use active repo path if available, otherwise use current directory
                repo_path = st.session_state.get('active_repo_path', os.getcwd())
                st.info(f"📂 Scanning: {repo_path}")
                scanner = VersionInventory(repo_path=repo_path)
                inventory = scanner.scan_all()
                
                if inventory:
                    # Convert to DataFrame
                    inv_df = pd.DataFrame(inventory)
                    inventory_loaded = True
                    st.session_state['run_scan'] = False
                    st.success(f"✅ Scan complete! Found {len(inv_df)} components.")
                    
                    # Auto-save to reports
                    report_dir.mkdir(parents=True, exist_ok=True)
                    scanner.export_to_markdown(report_dir / "component-inventory.md")
                    scanner.export_to_csv(report_dir / "component-inventory.csv")
            except Exception as e:
                st.error(f"Error scanning repository: {str(e)}")
                st.exception(e)
                st.session_state['run_scan'] = False
else:
    st.warning("⚠️ Version inventory scanner not available. Ensure version_inventory.py is in the project root directory and all dependencies are installed.")

# Display inventory if available
if inventory_loaded and inv_df is not None and not inv_df.empty:
    # Filter for OpenStack services by default, but allow viewing all
    st.markdown("### Component Inventory Table")
    
    # Determine default filter - prefer OpenStack services if available
    all_types = sorted([str(x) for x in inv_df['Type'].unique() if pd.notna(x)])
    has_openstack = any('openstack' in str(t).lower() for t in all_types)
    default_types = ['openstack-service', 'openstack-service-image'] if has_openstack and 'openstack-service' in all_types else all_types
    
    # Display with filters
    col1, col2, col3 = st.columns(3)
    with col1:
        type_filter = st.multiselect(
            "Filter by Type",
            options=all_types,
            default=default_types if isinstance(default_types, list) else all_types
        )
    with col2:
        search_term = st.text_input("🔍 Search Component", "")
    with col3:
        show_all = st.checkbox("Show All Types", value=not has_openstack)
        if show_all:
            type_filter = all_types
    
    # Apply filters
    filtered_df = inv_df[inv_df['Type'].isin(type_filter)]
    if search_term:
        filtered_df = filtered_df[
            filtered_df['Component'].str.contains(search_term, case=False, na=False) |
            filtered_df['Source Path'].str.contains(search_term, case=False, na=False) |
            filtered_df['Notes'].astype(str).str.contains(search_term, case=False, na=False)
        ]
    
    # Display table with editable Comments column
    if not filtered_df.empty:
        inventory_sort_columns = list(filtered_df.columns)
        if inventory_sort_columns:
            default_sort_idx = inventory_sort_columns.index("Component") if "Component" in inventory_sort_columns else 0
            sort_col = st.selectbox(
                "Sort inventory by",
                options=inventory_sort_columns,
                index=default_sort_idx,
                key="inventory_sort_col"
            )
            sort_dir = st.radio(
                "Sort direction",
                options=["Ascending", "Descending"],
                index=0,
                horizontal=True,
                key="inventory_sort_direction"
            )
            ascending = sort_dir == "Ascending"
            filtered_df = filtered_df.sort_values(by=sort_col, ascending=ascending)
        # Ensure Comments column exists and convert to string type
        if 'Comments' not in filtered_df.columns:
            filtered_df['Comments'] = ''
        else:
            # Convert Comments column to string, replacing NaN/None with empty string
            filtered_df['Comments'] = filtered_df['Comments'].fillna('').astype(str).replace('nan', '').replace('None', '')
        if 'Comments' not in inv_df.columns:
            inv_df['Comments'] = ''
        else:
            # Convert Comments column to string, replacing NaN/None with empty string
            inv_df['Comments'] = inv_df['Comments'].fillna('').astype(str).replace('nan', '').replace('None', '')
        
        # Use data_editor for editable Comments column
        edited_df = st.data_editor(
            filtered_df,
            use_container_width=True,
            hide_index=True,
            height=600,
            column_config={
                "Comments": st.column_config.TextColumn(
                    "Comments",
                    help="Add your comments here",
                    width="large"
                )
            },
            disabled=["Component", "Type", "Version in Repo", "OpenStack Software Version", "Latest Upstream Version", 
                     "OpenStack Release Name", "Compatibility", "Recommended Upstream", "Source Path", "Notes"],
            key="inventory_editor"
        )
        
        # Save button for Comments
        if st.button("💾 Save Comments", key="save_inventory_comments"):
            # Update the full dataframe with edited comments
            if 'Comments' in edited_df.columns:
                # Map edited comments back to full inventory
                for idx, row in edited_df.iterrows():
                    # Find matching row in inv_df
                    mask = (inv_df['Component'] == row['Component']) & (inv_df['Type'] == row['Type'])
                    if mask.any():
                        inv_df.loc[mask, 'Comments'] = row.get('Comments', '')
                
                # Save to CSV
                csv_path = report_dir / "component-inventory.csv"
                inv_df.to_csv(csv_path, index=False)
                st.success("✅ Comments saved successfully!")
        
        # Statistics
        st.markdown("### 📊 Inventory Statistics")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Components", len(inv_df))
        with col2:
            st.metric("Component Types", len(inv_df['Type'].unique()))
        with col3:
            outdated = len(inv_df[inv_df['Latest Upstream Version'].notna() & 
                                   (inv_df['Latest Upstream Version'] != inv_df['Version in Repo']) &
                                   (~inv_df['Latest Upstream Version'].astype(str).str.contains('N/A', case=False, na=False))])
            st.metric("Potentially Outdated", outdated)
        with col4:
            with_latest = len(inv_df[inv_df['Latest Upstream Version'].notna() & 
                                       (~inv_df['Latest Upstream Version'].astype(str).str.contains('N/A', case=False, na=False))])
            st.metric("With Latest Info", with_latest)
        
        # Export options
        st.markdown("### 💾 Export Options")
        col1, col2 = st.columns(2)
        with col1:
            csv = inv_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Full CSV",
                data=csv,
                file_name=f"component-inventory-{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        with col2:
            filtered_csv = filtered_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Filtered CSV",
                data=filtered_csv,
                file_name=f"component-inventory-filtered-{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
    else:
        st.warning("No components match the current filters.")
elif not inventory_loaded:
    st.info("💡 Click '🔄 Run New Scan' to generate a complete component version inventory, or ensure a previous scan exists in the reports directory.")

# ---------------------------------------------------
# OpenStack Repository Scanner (Comprehensive)
# ---------------------------------------------------
st.markdown("## 🔍 OpenStack Repository Component Scanner")

# Show notification if scan just completed
if st.session_state.get('repo_scan_complete', False):
    st.session_state['repo_scan_complete'] = False  # Clear flag
    components_count = st.session_state.get('scan_components_count', 0)
    checks_count = st.session_state.get('scan_checks_count', 0)
    st.balloons()  # Celebration animation!
    st.success(f"🎉 Scan results loaded! Found {components_count} component versions, {checks_count} compatibility checks. **Scroll down to 'Component Compatibility Table' section to view the results.**")

# Initialize session state
if 'run_repo_scan' not in st.session_state:
    st.session_state['run_repo_scan'] = False
if 'scrape_releases' not in st.session_state:
    st.session_state['scrape_releases'] = False

# Check for existing reports
repo_inventory_csv = report_dir / "openstack_repo_compatibility.csv"
repo_inventory_json = report_dir / "openstack_repo_inventory.json"
recommended_stack_json = report_dir / "openstack_recommended_stack.json"

repo_scan_loaded = False
repo_table_df = None
recommended_stack = None

if repo_inventory_csv.exists():
    try:
        repo_table_df = pd.read_csv(repo_inventory_csv)
        # Ensure Comments column exists and convert to string type
        if 'Comments' not in repo_table_df.columns:
            repo_table_df['Comments'] = ''
        else:
            # Convert Comments column to string, replacing NaN/None with empty string
            repo_table_df['Comments'] = repo_table_df['Comments'].fillna('').astype(str).replace('nan', '').replace('None', '')
        # Ensure Review Comment column exists and convert to string type
        if 'Review Comment' not in repo_table_df.columns:
            repo_table_df['Review Comment'] = ''
        else:
            # Convert Review Comment column to string, replacing NaN/None with empty string
            repo_table_df['Review Comment'] = repo_table_df['Review Comment'].fillna('').astype(str).replace('nan', '').replace('None', '')
        repo_scan_loaded = True
        
        # Load recommended stack if available
        if recommended_stack_json.exists():
            with open(recommended_stack_json, 'r') as f:
                recommended_stack = json.load(f)
        
        # Determine which repo was scanned by checking file paths
        scanned_repo = "local repository"
        if not repo_table_df.empty and 'File' in repo_table_df.columns:
            first_file = str(repo_table_df['File'].iloc[0])
            if 'temp_repos/' in first_file:
                repo_name = first_file.split('temp_repos/')[1].split('/')[0]
                scanned_repo = f"temp_repos/{repo_name}"
        
        st.success(f"📄 Loaded existing scan: {len(repo_table_df)} components from **{scanned_repo}**")
    except Exception as e:
        pass

if recommended_stack_json.exists():
    try:
        with open(recommended_stack_json, 'r') as f:
            recommended_stack = json.load(f)
    except Exception as e:
        pass

if REPO_SCANNER_AVAILABLE:
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.markdown("### Scan Repository for OpenStack Components")
        st.caption("Recursively scans ALL files for OpenStack component versions. NO CLI required - repository-only analysis.")
    with col2:
        scrape_check = st.checkbox("Scrape OpenStack Releases", value=False, help="Fetch latest release data from releases.openstack.org")
    with col3:
        if st.button("🔄 Run Repository Scan", type="primary"):
            st.session_state['run_repo_scan'] = True
            st.session_state['scrape_releases'] = scrape_check
    
    # Clear old reports if requested (when scanning new repo)
    if st.session_state.get('clear_old_reports', False):
        st.session_state['clear_old_reports'] = False
        import shutil
        if report_dir.exists():
            # Delete old OpenStack scan reports
            for old_file in [repo_inventory_csv, repo_inventory_json, recommended_stack_json]:
                if old_file.exists():
                    old_file.unlink()
            st.info("🗑️ Cleared old scan results to prepare for new repository scan")
    
    # Auto-trigger scan if external repo was just cloned
    if st.session_state.get('trigger_external_scan', False):
        st.session_state['trigger_external_scan'] = False
        st.session_state['run_repo_scan'] = True
        st.info("🚀 Auto-starting OpenStack component scan for cloned repository...")
    
    if st.session_state.get('run_repo_scan', False):
        with st.spinner("Scanning repository and analyzing compatibility... This may take a few minutes."):
            try:
                # Use active repo path if available, otherwise use current directory
                repo_path = st.session_state.get('active_repo_path', os.getcwd())
                st.info(f"📂 Scanning: {repo_path}")
                scanner = OpenStackRepoScanner(repo_path=repo_path)
                
                # Scrape if requested
                if st.session_state.get('scrape_releases', False):
                    with st.spinner("Scraping OpenStack release data..."):
                        scanner.scrape_openstack_releases()
                
                # Scan repository
                components = scanner.scan_repository()
                
                # Analyze compatibility
                table = scanner.analyze_compatibility()
                
                if table:
                    repo_table_df = pd.DataFrame(table)
                    # Ensure Review Comment column exists and is string type
                    if 'Review Comment' not in repo_table_df.columns:
                        repo_table_df['Review Comment'] = ''
                    else:
                        repo_table_df['Review Comment'] = repo_table_df['Review Comment'].fillna('').astype(str).replace('nan', '').replace('None', '')
                    # Ensure Comments column exists and is string type
                    if 'Comments' not in repo_table_df.columns:
                        repo_table_df['Comments'] = ''
                    else:
                        repo_table_df['Comments'] = repo_table_df['Comments'].fillna('').astype(str).replace('nan', '').replace('None', '')
                    repo_scan_loaded = True
                    st.session_state['run_repo_scan'] = False
                    
                    # Auto-save to reports
                    report_dir.mkdir(parents=True, exist_ok=True)
                    scanner.export_reports(table, report_dir)
                    
                    # Load recommended stack
                    if recommended_stack_json.exists():
                        with open(recommended_stack_json, 'r') as f:
                            recommended_stack = json.load(f)
                    
                    # Store results in session state
                    st.session_state['repo_scan_complete'] = True
                    st.session_state['scan_components_count'] = len(components)
                    st.session_state['scan_checks_count'] = len(table)
                    
                    st.success(f"✅ Scan complete! Found {len(components)} component versions, {len(table)} compatibility checks.")
                    st.info("📊 **Results are ready!** Scroll down to the 'Component Compatibility Table' section below to view the analysis.")
                    st.info("💡 Or refresh the page (F5) to see the results at the top.")
                    # Don't auto-rerun - let user see success message and scroll/refresh manually
            except Exception as e:
                st.error(f"Error scanning repository: {str(e)}")
                st.exception(e)
                st.session_state['run_repo_scan'] = False
else:
    st.warning("⚠️ Repository scanner not available. Ensure openstack_repo_scanner.py is in the project root directory and all dependencies are installed.")

# Display recommended stack if available
if recommended_stack:
    st.markdown("### 📊 Recommended Stack")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Recommended Release", recommended_stack.get('recommended_release_name', 'Unknown'))
    with col2:
        st.metric("Components", recommended_stack.get('components_count', 0))
    with col3:
        st.metric("Issues Found", recommended_stack.get('issues_found', 0))
    with col4:
        releases = len(recommended_stack.get('release_distribution', {}))
        st.metric("Release Series", releases)
    
    st.info(f"💡 **Recommendation**: {recommended_stack.get('recommendation', 'N/A')}")

# Display compatibility table if available
if repo_scan_loaded and repo_table_df is not None and not repo_table_df.empty:
    st.markdown("### Component Compatibility Table")
    
    # Display with filters
    col1, col2, col3 = st.columns(3)
    with col1:
        # Filter out NaN and convert to string for sorting
        unique_issues = [str(x) for x in repo_table_df['Compatibility Issues'].unique() if pd.notna(x)]
        issue_filter = st.multiselect(
            "Filter by Issues",
            options=sorted(unique_issues),
            default=sorted(unique_issues)
        )
    with col2:
        # Filter out NaN and convert to string for sorting
        unique_releases = [str(x) for x in repo_table_df['Mapped Release'].unique() if pd.notna(x)]
        release_filter = st.multiselect(
            "Filter by Release",
            options=sorted(unique_releases),
            default=sorted(unique_releases)
        )
    with col3:
        search_term = st.text_input("🔍 Search Component", "", key="repo_search")
    
    # Apply filters - handle NaN values
    filtered_repo_df = repo_table_df[
        (repo_table_df['Compatibility Issues'].astype(str).isin(issue_filter)) &
        (repo_table_df['Mapped Release'].astype(str).isin(release_filter))
    ]
    if search_term:
        filtered_repo_df = filtered_repo_df[
            filtered_repo_df['Component'].str.contains(search_term, case=False, na=False) |
            filtered_repo_df['File'].str.contains(search_term, case=False, na=False) |
            filtered_repo_df['Compatibility Issues'].astype(str).str.contains(search_term, case=False, na=False)
        ]

    if not filtered_repo_df.empty:
        repo_sort_columns = list(filtered_repo_df.columns)
        if repo_sort_columns:
            default_repo_sort_idx = repo_sort_columns.index("Component") if "Component" in repo_sort_columns else 0
            repo_sort_col = st.selectbox(
                "Sort compatibility table by",
                options=repo_sort_columns,
                index=default_repo_sort_idx,
                key="repo_sort_col"
            )
            repo_sort_dir = st.radio(
                "Sort direction",
                options=["Ascending", "Descending"],
                index=0,
                horizontal=True,
                key="repo_sort_direction"
            )
            repo_ascending = repo_sort_dir == "Ascending"
            filtered_repo_df = filtered_repo_df.sort_values(by=repo_sort_col, ascending=repo_ascending)

    # Color code by issues
    def highlight_issues(row):
        issues = str(row['Compatibility Issues']).upper()
        if 'ERROR' in issues or 'MISMATCH' in issues or 'EOL' in issues:
            return ['background-color: #ffcccc'] * len(row)  # Red
        elif 'WARNING' in issues or 'MIXED' in issues:
            return ['background-color: #fff4cc'] * len(row)  # Yellow
        elif issues == 'OK':
            return ['background-color: #ccffcc'] * len(row)  # Green
        return [''] * len(row)
    
    # Display table with editable Comments column
    if not filtered_repo_df.empty:
        # Ensure Comments column exists and convert to string type
        if 'Comments' not in filtered_repo_df.columns:
            filtered_repo_df['Comments'] = ''
        else:
            # Convert Comments column to string, replacing NaN/None with empty string
            filtered_repo_df['Comments'] = filtered_repo_df['Comments'].fillna('').astype(str).replace('nan', '').replace('None', '')
        
        # Use data_editor for editable Comments column
        edited_df = st.data_editor(
            filtered_repo_df,
            use_container_width=True,
            hide_index=True,
            height=600,
            column_config={
                "Comments": st.column_config.TextColumn(
                    "Comments",
                    help="Add your comments here",
                    width="large"
                )
            },
            disabled=["Component", "Version Detected", "Real Version", "File", "Mapped Release", "Compatibility Issues", "Recommended Stack"],
            key="repo_compatibility_editor"
        )
        
        # Save button for Comments
        if st.button("💾 Save Comments", key="save_repo_comments"):
            # Update the full dataframe with edited comments
            if 'Comments' in edited_df.columns:
                for idx, row in edited_df.iterrows():
                    if idx in repo_table_df.index:
                        repo_table_df.at[idx, 'Comments'] = row.get('Comments', '')
                
                # Save to CSV
                csv_path = report_dir / "openstack_repo_compatibility.csv"
                repo_table_df.to_csv(csv_path, index=False)
                st.success("✅ Comments saved successfully!")
        
        # Statistics
        st.markdown("### 📊 Scan Statistics")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            ok_count = len(repo_table_df[repo_table_df['Compatibility Issues'].astype(str) == 'OK'])
            st.metric("✅ OK", ok_count)
        with col2:
            warning_count = len(repo_table_df[repo_table_df['Compatibility Issues'].astype(str).str.contains('MIXED|WARNING', case=False, na=False)])
            st.metric("⚠️ Warnings", warning_count)
        with col3:
            error_count = len(repo_table_df[repo_table_df['Compatibility Issues'].astype(str).str.contains('ERROR|MISMATCH|EOL', case=False, na=False)])
            st.metric("❌ Errors", error_count)
        with col4:
            st.metric("Total Components", len(repo_table_df))
        
        # Show summary
        if error_count > 0:
            st.error(f"🚨 **{error_count} compatibility error(s) found!** Review the table above for details.")
        if warning_count > 0:
            st.warning(f"⚠️ **{warning_count} compatibility warning(s) found.** Review recommended.")
        if error_count == 0 and warning_count == 0:
            st.success("✅ **All compatibility checks passed!**")
        
        # Errors and Warnings Review Table
        if error_count > 0 or warning_count > 0:
            st.markdown("### 📋 Errors and Warnings Requiring Review")
            
            # Filter for errors and warnings only
            issues_df = repo_table_df[
                (repo_table_df['Compatibility Issues'].astype(str).str.contains('ERROR|MISMATCH|EOL|MIXED|WARNING', case=False, na=False)) &
                (repo_table_df['Compatibility Issues'].astype(str) != 'OK')
            ].copy()
            
            if not issues_df.empty:
                # Ensure Review Comment column exists and convert to string type
                if 'Review Comment' not in issues_df.columns:
                    issues_df['Review Comment'] = ''
                else:
                    issues_df['Review Comment'] = issues_df['Review Comment'].fillna('').astype(str).replace('nan', '').replace('None', '')
                if 'Review Comment' not in repo_table_df.columns:
                    repo_table_df['Review Comment'] = ''
                else:
                    repo_table_df['Review Comment'] = repo_table_df['Review Comment'].fillna('').astype(str).replace('nan', '').replace('None', '')
                
                # Select relevant columns for display
                display_columns = ['Component', 'Version Detected', 'Real Version', 'File', 
                                 'Mapped Release', 'Compatibility Issues', 'Recommended Stack', 'Review Comment']
                
                # Filter to only show columns that exist
                available_columns = [col for col in display_columns if col in issues_df.columns]
                issues_display_df = issues_df[available_columns].copy()
                
                # Sort by severity (errors first, then warnings)
                def severity_sort(row):
                    issues = str(row.get('Compatibility Issues', '')).upper()
                    if 'ERROR' in issues or 'MISMATCH' in issues or 'EOL' in issues:
                        return 0  # Errors first
                    elif 'WARNING' in issues or 'MIXED' in issues:
                        return 1  # Warnings second
                    return 2
                
                issues_display_df['_sort_order'] = issues_display_df.apply(severity_sort, axis=1)
                issues_display_df = issues_display_df.sort_values('_sort_order').drop(columns=['_sort_order'])
                
                # Use data_editor for editable Review Comment column
                edited_issues_df = st.data_editor(
                    issues_display_df,
                    use_container_width=True,
                    hide_index=True,
                    height=600,
                    column_config={
                        "Review Comment": st.column_config.TextColumn(
                            "Review Comment",
                            help="Add review notes, assign owners, or track follow-up actions",
                            width="large"
                        ),
                        "Component": st.column_config.TextColumn(
                            "Component",
                            width="medium"
                        ),
                        "Compatibility Issues": st.column_config.TextColumn(
                            "Compatibility Issues",
                            width="medium"
                        ),
                        "File": st.column_config.TextColumn(
                            "File",
                            width="medium"
                        )
                    },
                    disabled=[col for col in available_columns if col != 'Review Comment'],
                    key="errors_warnings_review_editor"
                )
                
                # Save button for Review Comments
                if st.button("💾 Save Review Comments", key="save_errors_warnings_comments"):
                    # Update the full dataframe with edited review comments
                    if 'Review Comment' in edited_issues_df.columns:
                        # Map edited comments back to full repo_table_df
                        for idx, row in edited_issues_df.iterrows():
                            # Find matching row in repo_table_df
                            mask = (
                                (repo_table_df['Component'] == row['Component']) &
                                (repo_table_df['File'] == row.get('File', '')) &
                                (repo_table_df['Compatibility Issues'].astype(str) == str(row.get('Compatibility Issues', '')))
                            )
                            if mask.any():
                                repo_table_df.loc[mask, 'Review Comment'] = row.get('Review Comment', '')
                        
                        # Save to CSV
                        csv_path = report_dir / "openstack_repo_compatibility.csv"
                        repo_table_df.to_csv(csv_path, index=False)
                        st.success("✅ Review comments saved successfully!")
                
                # Show breakdown by severity
                st.markdown("#### Breakdown by Severity")
                col1, col2 = st.columns(2)
                with col1:
                    issues_errors = len(issues_df[issues_df['Compatibility Issues'].astype(str).str.contains('ERROR|MISMATCH|EOL', case=False, na=False)])
                    st.metric("❌ Errors Requiring Review", issues_errors)
                with col2:
                    issues_warnings = len(issues_df[issues_df['Compatibility Issues'].astype(str).str.contains('MIXED|WARNING', case=False, na=False)])
                    st.metric("⚠️ Warnings Requiring Review", issues_warnings)
        
        # Incompatibilities and Reviews Table (HIDDEN)
        # st.markdown("### 📋 Incompatibilities and Reviews Needed")
        # 
        # # Filter for errors and warnings only
        # incompat_df = repo_table_df[
        #     (repo_table_df['Compatibility Issues'].astype(str).str.contains('ERROR|MISMATCH|EOL|MIXED|WARNING', case=False, na=False)) &
        #     (repo_table_df['Compatibility Issues'].astype(str) != 'OK')
        # ].copy()
        # 
        # if not incompat_df.empty:
        #     # Ensure Review Comment column exists
        #     if 'Review Comment' not in incompat_df.columns:
        #         incompat_df['Review Comment'] = ''
        #     if 'Review Comment' not in repo_table_df.columns:
        #         repo_table_df['Review Comment'] = ''
        #     
        #     # Select relevant columns for display
        #     display_columns = ['Component', 'Version Detected', 'Real Version', 'File', 
        #                      'Mapped Release', 'Compatibility Issues', 'Recommended Stack']
        #     if 'Review Comment' not in display_columns:
        #         display_columns.append('Review Comment')
        #     
        #     # Filter to only show columns that exist
        #     available_columns = [col for col in display_columns if col in incompat_df.columns]
        #     incompat_display_df = incompat_df[available_columns].copy()
        #     
        #     # Use data_editor for editable Review Comment column
        #     edited_incompat_df = st.data_editor(
        #         incompat_display_df,
        #         use_container_width=True,
        #         hide_index=True,
        #         height=600,
        #         column_config={
        #             "Review Comment": st.column_config.TextColumn(
        #                 "Review Comment",
        #                 help="Add review notes, assign owners, or track follow-up actions",
        #                 width="large"
        #             ),
        #             "Component": st.column_config.TextColumn(
        #                 "Component",
        #                 width="medium"
        #             ),
        #             "Compatibility Issues": st.column_config.TextColumn(
        #                 "Compatibility Issues",
        #                 width="medium"
        #             ),
        #             "File": st.column_config.TextColumn(
        #                 "File",
        #                 width="medium"
        #             )
        #         },
        #         disabled=[col for col in available_columns if col != 'Review Comment'],
        #         key="incompatibilities_editor"
        #     )
        #     
        #     # Save button for Review Comments
        #     if st.button("💾 Save Review Comments", key="save_incompat_comments"):
        #         # Update the full dataframe with edited review comments
        #         if 'Review Comment' in edited_incompat_df.columns:
        #             # Map edited comments back to full repo_table_df
        #             for idx, row in edited_incompat_df.iterrows():
        #                 # Find matching row in repo_table_df
        #                 mask = (
        #                     (repo_table_df['Component'] == row['Component']) &
        #                     (repo_table_df['File'] == row.get('File', '')) &
        #                     (repo_table_df['Compatibility Issues'].astype(str) == str(row.get('Compatibility Issues', '')))
        #                 )
        #                 if mask.any():
        #                     repo_table_df.loc[mask, 'Review Comment'] = row.get('Review Comment', '')
        #             
        #             # Save to CSV
        #             csv_path = report_dir / "openstack_repo_compatibility.csv"
        #             repo_table_df.to_csv(csv_path, index=False)
        #             st.success("✅ Review comments saved successfully!")
        #     
        #     # Show breakdown by severity
        #     st.markdown("#### Breakdown by Severity")
        #     col1, col2 = st.columns(2)
        #     with col1:
        #         incompat_errors = len(incompat_df[incompat_df['Compatibility Issues'].astype(str).str.contains('ERROR|MISMATCH|EOL', case=False, na=False)])
        #         st.metric("❌ Errors Requiring Review", incompat_errors)
        #     with col2:
        #         incompat_warnings = len(incompat_df[incompat_df['Compatibility Issues'].astype(str).str.contains('MIXED|WARNING', case=False, na=False)])
        #         st.metric("⚠️ Warnings Requiring Review", incompat_warnings)
        # else:
        #     st.info("✅ No incompatibilities found! All components are compatible.")
        
        # Export options
        st.markdown("### 💾 Export Options")
        col1, col2, col3 = st.columns(3)
        with col1:
            csv_data = repo_table_df.to_csv(index=False)
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=f"openstack-repo-compat-{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        with col2:
            if repo_inventory_json.exists():
                with open(repo_inventory_json, 'r') as f:
                    json_data = f.read()
                st.download_button(
                    label="📥 Download JSON",
                    data=json_data,
                    file_name=f"openstack-repo-inventory-{datetime.now().strftime('%Y%m%d')}.json",
                    mime="application/json"
                )
        with col3:
            filtered_csv = filtered_repo_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Filtered CSV",
                data=filtered_csv,
                file_name=f"openstack-repo-filtered-{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
    else:
        st.warning("No components match the current filters.")
elif not repo_scan_loaded:
    st.info("💡 Click '🔄 Run Repository Scan' to scan the repository for all OpenStack component versions and compatibility issues.")

# ---------------------------------------------------
# OpenStack Compatibility Analysis (Legacy) - HIDDEN
# ---------------------------------------------------
# st.markdown("## 🔍 OpenStack Compatibility Analysis (Detailed)")
# 
# # Initialize session state
# if 'run_compat_analysis' not in st.session_state:
#     st.session_state['run_compat_analysis'] = False
# 
# # Check for existing compatibility report
# compat_file = report_dir / "openstack-compat-table.md"
# compat_csv = report_dir / "openstack-compat-table.csv"
# 
# compat_loaded = False
# compat_df = None
# 
# if compat_csv.exists():
#     try:
#         compat_df = pd.read_csv(compat_csv)
#         compat_loaded = True
#         st.success(f"📄 Loaded existing compatibility analysis: {len(compat_df)} checks")
#     except Exception as e:
#         pass
# 
# if COMPATIBILITY_ANALYZER_AVAILABLE:
#     col1, col2 = st.columns([3, 1])
#     with col1:
#         st.markdown("### Analyze OpenStack Component Compatibility")
#         st.caption("Checks release alignment, API microversions, container image alignment, Python library compatibility, and Kubernetes API compatibility.")
#     with col2:
#         if st.button("🔄 Run Compatibility Analysis", type="primary"):
#             st.session_state['run_compat_analysis'] = True
#     
#     if st.session_state.get('run_compat_analysis', False):
#         with st.spinner("Analyzing OpenStack compatibility... This may take a minute."):
#             try:
#                 repo_path = os.getcwd()
#                 analyzer = OpenStackCompatibilityAnalyzer(repo_path=repo_path)
#                 compatibility_table = analyzer.analyze()
#                 
#                 if compatibility_table:
#                     compat_df = pd.DataFrame(compatibility_table)
#                     compat_loaded = True
#                     st.session_state['run_compat_analysis'] = False
#                     st.success(f"✅ Analysis complete! Found {len(compat_df)} compatibility checks.")
#                     
#                     # Auto-save to reports
#                     report_dir.mkdir(parents=True, exist_ok=True)
#                     analyzer.export_to_markdown(report_dir / "openstack-compat-table.md")
#                     analyzer.export_to_csv(report_dir / "openstack-compat-table.csv")
#             except Exception as e:
#                 st.error(f"Error analyzing compatibility: {str(e)}")
#                 st.exception(e)
#                 st.session_state['run_compat_analysis'] = False
# else:
#     st.warning("⚠️ Compatibility analyzer not available. Ensure openstack_compatibility.py is in the genestack-intelligence directory.")
# 
# # Display compatibility table if available
# if compat_loaded and compat_df is not None and not compat_df.empty:
#     st.markdown("### Compatibility Status Table")
#     
#     # Color code by status
#     def color_status(val):
#         if val == "OK":
#             return 'background-color: #ccffcc'  # Green
#         elif val == "WARNING":
#             return 'background-color: #fff4cc'  # Yellow
#         elif val == "ERROR":
#             return 'background-color: #ffcccc'  # Red
#         return ''
#     
#     # Apply styling
#     styled_compat_df = compat_df.style.applymap(color_status, subset=['Status'])
#     
#     # Display with filters
#     col1, col2 = st.columns(2)
#     with col1:
#         status_filter = st.multiselect(
#             "Filter by Status",
#             options=['OK', 'WARNING', 'ERROR'],
#             default=['ERROR', 'WARNING', 'OK']
#         )
#     with col2:
#         search_term = st.text_input("🔍 Search Component", "", key="compat_search")
#     
#     # Apply filters
#     filtered_compat_df = compat_df[compat_df['Status'].isin(status_filter)]
#     if search_term:
#         filtered_compat_df = filtered_compat_df[
#             filtered_compat_df['Component'].str.contains(search_term, case=False, na=False) |
#             filtered_compat_df['Notes'].astype(str).str.contains(search_term, case=False, na=False)
#         ]
#     
#     # Display table
#     if not filtered_compat_df.empty:
#         # Create styled version for display
#         display_df = filtered_compat_df.copy()
#         
#         st.dataframe(
#             display_df,
#             use_container_width=True,
#             hide_index=True,
#             height=600
#         )
#         
#         # Statistics
#         st.markdown("### 📊 Compatibility Statistics")
#         col1, col2, col3, col4 = st.columns(4)
#         with col1:
#             ok_count = len(compat_df[compat_df['Status'] == 'OK'])
#             st.metric("✅ OK", ok_count, delta=None)
#         with col2:
#             warning_count = len(compat_df[compat_df['Status'] == 'WARNING'])
#             st.metric("⚠️ Warnings", warning_count, delta=None)
#         with col3:
#             error_count = len(compat_df[compat_df['Status'] == 'ERROR'])
#             st.metric("❌ Errors", error_count, delta=None)
#         with col4:
#             total_checks = len(compat_df)
#             st.metric("Total Checks", total_checks)
#         
#         # Show summary
#         if error_count > 0:
#             st.error(f"🚨 **{error_count} compatibility error(s) found!** Review the table above for details.")
#         if warning_count > 0:
#             st.warning(f"⚠️ **{warning_count} compatibility warning(s) found.** Review recommended.")
#         if error_count == 0 and warning_count == 0:
#             st.success("✅ **All compatibility checks passed!**")
#         
#         # Export options
#         st.markdown("### 💾 Export Options")
#         col1, col2 = st.columns(2)
#         with col1:
#             csv = compat_df.to_csv(index=False)
#             st.download_button(
#                 label="📥 Download Full CSV",
#                 data=csv,
#                 file_name=f"openstack-compat-{datetime.now().strftime('%Y%m%d')}.csv",
#                 mime="text/csv"
#             )
#         with col2:
#             filtered_csv = filtered_compat_df.to_csv(index=False)
#             st.download_button(
#                 label="📥 Download Filtered CSV",
#                 data=filtered_csv,
#                 file_name=f"openstack-compat-filtered-{datetime.now().strftime('%Y%m%d')}.csv",
#                 mime="text/csv"
#             )
#     else:
#         st.warning("No compatibility checks match the current filters.")
# elif not compat_loaded:
#     st.info("💡 Click '🔄 Run Compatibility Analysis' to analyze OpenStack component compatibility, or ensure a previous analysis exists in the reports directory.")

# ---------------------------------------------------
# Top 10 Modified Files per Branch (COMMENTED OUT - MOVED TO TOP MOVING PARTS & UPDATES)
# ---------------------------------------------------
# st.markdown("## 🗂 Top 10 Modified Files per Branch")
# if branch_files_detail_df.empty:
#     st.info("No file change data available for the selected branches.")
# else:
#     branch_files_display = branch_files_detail_df.copy()
#     branch_files_display["Changes"] = branch_files_display["Changes"].astype(int)
#     render_editable_table(branch_files_display, key="modified_files_table")

# ---------------------------------------------------
# GitHub-style Contribution Calendar (COMMENTED OUT - MOVED TO TOP MOVING PARTS & UPDATES)
# ---------------------------------------------------
# st.markdown("## 🔥 GitHub-Style Contribution Calendar (Last 12 Months)")
# 
# calendar_raw = git("git log --pretty=format:'%an|%ad' --date=short")
# calendar_records = []
# for line in calendar_raw.split("\n"):
#     if "|" not in line:
#         continue
#     author, date_str = line.split("|", 1)
#     calendar_records.append([author.strip(), date_str.strip(), 1])
# 
# if calendar_records:
#     calendar_df = pd.DataFrame(calendar_records, columns=["author", "date", "commits"])
#     calendar_df["date"] = pd.to_datetime(calendar_df["date"])
# 
#     end_date = pd.Timestamp.today().normalize()
#     start_date = end_date - pd.Timedelta(days=365)
#     calendar_df = calendar_df[(calendar_df["date"] >= start_date) & (calendar_df["date"] <= end_date)]
# 
#     if calendar_df.empty:
#         st.info("No commit activity found for the last 12 months.")
#     else:
#         calendar_df["week"] = calendar_df["date"].dt.to_period("W")
#         week_range = pd.period_range(start=start_date.to_period("W"), end=end_date.to_period("W"), freq="W")
# 
#         weekly = calendar_df.groupby(["author", "week"])["commits"].sum().unstack(fill_value=0)
#         weekly = weekly.reindex(columns=week_range, fill_value=0)
#         weekly["total"] = weekly.sum(axis=1)
#         weekly = weekly.sort_values("total", ascending=False).drop(columns=["total"])
# 
#         week_labels = [period.start_time.strftime("%Y-%m-%d") for period in weekly.columns]
#         display_df = weekly.copy().astype(int)
#         display_df.columns = week_labels
# 
#         bar_color = "#2563eb"
#         styled_calendar = (
#             display_df.style
#             .format("{:.0f}")
#             .bar(axis=1, color=bar_color)
#         )
#         st.dataframe(styled_calendar, width="stretch")
# else:
#     st.info("No commit history found to build the calendar.")
# 
# # ---------------------------------------------------
# # Tables Section (COMMENTED OUT - MOVED TO TOP MOVING PARTS & UPDATES)
# # ---------------------------------------------------
# st.markdown("## 🌿 Top 10 Active Branches")
# render_editable_table(branch_df, key="top_branches_table")
# 
# st.markdown("## 🔄 Last 10 PRs (Merged)")
# if pr_df.empty:
#     st.info("No merged PR history available.")
# else:
#     render_editable_table(pr_df, key="pr_table")

# ---------------------------------------------------
# AI Analysis (Mockup) — Top File Trends & Risks (COMMENTED OUT - MOVED TO SO WHAT : AI FINDINGS)
# ---------------------------------------------------
# st.markdown("## 🤖 AI Analysis (Mockup) — Top Modified Files & Issue Trends")
# st.caption("Real AI agent analysis coming soon. All tables are editable for team notes.")
# 
# ai_insights = []
# insights_df = pd.DataFrame()
# 
# if file_df.empty:
#     st.info("No file change data to analyze.")
# else:
#     ai_insights = [analyze_file_risk(row["File"], row["Changes"]) for _, row in file_df.iterrows()]
#     insights_df = pd.DataFrame(ai_insights)
#     insights_df.rename(columns={"file": "File", "changes": "Changes", "issues": "Issues", "suggestion": "Suggested Action"}, inplace=True)
#     insights_df["Changes"] = insights_df["Changes"].astype(int)
#     render_editable_table(insights_df, key="ai_insights_table")
# 
#     issue_records = []
#     for _, row in insights_df.iterrows():
#         for issue in [item.strip() for item in row["Issues"].split(",")]:
#             if issue:
#                 issue_records.append({"Issue": issue, "File": row["File"]})
# 
#     st.markdown("### Issue Trend Summary")
#     if issue_records:
#         issue_df = pd.DataFrame(issue_records)
#         issue_summary_df = (
#             issue_df.groupby("Issue")
#             .agg(
#                 Files_Concerned=("File", lambda x: ", ".join(sorted(set(x)))),
#                 Files_Impacted=("File", "nunique"),
#             )
#             .reset_index()
#         )
#         render_editable_table(issue_summary_df, key="issue_summary_table")
#     else:
#         st.info("No issue trends detected yet.")
# 
#     st.markdown("### Suggested Actions")
#     suggested_actions_df = insights_df[["File", "Suggested Action"]]
#     render_editable_table(suggested_actions_df, key="suggested_actions_table")

# ---------------------------------------------------
# Engineering Risk Summary
# ---------------------------------------------------
st.markdown("## 🧾 Engineering Risk & Update Summary")

summary_rows = []
risk_lookup = {}
if not insights_df.empty:
    risk_lookup = insights_df.set_index("File").to_dict("index")

for _, branch_row in branch_df.iterrows():
    branch_name = branch_row["Branch"]
    branch_files = branch_files_detail_df[branch_files_detail_df["Branch"] == branch_name]
    top_file = branch_files.iloc[0]["File"] if not branch_files.empty else ""
    top_changes = int(branch_files.iloc[0]["Changes"]) if not branch_files.empty else 0
    risk_entry = risk_lookup.get(top_file, {})
    risk_notes = risk_entry.get("Issues", "No risk signals")
    updates = branch_updates_map.get(branch_name, [])
    summary_rows.append(
        {
            "Branch": branch_name,
            "Commits": branch_row["Commits"],
            "Updated Files": branch_row.get("Updated Files", 0),
            "Most Changed File": top_file,
            "File Changes": top_changes,
            "Risk Notes": risk_notes,
            "Recent Updates (Last 5)": " | ".join(updates) if updates else "No recent history",
        }
    )

if summary_rows:
    summary_df = pd.DataFrame(summary_rows)
    render_editable_table(summary_df, key="risk_summary_table")
else:
    st.info("No branch summary data available.")

if not insights_df.empty:
    riskiest = insights_df.sort_values("Changes", ascending=False).iloc[0]
    st.markdown(
        f"**Top Risky File to Check:** `{riskiest['File']}` — {riskiest['Issues']} (suggested: {riskiest['Suggested Action']})"
    )

# ---------------------------------------------------
# SO WHAT : AI Findings
# ---------------------------------------------------
st.markdown("## 🔍 SO WHAT : AI Findings")

# AI Analysis (Mockup) — Top Modified Files & Issue Trends
st.markdown("### 🤖 AI Analysis (Mockup) — Top Modified Files & Issue Trends")
st.caption("Real AI agent analysis coming soon. All tables are editable for team notes.")

# Compute AI insights if not already done
if file_df.empty:
    st.info("No file change data to analyze.")
else:
    # Only compute if insights_df is empty (not already computed)
    if insights_df.empty:
        ai_insights = [analyze_file_risk(row["File"], row["Changes"]) for _, row in file_df.iterrows()]
        insights_df = pd.DataFrame(ai_insights)
        insights_df.rename(columns={"file": "File", "changes": "Changes", "issues": "Issues", "suggestion": "Suggested Action"}, inplace=True)
        insights_df["Changes"] = insights_df["Changes"].astype(int)
    
    render_editable_table(insights_df, key="ai_insights_table_moved")

    issue_records = []
    for _, row in insights_df.iterrows():
        for issue in [item.strip() for item in row["Issues"].split(",")]:
            if issue:
                issue_records.append({"Issue": issue, "File": row["File"]})

    st.markdown("### Issue Trend Summary")
    if issue_records:
        issue_df = pd.DataFrame(issue_records)
        issue_summary_df = (
            issue_df.groupby("Issue")
            .agg(
                Files_Concerned=("File", lambda x: ", ".join(sorted(set(x)))),
                Files_Impacted=("File", "nunique"),
            )
            .reset_index()
        )
        render_editable_table(issue_summary_df, key="issue_summary_table_moved")
    else:
        st.info("No issue trends detected yet.")

    st.markdown("### Suggested Actions")
    suggested_actions_df = insights_df[["File", "Suggested Action"]]
    render_editable_table(suggested_actions_df, key="suggested_actions_table_moved")

# ---------------------------------------------------
# What Now ? - Recommended Actions and Key Insights
# ---------------------------------------------------
st.markdown("## ❓ What Now ?")

# Gauges for Key Metrics - Mercedes Style Big Gauges (COMMENTED OUT - MOVED TO DETAILED CONTRIBUTION BREAKDOWN)
# st.markdown("### 📊 Key Metrics Overview (Mercedes-Style Gauges)")
# 
# # Compute actual percentages from metrics
# top5_files_percent = 0
# top5_files_current = 0
# top5_files_total = 0
# 
# top5_contrib_percent = 0
# top5_contrib_current = 0
# top5_contrib_total = 0
# 
# top5_branches_percent = 0
# top5_branches_current = 0
# top5_branches_total = 0
# 
# # Calculate Top 5 Files percentage
# if not file_df.empty:
#     top5_files_total = file_df['Changes'].sum()
#     top5_files_current = file_df.head(5)['Changes'].sum()
#     if top5_files_total > 0:
#         top5_files_percent = round((top5_files_current / top5_files_total) * 100, 1)
# 
# # Calculate Top 5 Contributors percentage
# if not contrib_df.empty:
#     top5_contrib_total = contrib_df['Commits'].sum()
#     top5_contrib_current = contrib_df.head(5)['Commits'].sum()
#     if top5_contrib_total > 0:
#         top5_contrib_percent = round((top5_contrib_current / top5_contrib_total) * 100, 1)
# 
# # Calculate Top 5 Branches percentage
# if not branch_df.empty:
#     top5_branches_total = branch_df['Commits'].sum()
#     top5_branches_current = branch_df.head(5)['Commits'].sum()
#     if top5_branches_total > 0:
#         top5_branches_percent = round((top5_branches_current / top5_branches_total) * 100, 1)
# 
# # Render the 3 Mercedes-style gauges in 3 columns
# if PLOTLY_AVAILABLE:
#     col1, col2, col3 = st.columns(3)
#     
#     with col1:
#         if top5_files_total > 0:
#             st.plotly_chart(
#                 mercedes_gauge("Top 5 Files", top5_files_percent, int(top5_files_current), int(top5_files_total)),
#                 use_container_width=True
#             )
#         else:
#             st.info("No file data")
#     
#     with col2:
#         if top5_contrib_total > 0:
#             st.plotly_chart(
#                 mercedes_gauge("Top 5 Contributors", top5_contrib_percent, int(top5_contrib_current), int(top5_contrib_total)),
#                 use_container_width=True
#             )
#         else:
#             st.info("No contributor data")
#     
#     with col3:
#         if top5_branches_total > 0:
#             st.plotly_chart(
#                 mercedes_gauge("Top 5 Branches", top5_branches_percent, int(top5_branches_current), int(top5_branches_total)),
#                 use_container_width=True
#             )
#         else:
#             st.info("No branch data")
# else:
#     # Fallback to simple metrics if plotly not available
#     col1, col2, col3 = st.columns(3)
#     with col1:
#         if top5_files_total > 0:
#             st.metric("Top 5 Files", f"{top5_files_percent:.1f}%", f"{int(top5_files_current):,}/{int(top5_files_total):,} changes")
#         else:
#             st.info("No file data")
#     with col2:
#         if top5_contrib_total > 0:
#             st.metric("Top 5 Contributors", f"{top5_contrib_percent:.1f}%", f"{int(top5_contrib_current):,}/{int(top5_contrib_total):,} commits")
#         else:
#             st.info("No contributor data")
#     with col3:
#         if top5_branches_total > 0:
#             st.metric("Top 5 Branches", f"{top5_branches_percent:.1f}%", f"{int(top5_branches_current):,}/{int(top5_branches_total):,} commits")
#         else:
#             st.info("No branch data")
# 
# st.markdown("---")
# 
# # Top 5 Contributors Table (COMMENTED OUT - MOVED TO DETAILED CONTRIBUTION BREAKDOWN)
# # st.markdown("### 👥 Top 5 Contributors")
# # if not contrib_df.empty:
# #     top_5_contributors = contrib_df.head(5).copy()
# #     top_5_contributors['Rank'] = range(1, len(top_5_contributors) + 1)
# #     top_5_contributors_display = top_5_contributors[['Rank', 'Contributor', 'Commits']].copy()
# #     top_5_contributors_display.columns = ['Rank', 'Contributor', 'Commits']
# #     top_5_contributors_display['Commits'] = top_5_contributors_display['Commits'].apply(lambda x: f"{x:,}")
# #     st.dataframe(
# #         top_5_contributors_display,
# #         use_container_width=True,
# #         hide_index=True,
# #         column_config={
# #             "Rank": st.column_config.NumberColumn("Rank", width="small"),
# #             "Contributor": st.column_config.TextColumn("Contributor", width="large"),
# #             "Commits": st.column_config.TextColumn("Commits", width="medium")
# #         }
# #     )
# # else:
# #     st.info("No contributor data available.")
# 
# # Top Active Branches Table (COMMENTED OUT - MOVED TO DETAILED CONTRIBUTION BREAKDOWN)
# # st.markdown("### 🌿 Top 5 Active Branches")
# # if not branch_df.empty:
# #     top_5_branches = branch_df.head(5).copy()
# #     top_5_branches['Rank'] = range(1, len(top_5_branches) + 1)
# #     top_5_branches_display = top_5_branches[['Rank', 'Branch', 'Commits', 'Updated Files']].copy()
# #     top_5_branches_display.columns = ['Rank', 'Branch', 'Commits', 'Files Updated']
# #     top_5_branches_display['Commits'] = top_5_branches_display['Commits'].apply(lambda x: f"{x:,}")
# #     top_5_branches_display['Files Updated'] = top_5_branches_display['Files Updated'].apply(lambda x: f"{x:,}")
# #     st.dataframe(
# #         top_5_branches_display,
# #         use_container_width=True,
# #         hide_index=True,
# #         column_config={
# #             "Rank": st.column_config.NumberColumn("Rank", width="small"),
# #             "Branch": st.column_config.TextColumn("Branch", width="large"),
# #             "Commits": st.column_config.TextColumn("Commits", width="medium"),
# #             "Files Updated": st.column_config.TextColumn("Files Updated", width="medium")
# #         }
# #     )
# # else:
# #     st.info("No branch data available.")
# 
# # Top Moving Parts and Updates Table (COMMENTED OUT - MOVED TO DETAILED CONTRIBUTION BREAKDOWN)
# # st.markdown("### 🔥 Top Moving Parts & Updates")
# # if not file_df.empty:
# #     top_5_files = file_df.head(5).copy()
# #     top_5_files['Rank'] = range(1, len(top_5_files) + 1)
# #     
# #     # Merge with AI insights if available
# #     if not insights_df.empty:
# #         top_5_files_display = top_5_files[['Rank', 'File', 'Changes']].copy()
# #         top_5_files_display['Changes'] = top_5_files_display['Changes'].apply(lambda x: f"{x:,}")
# #         
# #         # Add AI insights columns
# #         issues_list = []
# #         recommendations_list = []
# #         for idx, row in top_5_files.iterrows():
# #             file_path = row['File']
# #             file_insights = insights_df[insights_df['File'] == file_path]
# #             if not file_insights.empty:
# #                 insight = file_insights.iloc[0]
# #                 issues_list.append(insight.get('Issues', 'No issues detected'))
# #                 recommendations_list.append(insight.get('Suggested Action', 'No specific action'))
# #             else:
# #                 issues_list.append('No analysis available')
# #                 recommendations_list.append('No recommendation')
# #         
# #         top_5_files_display['Issues'] = issues_list
# #         top_5_files_display['Recommendation'] = recommendations_list
# #         top_5_files_display.columns = ['Rank', 'File', 'Changes', 'Issues', 'Recommendation']
# #     else:
# #         top_5_files_display = top_5_files[['Rank', 'File', 'Changes']].copy()
# #         top_5_files_display['Changes'] = top_5_files_display['Changes'].apply(lambda x: f"{x:,}")
# #         top_5_files_display.columns = ['Rank', 'File', 'Changes']
# #     
# #     # Build column config dynamically
# #     column_config = {
# #         "Rank": st.column_config.NumberColumn("Rank", width="small"),
# #         "File": st.column_config.TextColumn("File", width="large"),
# #         "Changes": st.column_config.TextColumn("Changes", width="medium")
# #     }
# #     if 'Issues' in top_5_files_display.columns:
# #         column_config["Issues"] = st.column_config.TextColumn("Issues", width="large")
# #     if 'Recommendation' in top_5_files_display.columns:
# #         column_config["Recommendation"] = st.column_config.TextColumn("Recommendation", width="large")
# #     
# #     st.dataframe(
# #         top_5_files_display,
# #         use_container_width=True,
# #         hide_index=True,
# #         column_config=column_config
# #     )
# # else:
# #     st.info("No file change data available.")

# Recommended Actions Table
st.markdown("### ✅ Recommended Actions")
recommended_actions_rows = []

# Actions from AI analysis
try:
    has_insights = not insights_df.empty
except (NameError, AttributeError):
    has_insights = False

if has_insights:
    for idx, row in insights_df.head(10).iterrows():
        file_path = row.get('File', 'Unknown')
        suggestion = row.get('Suggested Action', 'No specific action')
        changes = row.get('Changes', 0)
        recommended_actions_rows.append({
            'Priority': 'High' if changes > 100 else 'Medium' if changes > 50 else 'Low',
            'File': file_path,
            'Changes': changes,
            'Action': suggestion
        })

# Additional system-level actions
stale = branch_df[branch_df["Commits"] == 0]
if not stale.empty:
    recommended_actions_rows.append({
        'Priority': 'Medium',
        'File': 'System',
        'Changes': len(stale),
        'Action': f'Review stale branches: {len(stale)} branch(es) with zero commits — consider cleanup.'
    })

if len(pr_df) < 3:
    recommended_actions_rows.append({
        'Priority': 'Medium',
        'File': 'System',
        'Changes': len(pr_df),
        'Action': 'Low PR activity detected — development pace might be slowing. Consider reviewing blockers.'
    })

if not contrib_df.empty:
    top_dev = contrib_df.iloc[0]
    recommended_actions_rows.append({
        'Priority': 'Low',
        'File': 'System',
        'Changes': top_dev['Commits'],
        'Action': f"Recognize top contributor: {top_dev['Contributor']} with {top_dev['Commits']} commits this cycle."
    })

if not file_df.empty:
    volatile = file_df.iloc[0]
    recommended_actions_rows.append({
        'Priority': 'High',
        'File': volatile['File'],
        'Changes': volatile['Changes'],
        'Action': f"Review high-churn file: {volatile['File']} has {volatile['Changes']} changes — consider refactoring or stabilization."
    })

# Display as table
if recommended_actions_rows:
    actions_df = pd.DataFrame(recommended_actions_rows)
    # Convert Priority to numeric for proper sorting (High=3, Medium=2, Low=1)
    priority_map = {'High': 3, 'Medium': 2, 'Low': 1}
    actions_df['_priority_sort'] = actions_df['Priority'].map(priority_map)
    # Store original Changes as numeric for sorting
    actions_df['_changes_numeric'] = pd.to_numeric(actions_df['Changes'], errors='coerce')
    actions_df = actions_df.sort_values(['_priority_sort', '_changes_numeric'], ascending=[False, False])
    actions_df = actions_df.drop(columns=['_priority_sort', '_changes_numeric'])
    # Format Changes for display
    actions_df['Changes'] = actions_df['Changes'].apply(lambda x: f"{int(x):,}" if isinstance(x, (int, float)) and not pd.isna(x) else str(x))
    
    st.dataframe(
        actions_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Priority": st.column_config.TextColumn("Priority", width="small"),
            "File": st.column_config.TextColumn("File", width="medium"),
            "Changes": st.column_config.TextColumn("Changes", width="small"),
            "Action": st.column_config.TextColumn("Action", width="large")
        }
    )
else:
    st.info("No specific actions recommended at this time.")

st.success("Dashboard loaded successfully.")
