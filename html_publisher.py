import os
import re
import json
import subprocess
from datetime import date
from pathlib import Path

DOCS_DIR = Path(__file__).parent / "docs"
ISSUES_DIR = DOCS_DIR / "issues"
ARCHIVE_FILE = DOCS_DIR / "archive.json"

SITE_TITLE = "The Placement — Daily Recruiter Intelligence"
SITE_DESCRIPTION = "Layoffs, comp data, candidate intel, and sourcing tactics — curated daily for technical recruiters."


# ── Markdown → HTML ──────────────────────────────────────────────────────────

def md_inline(text: str) -> str:
    """Convert inline bold/italic markdown to HTML."""
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', text)
    return text


def md_to_html(markdown: str) -> str:
    html_parts = []
    lines = markdown.strip().split("\n")
    in_ul = False
    i = 0

    def close_ul():
        nonlocal in_ul
        if in_ul:
            html_parts.append("</ul>")
            in_ul = False

    while i < len(lines):
        line = lines[i].rstrip()

        if not line:
            close_ul()
            i += 1
            continue

        if line.startswith("# "):
            close_ul()
            html_parts.append(f'<h1>{md_inline(line[2:])}</h1>')
        elif line.startswith("## "):
            close_ul()
            html_parts.append(f'<h2>{md_inline(line[3:])}</h2>')
        elif line.startswith("### "):
            close_ul()
            html_parts.append(f'<h3>{md_inline(line[4:])}</h3>')
        elif line.startswith("- ") or line.startswith("• "):
            if not in_ul:
                html_parts.append("<ul>")
                in_ul = True
            html_parts.append(f'<li>{md_inline(line[2:])}</li>')
        elif line.startswith("---"):
            close_ul()
            html_parts.append("<hr>")
        else:
            close_ul()
            html_parts.append(f'<p>{md_inline(line)}</p>')

        i += 1

    close_ul()
    return "\n".join(html_parts)


# ── HTML templates ────────────────────────────────────────────────────────────

CSS = """
:root {
  --bg: #0f0f0f;
  --surface: #1a1a1a;
  --surface2: #222;
  --border: #2e2e2e;
  --accent: #e8ff47;
  --accent2: #47c8ff;
  --text: #e8e8e8;
  --muted: #888;
  --max-w: 740px;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
html { font-size: 16px; }
body {
  background: var(--bg);
  color: var(--text);
  font-family: 'Georgia', 'Times New Roman', serif;
  line-height: 1.75;
  padding: 0 1rem 4rem;
}
.wrapper { max-width: var(--max-w); margin: 0 auto; }

/* Header */
.site-header {
  border-bottom: 1px solid var(--border);
  padding: 2rem 0 1.5rem;
  margin-bottom: 2.5rem;
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 1rem;
  flex-wrap: wrap;
}
.site-header .logo {
  font-family: 'Helvetica Neue', Arial, sans-serif;
  font-size: 1.1rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--accent);
  text-decoration: none;
}
.site-header .issue-date {
  font-family: 'Helvetica Neue', Arial, sans-serif;
  font-size: 0.8rem;
  color: var(--muted);
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

/* Issue title */
.issue-title {
  font-family: 'Helvetica Neue', Arial, sans-serif;
  font-size: clamp(1.6rem, 4vw, 2.4rem);
  font-weight: 800;
  line-height: 1.2;
  margin-bottom: 2rem;
  color: #fff;
}

/* Body content */
h1 { font-size: 1.7rem; margin: 2.5rem 0 1rem; color: #fff; }
h2 {
  font-family: 'Helvetica Neue', Arial, sans-serif;
  font-size: 0.75rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--accent);
  margin: 3rem 0 1rem;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid var(--border);
}
h3 {
  font-size: 1.1rem;
  margin: 1.5rem 0 0.5rem;
  color: #fff;
}
p { margin-bottom: 1rem; color: var(--text); }
ul { margin: 0.5rem 0 1.25rem 1.25rem; }
li { margin-bottom: 0.4rem; }
hr { border: none; border-top: 1px solid var(--border); margin: 2.5rem 0; }
strong { color: #fff; }
a { color: var(--accent2); text-decoration: none; }
a:hover { text-decoration: underline; }

/* Footer */
.site-footer {
  margin-top: 4rem;
  padding-top: 1.5rem;
  border-top: 1px solid var(--border);
  font-family: 'Helvetica Neue', Arial, sans-serif;
  font-size: 0.78rem;
  color: var(--muted);
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 0.5rem;
}

/* Archive page */
.archive-grid { display: flex; flex-direction: column; gap: 0.5rem; margin-top: 1.5rem; }
.archive-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.9rem 1.1rem;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 6px;
  text-decoration: none;
  color: var(--text);
  transition: border-color 0.15s;
}
.archive-item:hover { border-color: var(--accent); text-decoration: none; }
.archive-item .ai-date {
  font-family: 'Helvetica Neue', Arial, sans-serif;
  font-size: 0.78rem;
  color: var(--muted);
  letter-spacing: 0.04em;
}
.archive-item .ai-label { font-size: 0.95rem; }
.archive-item .ai-arrow { color: var(--accent); font-size: 1rem; }
"""


