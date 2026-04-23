# The Placement — Recruiter Daily Newsletter

Generates and publishes a daily recruiter newsletter to a public GitHub Pages site.

## How it works

1. Searches the web (Tavily) across 12 topic areas
2. Synthesizes with Claude into a structured newsletter
3. Renders to a styled HTML page under `docs/issues/YYYY-MM-DD.html`
4. Updates the `docs/index.html` archive index
5. Commits + pushes to GitHub → GitHub Pages serves it live

## Setup

### 1. Install dependencies

```bash
cd recruiter-newsletter
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Add your API keys

```bash
cp .env.example .env
# Fill in ANTHROPIC_API_KEY and TAVILY_API_KEY
```

| Key | Where to get it |
|-----|----------------|
| `ANTHROPIC_API_KEY` | console.anthropic.com → API Keys |
| `TAVILY_API_KEY` | app.tavily.com → Dashboard (free tier works) |

### 3. Push to GitHub + enable Pages

```bash
git init
git remote add origin https://github.com/YOUR_USERNAME/recruiter-daily.git
git add .
git commit -m "init"
git push -u origin main
```

Then on GitHub: **Settings → Pages → Source → Deploy from branch → `main` → `/docs`**

Your site will be live at: `https://YOUR_USERNAME.github.io/recruiter-daily`

### 4. Configure git identity (if needed)

```bash
git config user.email "you@example.com"
git config user.name "Your Name"
```

## Run manually

```bash
source .venv/bin/activate
python main.py
```

## Schedule (already configured)

Runs automatically every weekday at 7am PT via cron.
Logs go to `newsletter.log`.

```
tail -f newsletter.log
```
