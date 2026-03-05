"""
Uses Claude AI to read all scraped articles and editorially select
the top 10 most important dual-use / European defense tech stories,
writing a crisp summary for each.
"""

import json
import os
import logging
import anthropic
from config import CLAUDE_MODEL, TOP_N_STORIES, MAX_INPUT_ARTICLES

log = logging.getLogger(__name__)


SYSTEM_PROMPT = """You are the editor of "Dual-Use Daily", a daily briefing for European
founders, investors, and policy-makers working at the intersection of defense, deep tech,
and commercial innovation. Your readers care about:

- Funding rounds, exits, and IPOs of European dual-use / defense tech startups
- New contracts with NATO, EU defence bodies, or national ministries
- Policy changes: EU Defence Fund, NATO DIANA, EDA, national procurement
- Technology breakthroughs in AI, autonomous systems, cyber, space, quantum, and materials
- Key hires, partnerships, or M&A in the sector
- Geopolitical events that directly affect the European defense tech ecosystem

You value: timeliness, strategic relevance, clarity, and European focus.
"""

SELECTION_PROMPT = """Below is a list of {n} articles scraped today from various sources.

Select the {top} most important and interesting stories for a European dual-use startup
audience. Prioritise European news and companies. Exclude pure US/Asia stories unless
they have direct implications for European defense tech.

For each selected story return:
- A sharp, informative headline (max 12 words)
- A 2–3 sentence editorial summary explaining what happened and why it matters
- The original source URL (exactly as provided)
- The source name

Return ONLY a valid JSON array of {top} objects with these fields:
  "rank", "headline", "summary", "url", "source"

Articles:
{articles}
"""


def _format_articles(articles: list[dict]) -> str:
    lines = []
    for i, a in enumerate(articles[:MAX_INPUT_ARTICLES], 1):
        lines.append(
            f"[{i}] SOURCE: {a['source']}\n"
            f"    TITLE: {a['title']}\n"
            f"    URL: {a['url']}\n"
            f"    SNIPPET: {a['summary'][:200]}\n"
        )
    return "\n".join(lines)


def curate(articles: list[dict]) -> list[dict]:
    """Call Claude to select and summarise the top stories. Returns list of story dicts."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY not set in environment")

    client = anthropic.Anthropic(api_key=api_key)

    formatted = _format_articles(articles)
    prompt = SELECTION_PROMPT.format(
        n=min(len(articles), MAX_INPUT_ARTICLES),
        top=TOP_N_STORIES,
        articles=formatted,
    )

    log.info(f"Sending {min(len(articles), MAX_INPUT_ARTICLES)} articles to Claude ({CLAUDE_MODEL})...")

    message = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text.strip()

    # Extract JSON if wrapped in markdown code block
    if "```" in raw:
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    stories = json.loads(raw)
    log.info(f"Claude selected {len(stories)} stories")
    return stories


def curate_with_fallback(articles: list[dict]) -> list[dict]:
    """Try Claude; if it fails (no API key, etc.) fall back to the newest articles."""
    try:
        return curate(articles)
    except Exception as e:
        log.warning(f"Claude curation failed ({e}) — falling back to chronological top {TOP_N_STORIES}")
        fallback = []
        for i, a in enumerate(articles[:TOP_N_STORIES], 1):
            fallback.append({
                "rank": i,
                "headline": a["title"],
                "summary": a["summary"] or "No summary available.",
                "url": a["url"],
                "source": a["source"],
            })
        return fallback