def _page(body_html: str, title: str, description: str, canonical: str = "") -> str:
    canon_tag = f'<link rel="canonical" href="{canonical}">' if canonical else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
{canon_tag}
<style>{CSS}</style>
</head>
<body>
<div class="wrapper">
{body_html}
</div>
</body>
</html>"""


def _header(date_label: str) -> str:
    return f"""<header class="site-header">
  <a class="logo" href="../index.html">The Placement</a>
  <span class="issue-date">{date_label}</span>
</header>"""


def _footer(today_str: str) -> str:
    return f"""<footer class="site-footer">
  <span>The Placement — generated {today_str}</span>
  <a href="../index.html">← All issues</a>
</footer>"""


# ── Archive index ─────────────────────────────────────────────────────────────

def _load_archive() -> list[dict]:
    if ARCHIVE_FILE.exists():
        return json.loads(ARCHIVE_FILE.read_text())
    return []


def _save_archive(entries: list[dict]):
    ARCHIVE_FILE.write_text(json.dumps(entries, indent=2))


def _render_index(entries: list[dict]):
    items_html = ""
    for e in entries:
        items_html += f"""<a class="archive-item" href="issues/{e['filename']}">
  <span class="ai-label">Recruiter Daily — {e['label']}</span>
  <span class="ai-date">{e['label']}</span>
  <span class="ai-arrow">→</span>
</a>\n"""

    body = f"""<header class="site-header">
  <span class="logo">The Placement</span>
  <span class="issue-date">Daily Recruiter Intelligence</span>
</header>
<h1 class="issue-title">Every issue,<br>in one place.</h1>
<p style="color:var(--muted);font-family:'Helvetica Neue',Arial,sans-serif;font-size:.9rem;">
  Layoffs · comp data · candidate intel · sourcing tactics — curated daily.
</p>
<div class="archive-grid">{items_html}</div>
<footer class="site-footer"><span>The Placement</span></footer>"""

    return _page(body, SITE_TITLE, SITE_DESCRIPTION)


# ── Main publish function ─────────────────────────────────────────────────────

def publish(markdown: str) -> str:
    """Save newsletter as HTML, update archive index, git commit + push. Returns issue URL path."""
    today = date.today()
    date_str = today.strftime("%Y-%m-%d")
    date_label = today.strftime("%B %d, %Y")
    filename = f"{date_str}.html"

    DOCS_DIR.mkdir(exist_ok=True)
    ISSUES_DIR.mkdir(exist_ok=True)

    # Render issue page
    content_html = md_to_html(markdown)
    issue_body = f"""{_header(date_label)}
<h1 class="issue-title">Recruiter Daily<br>{date_label}</h1>
<div class="content">{content_html}</div>
{_footer(date_label)}"""

    issue_html = _page(
        issue_body,
        f"Recruiter Daily — {date_label} | The Placement",
        f"Recruiter intelligence for {date_label}: layoffs, comp data, candidate trends, sourcing tactics.",
    )
    issue_path = ISSUES_DIR / filename
    issue_path.write_text(issue_html)
    print(f"📄 Issue written: {issue_path}")

    # Update archive
    entries = _load_archive()
    if not any(e["filename"] == filename for e in entries):
        entries.insert(0, {"filename": filename, "label": date_label, "date": date_str})
        _save_archive(entries)

    # Re-render index
    index_html = _render_index(entries)
    (DOCS_DIR / "index.html").write_text(index_html)
    print("🗂  Archive index updated")

    # Git commit + push
    repo_root = Path(__file__).parent
    subprocess.run(["git", "add", "docs/"], cwd=repo_root, check=True)
    subprocess.run(
        ["git", "commit", "-m", f"newsletter: {date_label}"],
        cwd=repo_root, check=True,
    )
    subprocess.run(["git", "push"], cwd=repo_root, check=True)
    print("🚀 Pushed to GitHub")

    return f"issues/{filename}"
