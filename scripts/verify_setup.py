#!/usr/bin/env python3
"""Verify the project setup is correct."""

import os
import sys

def check_file_exists(path, description):
    """Check if a file exists."""
    full_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), path)
    exists = os.path.exists(full_path)
    status = "OK" if exists else "MISSING"
    print(f"[{status}] {description}: {path}")
    return exists

def main():
    """Run verification checks."""
    print("=" * 60)
    print("Candle Tracker - Setup Verification")
    print("=" * 60)

    checks = [
        # Core files
        ("requirements.txt", "Dependencies file"),
        ("config.py", "Configuration"),
        (".env.example", "Environment template"),

        # App structure
        ("app/__init__.py", "Flask app factory"),
        ("app/models.py", "Database models"),

        # Routes
        ("app/routes/dashboard.py", "Dashboard routes"),
        ("app/routes/houses.py", "Houses routes"),
        ("app/routes/fragrances.py", "Fragrances routes"),
        ("app/routes/api.py", "API routes"),

        # Services
        ("app/services/reddit.py", "Reddit scraper"),
        ("app/services/sentiment.py", "Sentiment analyzer"),
        ("app/services/scoring.py", "Scoring engine"),
        ("app/services/entity_matcher.py", "Entity matcher"),

        # Templates
        ("app/templates/base.html", "Base template"),
        ("app/templates/dashboard.html", "Dashboard template"),
        ("app/templates/houses/list.html", "Houses list template"),
        ("app/templates/houses/form.html", "Houses form template"),
        ("app/templates/houses/detail.html", "Houses detail template"),
        ("app/templates/fragrances/list.html", "Fragrances list template"),
        ("app/templates/fragrances/form.html", "Fragrances form template"),
        ("app/templates/fragrances/detail.html", "Fragrances detail template"),

        # Static files
        ("app/static/js/charts.js", "Chart utilities"),
        ("app/static/css/custom.css", "Custom styles"),

        # Jobs
        ("jobs/fetch_reddit.py", "Reddit fetch job"),
        ("jobs/calculate_scores.py", "Score calculation job"),
        ("jobs/scheduler.py", "Job scheduler"),

        # Scripts
        ("scripts/init_db.py", "Database initialization"),
        ("scripts/seed_data.py", "Seed data script"),

        # Deployment
        ("Dockerfile", "Docker image"),
        ("docker-compose.yml", "Docker Compose config"),
        ("wsgi.py", "WSGI entry point"),
        ("README.md", "Documentation"),
    ]

    passed = 0
    failed = 0

    for path, description in checks:
        if check_file_exists(path, description):
            passed += 1
        else:
            failed += 1

    print("\n" + "=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)

    if failed == 0:
        print("\nAll files present! Next steps:")
        print("1. Create virtual environment: python -m venv venv")
        print("2. Activate: source venv/bin/activate")
        print("3. Install dependencies: pip install -r requirements.txt")
        print("4. Download NLTK data: python -c \"import nltk; nltk.download('vader_lexicon')\"")
        print("5. Copy .env.example to .env and configure")
        print("6. Initialize database: python scripts/init_db.py")
        print("7. Seed data: python scripts/seed_data.py")
        print("8. Run app: flask run")
    else:
        print(f"\n{failed} file(s) missing. Please check the setup.")
        sys.exit(1)


if __name__ == '__main__':
    main()
