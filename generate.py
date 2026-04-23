import anthropic
import os
from datetime import date
from search import search, format_results, SEARCH_QUERIES

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
TODAY = date.today().strftime("%B %d, %Y")


def gather_research() -> dict[str, str]:
    print("🔍 Searching for today's data...")
    research = {}
    for key, query in SEARCH_QUERIES.items():
        print(f"  → {key}")
        results = search(query)
        research[key] = format_results(results)
    return research


SYSTEM_PROMPT = """You are a sharp, opinionated recruiting industry analyst writing a daily newsletter for senior technical recruiters and hiring leaders at startups and growth-stage companies.

Your voice is:
- Direct and confident — no filler, no obvious advice
- Data-informed — cite specific numbers, companies, roles when available
- Practical — every section should give the reader something actionable
- A little contrarian — call out hype, highlight what's actually working

Format your output as structured markdown. Use clean headers, bullet points where it helps readability, and bold key data points. Keep each section tight — 2–4 punchy paragraphs or bullet clusters max."""


def build_prompt(research: dict[str, str]) -> str:
    return f"""Today is {TODAY}. Write the daily recruiter newsletter using the research below.

Structure it with these sections in order:

1. **Today's Market Pulse** — 3–5 bullet layoff/hiring news items. Curated, not exhaustive. Flag which are signal vs. noise.

2. **Funding → Hiring Watch** — Companies that raised recently and are likely to hire. Name them, note stage, note what roles they'll probably open.

3. **Role Demand Snapshot** — What's hot, what's cooling. Be specific: AI/ML, backend, infra, data, etc. Include geo signals (SF, NYC, remote).

4. **Comp Intel** — Real offer data or trends. Base/equity/bonus by role and level where available. What candidates are expecting vs. what's being offered. Close rates.

5. **Candidate Spotlight** — Synthesize what top-of-market candidates look like right now. Skills in demand, comp expectations, what it takes to close them.

6. **Startups Hiring Aggressively** — 3–5 companies building out teams right now. Stage, function, velocity signal.

7. **Outreach & Sourcing** — One tactical template or sourcing move that's working. Keep it concrete and steal-worthy.

8. **What Not To Do** — One mistake, overrated tactic, or contrarian take. Short and sharp.

9. **Tool of the Day** — One recruiting/sourcing tool worth knowing. What it does, who it's for, why it matters now.

---

RESEARCH DATA:

### Layoffs & Market:
{research['layoffs']}

### Hiring Trends:
{research['hiring_trends']}

### Funding & Hiring:
{research['funding_hiring']}

### Role Demand:
{research['role_demand']}

### Geo Trends:
{research['geo_trends']}

### Comp Data:
{research['comp_data']}

### Candidate Market:
{research['candidate_market']}

### Startups Hiring:
{research['startups_hiring']}

### Outreach Templates:
{research['outreach_templates']}

### Sourcing Strategies:
{research['sourcing_strategies']}

### Hiring Mistakes:
{research['hiring_mistakes']}

### Tools:
{research['tools']}
"""


def generate_newsletter(research: dict[str, str]) -> str:
    print("✍️  Generating newsletter with Claude...")
    prompt = build_prompt(research)

    message = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )

    return message.content[0].text
