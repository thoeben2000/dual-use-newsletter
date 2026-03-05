#!/usr/bin/env python3
"""
Daily scheduler. Keeps running and fires the pipeline at RUN_AT_HOUR each day.

Usage:  python scheduler.py
Or use cron instead:
    0 7 * * * cd /path/to/dual-use-newsletter && python run.py --send
"""

import schedule
import time
import os
import logging
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

RUN_AT = os.getenv("RUN_AT_HOUR", "07:00")
SEND   = os.getenv("SEND_EMAIL", "false").lower() == "true"


def job():
    from run import main
    main(send_email=SEND)


if __name__ == "__main__":
    log.info(f"Scheduler ready — fires daily at {RUN_AT} (SEND_EMAIL={SEND})")
    schedule.every().day.at(RUN_AT).do(job)
    job()  # run immediately on start
    while True:
        schedule.run_pending()
        time.sleep(60)
