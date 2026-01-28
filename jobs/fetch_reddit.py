#!/usr/bin/env python3
"""Fetch Reddit posts and comments from candle-related subreddits."""

import os
import sys
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models import db, DataSource
from app.services.reddit import RedditScraper, get_or_create_reddit_source, store_mention
from app.services.entity_matcher import get_matcher


def fetch_reddit_mentions(subreddits: list = None, include_comments: bool = True,
                          limit: int = 1000, process_entities: bool = True):
    """Fetch mentions from Reddit subreddits.

    Args:
        subreddits: List of subreddit names to fetch from
        include_comments: Whether to fetch comments on posts
        limit: Maximum posts per subreddit
        process_entities: Whether to run entity matching
    """
    app = create_app()

    with app.app_context():
        # Default subreddits from config
        if subreddits is None:
            subreddits = app.config.get('REDDIT_SUBREDDITS', ['luxurycandles', 'candles', 'homefragrance'])

        # Check if credentials are configured
        if not app.config.get('REDDIT_CLIENT_ID') or not app.config.get('REDDIT_CLIENT_SECRET'):
            print("ERROR: Reddit API credentials not configured.")
            print("Please set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET in your .env file.")
            print("\nTo get Reddit API credentials:")
            print("1. Go to https://www.reddit.com/prefs/apps")
            print("2. Click 'Create App' or 'Create Another App'")
            print("3. Fill in the form:")
            print("   - Name: CandleTracker (or any name)")
            print("   - Type: script")
            print("   - Redirect URI: http://localhost:8000 (not used but required)")
            print("4. Note the client ID (under app name) and client secret")
            return

        try:
            scraper = RedditScraper()
        except ValueError as e:
            print(f"ERROR: {e}")
            return

        # Load entity matcher if processing
        matcher = get_matcher() if process_entities else None
        if matcher:
            matcher.load_entities()

        total_posts = 0
        total_comments = 0
        total_new = 0

        for subreddit_name in subreddits:
            print(f"\n{'='*50}")
            print(f"Fetching from r/{subreddit_name}...")
            print('='*50)

            source = get_or_create_reddit_source(subreddit_name)
            is_initial_fetch = source.last_fetch is None

            post_count = 0
            comment_count = 0
            new_count = 0

            try:
                # Fetch posts
                time_filter = 'all' if is_initial_fetch else 'week'
                print(f"Fetching posts (time_filter={time_filter}, limit={limit})...")

                for post_data in scraper.fetch_subreddit_posts(subreddit_name,
                                                                limit=limit,
                                                                time_filter=time_filter):
                    mention = store_mention(source, post_data)
                    post_count += 1

                    if mention.id is None:  # New mention
                        db.session.flush()
                        new_count += 1

                        # Process entity matching
                        if matcher:
                            entities = matcher.process_mention(mention)
                            if entities:
                                print(f"  [POST] {post_data.get('title', '')[:50]}... -> {len(entities)} entities")

                    # Fetch comments for this post
                    if include_comments and mention.comments_count > 0:
                        try:
                            post_id = post_data['external_id'].replace('post_', '')
                            for comment_data in scraper.fetch_post_comments(post_id):
                                comment_mention = store_mention(source, comment_data)
                                comment_count += 1

                                if comment_mention.id is None:
                                    db.session.flush()
                                    if matcher:
                                        matcher.process_mention(comment_mention)

                        except Exception as e:
                            print(f"  Warning: Error fetching comments for post {post_id}: {e}")

                    # Commit periodically
                    if post_count % 50 == 0:
                        db.session.commit()
                        print(f"  Progress: {post_count} posts, {comment_count} comments")

                # Update last fetch time
                source.last_fetch = datetime.utcnow()
                db.session.commit()

                total_posts += post_count
                total_comments += comment_count
                total_new += new_count

                print(f"Completed r/{subreddit_name}: {post_count} posts, {comment_count} comments ({new_count} new)")

            except Exception as e:
                print(f"ERROR fetching r/{subreddit_name}: {e}")
                db.session.rollback()

        print(f"\n{'='*50}")
        print("FETCH COMPLETE")
        print(f"Total: {total_posts} posts, {total_comments} comments")
        print(f"New mentions: {total_new}")
        print('='*50)


def main():
    """Run the Reddit fetcher from command line."""
    import argparse

    parser = argparse.ArgumentParser(description='Fetch Reddit mentions')
    parser.add_argument('--subreddits', '-s', nargs='+',
                        help='Subreddits to fetch from (default: from config)')
    parser.add_argument('--limit', '-l', type=int, default=1000,
                        help='Max posts per subreddit (default: 1000)')
    parser.add_argument('--no-comments', action='store_true',
                        help='Skip fetching comments')
    parser.add_argument('--no-entities', action='store_true',
                        help='Skip entity matching')

    args = parser.parse_args()

    fetch_reddit_mentions(
        subreddits=args.subreddits,
        include_comments=not args.no_comments,
        limit=args.limit,
        process_entities=not args.no_entities
    )


if __name__ == '__main__':
    main()
