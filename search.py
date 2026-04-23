import os
from tavily import TavilyClient
from datetime import date

_client = None

def get_client():
    global _client
    if _client is None:
        _client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
    return _client


def search(query: str, max_results: int = 5) -> list[dict]:
    results = get_client().search(
        query=query,
        search_depth="advanced",
        max_results=max_results,
        include_answer=False,
    )
    return results.get("results", [])


def format_results(results: list[dict]) -> str:
    lines = []
    for r in results:
        lines.append(f"**{r.get('title', '')}**")
        lines.append(r.get("url", ""))
        lines.append(r.get("content", "")[:400])
        lines.append("")
    return "\n".join(lines)


TODAY = date.today().strftime("%B %d, %Y")

SEARCH_QUERIES = {
    "layoffs": f"tech layoffs {TODAY} site:techcrunch.com OR site:bloomberg.com OR site:layoffs.fyi",
    "hiring_trends": f"tech hiring slowdown acceleration trends {TODAY}",
    "funding_hiring": f"startup funding announcement hiring {TODAY} site:techcrunch.com OR site:venturebeat.com",
    "role_demand": f"software engineer job demand AI backend infrastructure roles 2026",
    "geo_trends": f"tech jobs San Francisco NYC remote work trends 2026",
    "comp_data": f"software engineer salary compensation offer data 2026 levels.fyi",
    "candidate_market": f"tech talent market candidate expectations compensation 2026",
    "startups_hiring": f"recently funded startup aggressively hiring 2026 site:techcrunch.com",
    "outreach_templates": f"recruiter outreach template cold message response rate 2026",
    "sourcing_strategies": f"technical recruiter sourcing strategy find engineers 2026",
    "hiring_mistakes": f"recruiting mistakes hiring process problems 2026",
    "tools": f"AI recruiting tools sourcing automation 2026",
}
