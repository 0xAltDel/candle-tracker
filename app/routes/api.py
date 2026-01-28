from flask import Blueprint, jsonify, request
from app.models import db, CandleHouse, Fragrance, SocialScore, Mention, DataSource
from sqlalchemy import desc
from datetime import datetime, timedelta

api_bp = Blueprint('api', __name__)


@api_bp.route('/houses')
def get_houses():
    """Get all houses as JSON."""
    houses = CandleHouse.query.order_by(CandleHouse.name).all()
    return jsonify([h.to_dict() for h in houses])


@api_bp.route('/houses/<int:house_id>')
def get_house(house_id):
    """Get a single house as JSON."""
    house = CandleHouse.query.get_or_404(house_id)
    data = house.to_dict()
    data['fragrances'] = [f.to_dict() for f in house.fragrances.all()]
    return jsonify(data)


@api_bp.route('/fragrances')
def get_fragrances():
    """Get all fragrances as JSON."""
    house_id = request.args.get('house_id', type=int)
    query = Fragrance.query

    if house_id:
        query = query.filter_by(house_id=house_id)

    fragrances = query.order_by(Fragrance.name).all()
    return jsonify([f.to_dict() for f in fragrances])


@api_bp.route('/fragrances/<int:fragrance_id>')
def get_fragrance(fragrance_id):
    """Get a single fragrance as JSON."""
    fragrance = Fragrance.query.get_or_404(fragrance_id)
    return jsonify(fragrance.to_dict())


@api_bp.route('/scores/houses')
def get_house_scores():
    """Get latest social scores for houses."""
    latest_date = db.session.query(db.func.max(SocialScore.score_date)).filter(
        SocialScore.entity_type == 'house'
    ).scalar()

    if not latest_date:
        return jsonify([])

    scores = SocialScore.query.filter(
        SocialScore.entity_type == 'house',
        SocialScore.score_date == latest_date
    ).order_by(desc(SocialScore.composite_score)).all()

    result = []
    for score in scores:
        house = CandleHouse.query.get(score.entity_id)
        if house:
            result.append({
                'house': house.to_dict(),
                'score': {
                    'composite_score': score.composite_score,
                    'mention_count': score.mention_count,
                    'engagement_total': score.engagement_total,
                    'sentiment_avg': score.sentiment_avg,
                    'classification': score.classification,
                    'score_date': score.score_date.isoformat()
                }
            })

    return jsonify(result)


@api_bp.route('/scores/fragrances')
def get_fragrance_scores():
    """Get latest social scores for fragrances."""
    latest_date = db.session.query(db.func.max(SocialScore.score_date)).filter(
        SocialScore.entity_type == 'fragrance'
    ).scalar()

    if not latest_date:
        return jsonify([])

    scores = SocialScore.query.filter(
        SocialScore.entity_type == 'fragrance',
        SocialScore.score_date == latest_date
    ).order_by(desc(SocialScore.composite_score)).all()

    result = []
    for score in scores:
        fragrance = Fragrance.query.get(score.entity_id)
        if fragrance:
            result.append({
                'fragrance': fragrance.to_dict(),
                'score': {
                    'composite_score': score.composite_score,
                    'mention_count': score.mention_count,
                    'engagement_total': score.engagement_total,
                    'sentiment_avg': score.sentiment_avg,
                    'classification': score.classification,
                    'score_date': score.score_date.isoformat()
                }
            })

    return jsonify(result)


@api_bp.route('/scores/history/<entity_type>/<int:entity_id>')
def get_score_history(entity_type, entity_id):
    """Get score history for an entity."""
    if entity_type not in ('house', 'fragrance'):
        return jsonify({'error': 'Invalid entity type'}), 400

    scores = SocialScore.query.filter_by(
        entity_type=entity_type,
        entity_id=entity_id
    ).order_by(SocialScore.score_date).all()

    return jsonify([{
        'date': s.score_date.isoformat(),
        'composite_score': s.composite_score,
        'mention_count': s.mention_count,
        'engagement_total': s.engagement_total,
        'sentiment_avg': s.sentiment_avg,
        'classification': s.classification
    } for s in scores])


@api_bp.route('/mentions/recent')
def get_recent_mentions():
    """Get recent mentions."""
    limit = request.args.get('limit', 20, type=int)
    mentions = Mention.query.order_by(desc(Mention.posted_at)).limit(limit).all()

    return jsonify([{
        'id': m.id,
        'title': m.title,
        'content': m.content[:200] + '...' if m.content and len(m.content) > 200 else m.content,
        'url': m.url,
        'author': m.author,
        'posted_at': m.posted_at.isoformat() if m.posted_at else None,
        'upvotes': m.upvotes,
        'comments_count': m.comments_count,
        'sentiment_score': m.sentiment_score
    } for m in mentions])


@api_bp.route('/stats')
def get_stats():
    """Get overall statistics."""
    house_count = CandleHouse.query.count()
    fragrance_count = Fragrance.query.count()
    mention_count = Mention.query.count()

    # Mentions in last 7 days
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_mentions = Mention.query.filter(Mention.posted_at >= week_ago).count()

    # Last fetch time
    last_fetch = db.session.query(db.func.max(DataSource.last_fetch)).scalar()

    return jsonify({
        'house_count': house_count,
        'fragrance_count': fragrance_count,
        'mention_count': mention_count,
        'recent_mentions': recent_mentions,
        'last_fetch': last_fetch.isoformat() if last_fetch else None
    })
