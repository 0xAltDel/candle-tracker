from flask import Blueprint, render_template, request
from sqlalchemy import func, desc
from datetime import date, timedelta
from app.models import db, CandleHouse, Fragrance, SocialScore, Mention

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
def index():
    """Main dashboard view."""
    # Get counts
    house_count = CandleHouse.query.count()
    fragrance_count = Fragrance.query.count()
    mention_count = Mention.query.count()

    # Get latest scores date
    latest_score = SocialScore.query.order_by(desc(SocialScore.score_date)).first()
    latest_date = latest_score.score_date if latest_score else None

    # Top houses by composite score
    top_houses = []
    if latest_date:
        top_house_scores = SocialScore.query.filter(
            SocialScore.entity_type == 'house',
            SocialScore.score_date == latest_date
        ).order_by(desc(SocialScore.composite_score)).limit(10).all()

        for score in top_house_scores:
            house = CandleHouse.query.get(score.entity_id)
            if house:
                top_houses.append({
                    'house': house,
                    'score': score
                })

    # Top fragrances by composite score
    top_fragrances = []
    if latest_date:
        top_frag_scores = SocialScore.query.filter(
            SocialScore.entity_type == 'fragrance',
            SocialScore.score_date == latest_date
        ).order_by(desc(SocialScore.composite_score)).limit(10).all()

        for score in top_frag_scores:
            fragrance = Fragrance.query.get(score.entity_id)
            if fragrance:
                top_fragrances.append({
                    'fragrance': fragrance,
                    'score': score
                })

    # Trending items (classification = 'trending')
    trending = []
    if latest_date:
        trending_scores = SocialScore.query.filter(
            SocialScore.score_date == latest_date,
            SocialScore.classification == 'trending'
        ).order_by(desc(SocialScore.composite_score)).limit(5).all()

        for score in trending_scores:
            if score.entity_type == 'house':
                entity = CandleHouse.query.get(score.entity_id)
            else:
                entity = Fragrance.query.get(score.entity_id)
            if entity:
                trending.append({
                    'entity': entity,
                    'type': score.entity_type,
                    'score': score
                })

    # Hidden gems
    hidden_gems = []
    if latest_date:
        gem_scores = SocialScore.query.filter(
            SocialScore.score_date == latest_date,
            SocialScore.classification == 'hidden_gem'
        ).order_by(desc(SocialScore.sentiment_avg)).limit(5).all()

        for score in gem_scores:
            if score.entity_type == 'house':
                entity = CandleHouse.query.get(score.entity_id)
            else:
                entity = Fragrance.query.get(score.entity_id)
            if entity:
                hidden_gems.append({
                    'entity': entity,
                    'type': score.entity_type,
                    'score': score
                })

    # Controversial items
    controversial = []
    if latest_date:
        contro_scores = SocialScore.query.filter(
            SocialScore.score_date == latest_date,
            SocialScore.classification == 'controversial'
        ).order_by(desc(SocialScore.mention_count)).limit(5).all()

        for score in contro_scores:
            if score.entity_type == 'house':
                entity = CandleHouse.query.get(score.entity_id)
            else:
                entity = Fragrance.query.get(score.entity_id)
            if entity:
                controversial.append({
                    'entity': entity,
                    'type': score.entity_type,
                    'score': score
                })

    return render_template('dashboard.html',
                           house_count=house_count,
                           fragrance_count=fragrance_count,
                           mention_count=mention_count,
                           latest_date=latest_date,
                           top_houses=top_houses,
                           top_fragrances=top_fragrances,
                           trending=trending,
                           hidden_gems=hidden_gems,
                           controversial=controversial)
