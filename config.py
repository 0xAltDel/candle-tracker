import os
from dotenv import load_dotenv

load_dotenv()

# Get the base directory of the project
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Config:
    """Base configuration."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        f'sqlite:///{os.path.join(BASE_DIR, "data", "candles.db")}'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Reddit API Configuration
    REDDIT_CLIENT_ID = os.environ.get('REDDIT_CLIENT_ID', '')
    REDDIT_CLIENT_SECRET = os.environ.get('REDDIT_CLIENT_SECRET', '')
    REDDIT_USER_AGENT = os.environ.get('REDDIT_USER_AGENT', 'CandleTracker/1.0')

    # Default subreddits to monitor
    REDDIT_SUBREDDITS = os.environ.get('REDDIT_SUBREDDITS', 'luxurycandles,candles,homefragrance').split(',')

    # Scoring weights
    SCORE_WEIGHT_MENTIONS = 0.30
    SCORE_WEIGHT_ENGAGEMENT = 0.25
    SCORE_WEIGHT_SENTIMENT = 0.25
    SCORE_WEIGHT_RECENCY = 0.20

    # Classification thresholds
    TRENDING_GROWTH_THRESHOLD = 0.50  # 50% growth
    TRENDING_SENTIMENT_MIN = 0.3
    HIDDEN_GEM_SENTIMENT_MIN = 0.5
    HIDDEN_GEM_AUTHORS_MIN = 3
    HIDDEN_GEM_MENTIONS_MAX = 10
    TIMELESS_WEEKS_MIN = 12
    TIMELESS_STDDEV_MAX = 0.30
    CONTROVERSIAL_STDDEV_MIN = 0.4
    CONTROVERSIAL_MENTIONS_MIN = 5


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
