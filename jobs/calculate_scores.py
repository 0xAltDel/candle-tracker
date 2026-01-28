#!/usr/bin/env python3
"""Calculate social scores for all entities."""

import os
import sys
from datetime import date, timedelta

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models import db, Mention
from app.services.sentiment import analyze_unprocessed_mentions
from app.services.scoring import calculate_scores_for_date


def calculate_scores(score_date: date = None, backfill_weeks: int = 0):
    """Calculate social scores.

    Args:
        score_date: Date to calculate scores for (defaults to today)
        backfill_weeks: Number of historical weeks to also calculate
    """
    app = create_app()

    with app.app_context():
        # First, analyze any mentions without sentiment scores
        print("Analyzing sentiment for unprocessed mentions...")
        unprocessed = Mention.query.filter(Mention.sentiment_score.is_(None)).count()
        if unprocessed > 0:
            print(f"Found {unprocessed} mentions without sentiment scores")
            processed = analyze_unprocessed_mentions()
            print(f"Analyzed {processed} mentions")
        else:
            print("All mentions already have sentiment scores")

        # Calculate scores for the target date
        if score_date is None:
            score_date = date.today()

        print(f"\nCalculating scores for {score_date}...")
        count = calculate_scores_for_date(score_date)
        print(f"Created/updated {count} scores")

        # Optionally backfill historical scores
        if backfill_weeks > 0:
            print(f"\nBackfilling {backfill_weeks} weeks of historical scores...")
            for i in range(1, backfill_weeks + 1):
                historical_date = score_date - timedelta(weeks=i)
                print(f"  Calculating scores for {historical_date}...")
                count = calculate_scores_for_date(historical_date)
                print(f"    Created/updated {count} scores")

        # Print summary
        from app.models import SocialScore
        total_scores = SocialScore.query.filter_by(score_date=score_date).count()
        trending = SocialScore.query.filter_by(score_date=score_date, classification='trending').count()
        hidden_gems = SocialScore.query.filter_by(score_date=score_date, classification='hidden_gem').count()
        controversial = SocialScore.query.filter_by(score_date=score_date, classification='controversial').count()
        timeless = SocialScore.query.filter_by(score_date=score_date, classification='timeless').count()

        print(f"\n{'='*50}")
        print("SCORING COMPLETE")
        print(f"Date: {score_date}")
        print(f"Total scores: {total_scores}")
        print(f"Classifications:")
        print(f"  - Trending: {trending}")
        print(f"  - Hidden Gems: {hidden_gems}")
        print(f"  - Controversial: {controversial}")
        print(f"  - Timeless: {timeless}")
        print('='*50)


def main():
    """Run score calculation from command line."""
    import argparse

    parser = argparse.ArgumentParser(description='Calculate social scores')
    parser.add_argument('--date', '-d', type=str,
                        help='Date to calculate for (YYYY-MM-DD, default: today)')
    parser.add_argument('--backfill', '-b', type=int, default=0,
                        help='Number of historical weeks to backfill')

    args = parser.parse_args()

    if args.date:
        score_date = date.fromisoformat(args.date)
    else:
        score_date = None

    calculate_scores(score_date, args.backfill)


if __name__ == '__main__':
    main()
