# Luxury Candle Intelligence Tracker

A self-hosted web application for tracking luxury candle makers, their fragrances, and social sentiment scores aggregated from Reddit.

## Features

- **Candle House Management**: Track candle makers with details like country, price tier, and website
- **Fragrance Database**: Store fragrance information including scent notes, pricing, and availability
- **Reddit Integration**: Automatically fetch mentions from candle-related subreddits
- **Sentiment Analysis**: VADER-based sentiment scoring for all mentions
- **Social Scoring**: Weekly composite scores with trending/hidden gem/controversial classifications
- **Interactive Dashboard**: Discover top-rated houses, trending fragrances, and hidden gems

## Quick Start

### Using Docker (Recommended)

1. **Clone and configure**:
   ```bash
   cd candle-tracker
   cp .env.example .env
   # Edit .env with your Reddit API credentials
   ```

2. **Start the application**:
   ```bash
   docker-compose up -d
   ```

3. **Access the app**: Open http://localhost:5000

### Manual Installation

1. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   python -c "import nltk; nltk.download('vader_lexicon')"
   ```

3. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

4. **Initialize database**:
   ```bash
   python scripts/init_db.py
   python scripts/seed_data.py  # Optional: add sample data
   ```

5. **Run the app**:
   ```bash
   flask run
   ```

## Reddit API Setup

To fetch data from Reddit, you need API credentials:

1. Go to https://www.reddit.com/prefs/apps
2. Click "Create App" or "Create Another App"
3. Fill in:
   - **Name**: CandleTracker (or any name)
   - **Type**: script
   - **Redirect URI**: http://localhost:8000
4. Note the **client ID** (under the app name) and **client secret**
5. Add to your `.env` file:
   ```
   REDDIT_CLIENT_ID=your-client-id
   REDDIT_CLIENT_SECRET=your-client-secret
   REDDIT_USER_AGENT=CandleTracker/1.0 (by u/your-username)
   ```

## Usage

### Manual Data Fetching

```bash
# Fetch Reddit mentions
python jobs/fetch_reddit.py

# Calculate social scores
python jobs/calculate_scores.py

# Backfill historical scores
python jobs/calculate_scores.py --backfill 12
```

### Scheduled Jobs

The scheduler runs weekly jobs automatically:
- **Sundays 2:00 AM**: Fetch Reddit mentions
- **Sundays 4:00 AM**: Calculate social scores

Start the scheduler:
```bash
python jobs/scheduler.py
```

Or run jobs manually:
```bash
python jobs/scheduler.py --run-now all
```

## Project Structure

```
candle-tracker/
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── models.py             # SQLAlchemy models
│   ├── routes/               # Flask blueprints
│   │   ├── dashboard.py
│   │   ├── houses.py
│   │   ├── fragrances.py
│   │   └── api.py
│   ├── services/             # Business logic
│   │   ├── reddit.py
│   │   ├── sentiment.py
│   │   ├── scoring.py
│   │   └── entity_matcher.py
│   ├── templates/            # Jinja2 templates
│   └── static/               # CSS, JS
├── jobs/                     # Scheduled jobs
│   ├── fetch_reddit.py
│   ├── calculate_scores.py
│   └── scheduler.py
├── scripts/                  # Utilities
│   ├── init_db.py
│   └── seed_data.py
├── data/                     # SQLite database
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## Scoring Algorithm

### Composite Score (0-100)

```
score = (mentions * 0.30) + (engagement * 0.25) + (sentiment * 0.25) + (recency * 0.20)
```

### Classifications

| Classification | Criteria |
|----------------|----------|
| **Trending** | Mention growth > 50% vs 4-week average, sentiment > 0.3 |
| **Hidden Gem** | Sentiment > 0.5, 3+ unique authors, < 10 weekly mentions |
| **Controversial** | Sentiment stddev > 0.4, 5+ mentions |
| **Timeless** | Consistent mentions (stddev < 30%) over 12+ weeks |

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /api/houses` | List all candle houses |
| `GET /api/houses/<id>` | Get house details with fragrances |
| `GET /api/fragrances` | List all fragrances |
| `GET /api/scores/houses` | Latest scores for houses |
| `GET /api/scores/fragrances` | Latest scores for fragrances |
| `GET /api/scores/history/<type>/<id>` | Score history for entity |
| `GET /api/mentions/recent` | Recent mentions |
| `GET /api/stats` | Overall statistics |

## Backup

The SQLite database is stored in `data/candles.db`. To backup:

```bash
cp data/candles.db data/candles_backup_$(date +%Y%m%d).db
```

## License

MIT License - feel free to use and modify for personal use.
