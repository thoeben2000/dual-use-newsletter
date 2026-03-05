#!/usr/bin/env python3
"""
Run the full pipeline once: scrape → curate → generate → (optionally) send.

Usage:
    python run.py            # generate only, no email
    python run.py --send     # generate + send email
"""

import argparse
import logging
import os
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)
log = logging.getLogger(__name__)


def main(send_email: bool = False):
    from scraper import collect_all
    from curator import curate_with_fallback
    from generator import generate, save
    from sender import send

    log.info("=== Dual-Use Daily pipeline starting ===")

    articles = collect_all()
    if not articles:
        log.error("No articles collected — aborting.")
        return

    stories = curate_with_fallback(articles)

    html = generate(stories)
    path = save(html)
    log.info(f"Newsletter saved → {path}")

    if send_email:
        ok, msg = send(html)
        log.info(f"Email: {msg}")
    else:
        log.info("Email skipped (run with --send to deliver)")

    log.info("=== Done ===")
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--send", action="store_true", help="Send email after generating")
    args = parser.parse_args()
    main(send_email=args.send)
