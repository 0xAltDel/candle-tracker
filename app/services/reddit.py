"""Reddit scraper service using PRAW."""

import praw
from datetime import datetime
from typing import Generator
from flask import current_app
from app.models import db, DataSource, Mention


class RedditScraper:
    """Scraper for Reddit posts and comments using PRAW."""

    def __init__(self, client_id: str = None, client_secret: str = None, user_agent: str = None):
        """Initialize Reddit API connection.

        Args:
            client_id: Reddit API client ID
            client_secret: Reddit API client secret
            user_agent: User agent string for API requests
        """
        self.client_id = client_id or current_app.config.get('REDDIT_CLIENT_ID')
        self.client_secret = client_secret or current_app.config.get('REDDIT_CLIENT_SECRET')
        self.user_agent = user_agent or current_app.config.get('REDDIT_USER_AGENT', 'CandleTracker/1.0')

        if not self.client_id or not self.client_secret:
            raise ValueError("Reddit API credentials not configured. Set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET.")

        self.reddit = praw.Reddit(
            client_id=self.client_id,
            client_secret=self.client_secret,
            user_agent=self.user_agent
        )

    def fetch_subreddit_posts(self, subreddit_name: str, limit: int = 1000,
                              time_filter: str = 'all') -> Generator[dict, None, None]:
        """Fetch posts from a subreddit.

        Args:
            subreddit_name: Name of the subreddit
            limit: Maximum number of posts to fetch
            time_filter: Time filter for top/controversial ('all', 'year', 'month', 'week', 'day')

        Yields:
            Dict containing post data
        """
        subreddit = self.reddit.subreddit(subreddit_name)

        # Fetch from multiple listings to maximize coverage
        seen_ids = set()

        # Hot posts
        for post in subreddit.hot(limit=min(limit, 100)):
            if post.id not in seen_ids:
                seen_ids.add(post.id)
                yield self._post_to_dict(post, subreddit_name)

        # New posts
        for post in subreddit.new(limit=limit):
            if post.id not in seen_ids:
                seen_ids.add(post.id)
                yield self._post_to_dict(post, subreddit_name)

        # Top posts (all time for initial fetch)
        for post in subreddit.top(time_filter=time_filter, limit=limit):
            if post.id not in seen_ids:
                seen_ids.add(post.id)
                yield self._post_to_dict(post, subreddit_name)

    def fetch_post_comments(self, post_id: str) -> Generator[dict, None, None]:
        """Fetch all comments from a post.

        Args:
            post_id: Reddit post ID

        Yields:
            Dict containing comment data
        """
        submission = self.reddit.submission(id=post_id)
        submission.comments.replace_more(limit=None)  # Fetch all comments

        for comment in submission.comments.list():
            if hasattr(comment, 'body'):  # Skip MoreComments objects
                yield self._comment_to_dict(comment, post_id)

    def _post_to_dict(self, post, subreddit_name: str) -> dict:
        """Convert PRAW submission to dict.

        Args:
            post: PRAW Submission object
            subreddit_name: Name of the subreddit

        Returns:
            Dict containing post data
        """
        return {
            'external_id': f'post_{post.id}',
            'url': f'https://reddit.com{post.permalink}',
            'author': str(post.author) if post.author else '[deleted]',
            'title': post.title,
            'content': post.selftext,
            'posted_at': datetime.utcfromtimestamp(post.created_utc),
            'upvotes': post.score,
            'comments_count': post.num_comments,
            'subreddit': subreddit_name,
            'type': 'post'
        }

    def _comment_to_dict(self, comment, post_id: str) -> dict:
        """Convert PRAW comment to dict.

        Args:
            comment: PRAW Comment object
            post_id: Parent post ID

        Returns:
            Dict containing comment data
        """
        return {
            'external_id': f'comment_{comment.id}',
            'url': f'https://reddit.com{comment.permalink}',
            'author': str(comment.author) if comment.author else '[deleted]',
            'title': None,
            'content': comment.body,
            'posted_at': datetime.utcfromtimestamp(comment.created_utc),
            'upvotes': comment.score,
            'comments_count': 0,
            'post_id': post_id,
            'type': 'comment'
        }


def get_or_create_reddit_source(subreddit_name: str) -> DataSource:
    """Get or create a DataSource for a Reddit subreddit.

    Args:
        subreddit_name: Name of the subreddit

    Returns:
        DataSource instance
    """
    source = DataSource.query.filter_by(
        source_type='reddit',
        name=f'Reddit - r/{subreddit_name}'
    ).first()

    if not source:
        source = DataSource(
            name=f'Reddit - r/{subreddit_name}',
            source_type='reddit',
            url=f'https://reddit.com/r/{subreddit_name}',
            config_json=f'{{"subreddit": "{subreddit_name}"}}',
            active=True
        )
        db.session.add(source)
        db.session.commit()

    return source


def store_mention(source: DataSource, data: dict) -> Mention:
    """Store a mention in the database.

    Args:
        source: DataSource instance
        data: Dict containing mention data

    Returns:
        Mention instance (new or existing)
    """
    # Check if mention already exists
    existing = Mention.query.filter_by(
        source_id=source.id,
        external_id=data['external_id']
    ).first()

    if existing:
        # Update engagement metrics
        existing.upvotes = data.get('upvotes', existing.upvotes)
        existing.comments_count = data.get('comments_count', existing.comments_count)
        return existing

    # Create new mention
    mention = Mention(
        source_id=source.id,
        external_id=data['external_id'],
        url=data.get('url'),
        author=data.get('author'),
        title=data.get('title'),
        content=data.get('content'),
        posted_at=data.get('posted_at'),
        upvotes=data.get('upvotes', 0),
        comments_count=data.get('comments_count', 0),
        processed=False
    )
    db.session.add(mention)
    return mention
