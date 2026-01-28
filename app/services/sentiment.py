"""Sentiment analysis service using VADER."""

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from typing import Tuple, List
from app.models import db, Mention


class SentimentAnalyzer:
    """Analyze sentiment of text using VADER.

    VADER (Valence Aware Dictionary and sEntiment Reasoner) is specifically
    designed for social media text and handles:
    - Emoticons and emoji
    - Slang and colloquialisms
    - Capitalization emphasis
    - Punctuation emphasis (!!!)
    - Degree modifiers (very, extremely)
    - Negation
    """

    def __init__(self):
        """Initialize the VADER analyzer."""
        self.analyzer = SentimentIntensityAnalyzer()

    def analyze(self, text: str) -> Tuple[float, float]:
        """Analyze sentiment of text.

        Args:
            text: Text to analyze

        Returns:
            Tuple of (compound_score, magnitude):
                - compound_score: -1.0 (negative) to 1.0 (positive)
                - magnitude: 0.0 to 1.0 (confidence/intensity)
        """
        if not text or not text.strip():
            return (0.0, 0.0)

        scores = self.analyzer.polarity_scores(text)

        # Compound score is normalized between -1 and 1
        compound = scores['compound']

        # Calculate magnitude as the max of pos/neg/neu scores
        # This represents how strongly the sentiment is expressed
        magnitude = max(scores['pos'], scores['neg'])
        if magnitude == 0:
            # If mostly neutral, use a lower magnitude
            magnitude = 0.1 if scores['neu'] > 0.8 else 0.3

        return (compound, magnitude)

    def analyze_with_breakdown(self, text: str) -> dict:
        """Analyze sentiment with full score breakdown.

        Args:
            text: Text to analyze

        Returns:
            Dict with pos, neg, neu, compound scores and magnitude
        """
        if not text or not text.strip():
            return {
                'positive': 0.0,
                'negative': 0.0,
                'neutral': 1.0,
                'compound': 0.0,
                'magnitude': 0.0
            }

        scores = self.analyzer.polarity_scores(text)
        magnitude = max(scores['pos'], scores['neg'])
        if magnitude == 0:
            magnitude = 0.1 if scores['neu'] > 0.8 else 0.3

        return {
            'positive': scores['pos'],
            'negative': scores['neg'],
            'neutral': scores['neu'],
            'compound': scores['compound'],
            'magnitude': magnitude
        }


# Singleton instance
_analyzer = None


def get_analyzer() -> SentimentAnalyzer:
    """Get the singleton SentimentAnalyzer instance.

    Returns:
        SentimentAnalyzer instance
    """
    global _analyzer
    if _analyzer is None:
        _analyzer = SentimentAnalyzer()
    return _analyzer


def analyze_mention(mention: Mention) -> Tuple[float, float]:
    """Analyze sentiment of a mention.

    Args:
        mention: Mention to analyze

    Returns:
        Tuple of (sentiment_score, sentiment_magnitude)
    """
    analyzer = get_analyzer()

    # Combine title and content
    text = ''
    if mention.title:
        text += mention.title + ' '
    if mention.content:
        text += mention.content

    score, magnitude = analyzer.analyze(text)

    # Update mention
    mention.sentiment_score = score
    mention.sentiment_magnitude = magnitude

    return (score, magnitude)


def analyze_unprocessed_mentions(batch_size: int = 100) -> int:
    """Analyze all mentions without sentiment scores.

    Args:
        batch_size: Number to process at a time

    Returns:
        Number of mentions processed
    """
    analyzer = get_analyzer()
    processed = 0

    while True:
        # Get batch of unprocessed mentions
        mentions = Mention.query.filter(
            Mention.sentiment_score.is_(None)
        ).limit(batch_size).all()

        if not mentions:
            break

        for mention in mentions:
            analyze_mention(mention)
            processed += 1

        db.session.commit()
        print(f"Processed {processed} mentions...")

    return processed
