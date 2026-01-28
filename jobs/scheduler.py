#!/usr/bin/env python3
"""Scheduler for running periodic jobs."""

import os
import sys
import logging
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('candle_scheduler')


def job_fetch_reddit():
    """Scheduled job to fetch Reddit mentions."""
    logger.info("Starting scheduled Reddit fetch...")

    from app import create_app
    from app.models import db
    from app.services.reddit import RedditScraper, get_or_create_reddit_source, store_mention
    from app.services.entity_matcher import get_matcher

    app = create_app()

    with app.app_context():
        subreddits = app.config.get('REDDIT_SUBREDDITS', ['luxurycandles', 'candles'])

        if not app.config.get('REDDIT_CLIENT_ID'):
            logger.error("Reddit API not configured, skipping fetch")
            return

        try:
            scraper = RedditScraper()
            matcher = get_matcher()
            matcher.load_entities()

            for subreddit_name in subreddits:
                logger.info(f"Fetching from r/{subreddit_name}...")
                source = get_or_create_reddit_source(subreddit_name)

                count = 0
                for post_data in scraper.fetch_subreddit_posts(subreddit_name,
                                                                limit=100,
                                                                time_filter='week'):
                    mention = store_mention(source, post_data)
                    if mention.id is None:
                        db.session.flush()
                        matcher.process_mention(mention)
                    count += 1

                source.last_fetch = datetime.utcnow()
                db.session.commit()
                logger.info(f"Fetched {count} posts from r/{subreddit_name}")

        except Exception as e:
            logger.error(f"Error in Reddit fetch job: {e}")


def job_calculate_scores():
    """Scheduled job to calculate social scores."""
    logger.info("Starting scheduled score calculation...")

    from app import create_app
    from app.services.sentiment import analyze_unprocessed_mentions
    from app.services.scoring import calculate_scores_for_date
    from datetime import date

    app = create_app()

    with app.app_context():
        try:
            # Analyze sentiment first
            processed = analyze_unprocessed_mentions()
            logger.info(f"Analyzed sentiment for {processed} mentions")

            # Calculate scores
            count = calculate_scores_for_date(date.today())
            logger.info(f"Calculated {count} scores")

        except Exception as e:
            logger.error(f"Error in score calculation job: {e}")


def create_scheduler() -> BlockingScheduler:
    """Create and configure the scheduler.

    Returns:
        Configured BlockingScheduler
    """
    scheduler = BlockingScheduler()

    # Fetch Reddit every Sunday at 2:00 AM
    scheduler.add_job(
        job_fetch_reddit,
        CronTrigger(day_of_week='sun', hour=2, minute=0),
        id='fetch_reddit',
        name='Fetch Reddit Mentions',
        replace_existing=True
    )

    # Calculate scores every Sunday at 4:00 AM (after fetch completes)
    scheduler.add_job(
        job_calculate_scores,
        CronTrigger(day_of_week='sun', hour=4, minute=0),
        id='calculate_scores',
        name='Calculate Social Scores',
        replace_existing=True
    )

    return scheduler


def main():
    """Run the scheduler."""
    import argparse

    parser = argparse.ArgumentParser(description='Run the job scheduler')
    parser.add_argument('--run-now', choices=['fetch', 'scores', 'all'],
                        help='Run a job immediately instead of scheduling')

    args = parser.parse_args()

    if args.run_now:
        if args.run_now in ('fetch', 'all'):
            job_fetch_reddit()
        if args.run_now in ('scores', 'all'):
            job_calculate_scores()
        return

    logger.info("Starting Candle Tracker Scheduler...")
    scheduler = create_scheduler()

    # Print scheduled jobs
    logger.info("Scheduled jobs:")
    for job in scheduler.get_jobs():
        logger.info(f"  - {job.name}: {job.trigger}")

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped")


if __name__ == '__main__':
    main()
