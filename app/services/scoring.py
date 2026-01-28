"""Scoring engine for calculating social scores and classifications."""

import statistics
from datetime import date, timedelta
from typing import List, Optional, Tuple
from sqlalchemy import func
from flask import current_app
from app.models import db, SocialScore, Mention, MentionEntity, CandleHouse, Fragrance


class ScoringEngine:
    """Calculate social scores and classifications for entities."""

    def __init__(self):
        """Initialize scoring engine with config values."""
        self.weight_mentions = current_app.config.get('SCORE_WEIGHT_MENTIONS', 0.30)
        self.weight_engagement = current_app.config.get('SCORE_WEIGHT_ENGAGEMENT', 0.25)
        self.weight_sentiment = current_app.config.get('SCORE_WEIGHT_SENTIMENT', 0.25)
        self.weight_recency = current_app.config.get('SCORE_WEIGHT_RECENCY', 0.20)

        # Classification thresholds
        self.trending_growth = current_app.config.get('TRENDING_GROWTH_THRESHOLD', 0.50)
        self.trending_sentiment_min = current_app.config.get('TRENDING_SENTIMENT_MIN', 0.3)
        self.hidden_gem_sentiment = current_app.config.get('HIDDEN_GEM_SENTIMENT_MIN', 0.5)
        self.hidden_gem_authors = current_app.config.get('HIDDEN_GEM_AUTHORS_MIN', 3)
        self.hidden_gem_mentions_max = current_app.config.get('HIDDEN_GEM_MENTIONS_MAX', 10)
        self.timeless_weeks = current_app.config.get('TIMELESS_WEEKS_MIN', 12)
        self.timeless_stddev = current_app.config.get('TIMELESS_STDDEV_MAX', 0.30)
        self.controversial_stddev = current_app.config.get('CONTROVERSIAL_STDDEV_MIN', 0.4)
        self.controversial_mentions = current_app.config.get('CONTROVERSIAL_MENTIONS_MIN', 5)

    def calculate_weekly_scores(self, score_date: date = None) -> List[SocialScore]:
        """Calculate weekly scores for all entities.

        Args:
            score_date: Date for the score (defaults to today)

        Returns:
            List of created SocialScore objects
        """
        if score_date is None:
            score_date = date.today()

        # Calculate start of the week (7 days ago)
        week_start = score_date - timedelta(days=7)

        created_scores = []

        # Get all houses and fragrances
        houses = CandleHouse.query.all()
        fragrances = Fragrance.query.all()

        # Calculate scores for houses
        for house in houses:
            score = self._calculate_entity_score('house', house.id, week_start, score_date)
            if score:
                created_scores.append(score)

        # Calculate scores for fragrances
        for fragrance in fragrances:
            score = self._calculate_entity_score('fragrance', fragrance.id, week_start, score_date)
            if score:
                created_scores.append(score)

        db.session.commit()
        return created_scores

    def _calculate_entity_score(self, entity_type: str, entity_id: int,
                                 week_start: date, score_date: date) -> Optional[SocialScore]:
        """Calculate score for a single entity.

        Args:
            entity_type: 'house' or 'fragrance'
            entity_id: ID of the entity
            week_start: Start of scoring period
            score_date: End date / score date

        Returns:
            SocialScore object or None if no mentions
        """
        # Get all mentions linked to this entity within the date range
        mentions = db.session.query(Mention).join(
            MentionEntity, Mention.id == MentionEntity.mention_id
        ).filter(
            MentionEntity.entity_type == entity_type,
            MentionEntity.entity_id == entity_id,
            Mention.posted_at >= week_start,
            Mention.posted_at <= score_date
        ).all()

        if not mentions:
            return None

        # Calculate raw metrics
        mention_count = len(mentions)
        engagement_total = sum(m.upvotes + m.comments_count for m in mentions)
        unique_authors = len(set(m.author for m in mentions if m.author))

        # Sentiment metrics
        sentiment_scores = [m.sentiment_score for m in mentions if m.sentiment_score is not None]
        if sentiment_scores:
            sentiment_avg = statistics.mean(sentiment_scores)
            sentiment_stddev = statistics.stdev(sentiment_scores) if len(sentiment_scores) > 1 else 0.0
        else:
            sentiment_avg = 0.0
            sentiment_stddev = 0.0

        # Calculate composite score (0-100)
        composite_score = self._calculate_composite_score(
            mention_count, engagement_total, sentiment_avg, score_date, week_start
        )

        # Determine classification
        classification = self._determine_classification(
            entity_type, entity_id, mention_count, engagement_total,
            sentiment_avg, sentiment_stddev, unique_authors, score_date
        )

        # Check if score already exists for this date
        existing = SocialScore.query.filter_by(
            entity_type=entity_type,
            entity_id=entity_id,
            score_date=score_date
        ).first()

        if existing:
            # Update existing score
            existing.mention_count = mention_count
            existing.engagement_total = engagement_total
            existing.sentiment_avg = sentiment_avg
            existing.sentiment_stddev = sentiment_stddev
            existing.unique_authors = unique_authors
            existing.composite_score = composite_score
            existing.classification = classification
            return existing

        # Create new score
        score = SocialScore(
            entity_type=entity_type,
            entity_id=entity_id,
            score_date=score_date,
            mention_count=mention_count,
            engagement_total=engagement_total,
            sentiment_avg=sentiment_avg,
            sentiment_stddev=sentiment_stddev,
            unique_authors=unique_authors,
            composite_score=composite_score,
            classification=classification
        )
        db.session.add(score)
        return score

    def _calculate_composite_score(self, mention_count: int, engagement_total: int,
                                    sentiment_avg: float, score_date: date,
                                    week_start: date) -> float:
        """Calculate composite score from metrics.

        Args:
            mention_count: Number of mentions
            engagement_total: Total upvotes + comments
            sentiment_avg: Average sentiment (-1 to 1)
            score_date: Date of score
            week_start: Start of period

        Returns:
            Composite score 0-100
        """
        # Normalize mentions (log scale, cap at ~100 mentions)
        normalized_mentions = min(1.0, mention_count / 50) if mention_count > 0 else 0

        # Normalize engagement (log scale)
        import math
        normalized_engagement = min(1.0, math.log10(engagement_total + 1) / 3) if engagement_total > 0 else 0

        # Normalize sentiment (-1 to 1 -> 0 to 1)
        normalized_sentiment = (sentiment_avg + 1) / 2

        # Recency boost (more recent = higher boost)
        # This is already a weekly score, so boost is 1.0
        recency_boost = 1.0

        # Calculate weighted score
        score = (
            (normalized_mentions * self.weight_mentions) +
            (normalized_engagement * self.weight_engagement) +
            (normalized_sentiment * self.weight_sentiment) +
            (recency_boost * self.weight_recency)
        ) * 100

        return min(100, max(0, score))

    def _determine_classification(self, entity_type: str, entity_id: int,
                                   mention_count: int, engagement_total: int,
                                   sentiment_avg: float, sentiment_stddev: float,
                                   unique_authors: int, score_date: date) -> Optional[str]:
        """Determine classification for an entity.

        Args:
            entity_type: 'house' or 'fragrance'
            entity_id: ID of the entity
            mention_count: Weekly mentions
            engagement_total: Weekly engagement
            sentiment_avg: Average sentiment
            sentiment_stddev: Sentiment standard deviation
            unique_authors: Unique mention authors
            score_date: Current score date

        Returns:
            Classification string or None
        """
        # Get historical data for comparison
        four_weeks_ago = score_date - timedelta(weeks=4)
        historical_scores = SocialScore.query.filter(
            SocialScore.entity_type == entity_type,
            SocialScore.entity_id == entity_id,
            SocialScore.score_date < score_date,
            SocialScore.score_date >= four_weeks_ago
        ).all()

        # Calculate average mentions over last 4 weeks
        if historical_scores:
            avg_mentions = statistics.mean([s.mention_count for s in historical_scores])
        else:
            avg_mentions = mention_count

        # Check TRENDING: mention growth > 50% vs 4-week avg AND positive sentiment
        if avg_mentions > 0:
            growth = (mention_count - avg_mentions) / avg_mentions
            if growth > self.trending_growth and sentiment_avg > self.trending_sentiment_min:
                return 'trending'

        # Check CONTROVERSIAL: high sentiment variance with enough mentions
        if sentiment_stddev > self.controversial_stddev and mention_count >= self.controversial_mentions:
            return 'controversial'

        # Check HIDDEN GEM: high sentiment, few mentions, multiple authors
        if (sentiment_avg > self.hidden_gem_sentiment and
            unique_authors >= self.hidden_gem_authors and
            mention_count < self.hidden_gem_mentions_max):
            return 'hidden_gem'

        # Check TIMELESS: consistent mentions over 12+ weeks
        twelve_weeks_ago = score_date - timedelta(weeks=12)
        long_history = SocialScore.query.filter(
            SocialScore.entity_type == entity_type,
            SocialScore.entity_id == entity_id,
            SocialScore.score_date >= twelve_weeks_ago
        ).count()

        if long_history >= self.timeless_weeks:
            # Check consistency (low standard deviation in mention counts)
            all_mentions = [s.mention_count for s in SocialScore.query.filter(
                SocialScore.entity_type == entity_type,
                SocialScore.entity_id == entity_id,
                SocialScore.score_date >= twelve_weeks_ago
            ).all()]

            if all_mentions and len(all_mentions) > 1:
                mention_mean = statistics.mean(all_mentions)
                if mention_mean > 0:
                    mention_cv = statistics.stdev(all_mentions) / mention_mean
                    if mention_cv < self.timeless_stddev:
                        return 'timeless'

        return None


def calculate_scores_for_date(score_date: date = None) -> int:
    """Calculate scores for a specific date.

    Args:
        score_date: Date to calculate for (defaults to today)

    Returns:
        Number of scores created/updated
    """
    engine = ScoringEngine()
    scores = engine.calculate_weekly_scores(score_date)
    return len(scores)
