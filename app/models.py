from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class CandleHouse(db.Model):
    """Candle maker/brand."""
    __tablename__ = 'candle_houses'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), unique=True, nullable=False)
    website = db.Column(db.String(500))
    country = db.Column(db.String(100))
    price_tier = db.Column(db.String(20))  # budget, mid, premium, luxury
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    fragrances = db.relationship('Fragrance', backref='house', lazy='dynamic', cascade='all, delete-orphan')
    aliases = db.relationship('Alias', primaryjoin="and_(Alias.entity_type=='house', foreign(Alias.entity_id)==CandleHouse.id)",
                              lazy='dynamic', viewonly=True)

    def __repr__(self):
        return f'<CandleHouse {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'website': self.website,
            'country': self.country,
            'price_tier': self.price_tier,
            'notes': self.notes,
            'fragrance_count': self.fragrances.count(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class Fragrance(db.Model):
    """Individual candle fragrance."""
    __tablename__ = 'fragrances'

    id = db.Column(db.Integer, primary_key=True)
    house_id = db.Column(db.Integer, db.ForeignKey('candle_houses.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    notes_top = db.Column(db.String(500))  # e.g., "bergamot, lemon"
    notes_middle = db.Column(db.String(500))  # e.g., "rose, jasmine"
    notes_base = db.Column(db.String(500))  # e.g., "sandalwood, musk"
    release_year = db.Column(db.Integer)
    price_usd = db.Column(db.Float)
    size_oz = db.Column(db.Float)
    discontinued = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('house_id', 'name', name='unique_house_fragrance'),
    )

    aliases = db.relationship('Alias', primaryjoin="and_(Alias.entity_type=='fragrance', foreign(Alias.entity_id)==Fragrance.id)",
                              lazy='dynamic', viewonly=True)

    def __repr__(self):
        return f'<Fragrance {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'house_id': self.house_id,
            'house_name': self.house.name if self.house else None,
            'name': self.name,
            'description': self.description,
            'notes_top': self.notes_top,
            'notes_middle': self.notes_middle,
            'notes_base': self.notes_base,
            'release_year': self.release_year,
            'price_usd': self.price_usd,
            'size_oz': self.size_oz,
            'discontinued': self.discontinued,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class DataSource(db.Model):
    """External data source configuration."""
    __tablename__ = 'data_sources'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    source_type = db.Column(db.String(50))  # reddit, instagram, blog, forum, youtube
    url = db.Column(db.String(500))
    config_json = db.Column(db.Text)  # API keys, subreddit names, etc.
    active = db.Column(db.Boolean, default=True)
    last_fetch = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    mentions = db.relationship('Mention', backref='source', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<DataSource {self.name}>'


class Mention(db.Model):
    """Individual mention from a data source."""
    __tablename__ = 'mentions'

    id = db.Column(db.Integer, primary_key=True)
    source_id = db.Column(db.Integer, db.ForeignKey('data_sources.id'), nullable=False)
    external_id = db.Column(db.String(200))  # Reddit post ID, etc.
    url = db.Column(db.String(500))
    author = db.Column(db.String(200))
    title = db.Column(db.String(500))
    content = db.Column(db.Text)
    posted_at = db.Column(db.DateTime)
    fetched_at = db.Column(db.DateTime, default=datetime.utcnow)
    upvotes = db.Column(db.Integer, default=0)
    comments_count = db.Column(db.Integer, default=0)
    sentiment_score = db.Column(db.Float)  # -1.0 to 1.0
    sentiment_magnitude = db.Column(db.Float)  # 0.0 to 1.0 (confidence)
    processed = db.Column(db.Boolean, default=False)

    __table_args__ = (
        db.UniqueConstraint('source_id', 'external_id', name='unique_source_external'),
    )

    # Relationships
    entities = db.relationship('MentionEntity', backref='mention', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Mention {self.external_id}>'


class MentionEntity(db.Model):
    """Links mentions to detected entities (houses or fragrances)."""
    __tablename__ = 'mention_entities'

    id = db.Column(db.Integer, primary_key=True)
    mention_id = db.Column(db.Integer, db.ForeignKey('mentions.id'), nullable=False)
    entity_type = db.Column(db.String(20))  # 'house' or 'fragrance'
    entity_id = db.Column(db.Integer)  # FK to house or fragrance
    confidence = db.Column(db.Float, default=1.0)  # 0.0 to 1.0

    def __repr__(self):
        return f'<MentionEntity {self.entity_type}:{self.entity_id}>'


class SocialScore(db.Model):
    """Weekly social score snapshots."""
    __tablename__ = 'social_scores'

    id = db.Column(db.Integer, primary_key=True)
    entity_type = db.Column(db.String(20))  # 'house' or 'fragrance'
    entity_id = db.Column(db.Integer)
    score_date = db.Column(db.Date, nullable=False)
    mention_count = db.Column(db.Integer, default=0)
    engagement_total = db.Column(db.Integer, default=0)  # upvotes + comments
    sentiment_avg = db.Column(db.Float)
    sentiment_stddev = db.Column(db.Float)  # for controversy detection
    unique_authors = db.Column(db.Integer, default=0)
    composite_score = db.Column(db.Float)  # 0-100 calculated score
    classification = db.Column(db.String(50))  # trending, hidden_gem, timeless, controversial
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('entity_type', 'entity_id', 'score_date', name='unique_entity_date'),
    )

    def __repr__(self):
        return f'<SocialScore {self.entity_type}:{self.entity_id} @ {self.score_date}>'


class Alias(db.Model):
    """Aliases for entity detection (nicknames, abbreviations)."""
    __tablename__ = 'aliases'

    id = db.Column(db.Integer, primary_key=True)
    entity_type = db.Column(db.String(20))  # 'house' or 'fragrance'
    entity_id = db.Column(db.Integer)
    alias = db.Column(db.String(200), nullable=False, unique=True)

    def __repr__(self):
        return f'<Alias {self.alias} -> {self.entity_type}:{self.entity_id}>'
