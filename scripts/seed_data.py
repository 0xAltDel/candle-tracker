#!/usr/bin/env python3
"""Seed the database with popular luxury candle houses and fragrances."""

import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models import db, CandleHouse, Fragrance, Alias, DataSource


# Seed data for popular luxury candle houses
HOUSES = [
    {
        "name": "Diptyque",
        "website": "https://www.diptyqueparis.com",
        "country": "France",
        "price_tier": "luxury",
        "notes": "Founded in 1961 in Paris. Known for distinctive oval labels and sophisticated fragrances.",
        "aliases": ["diptyque paris"],
        "fragrances": [
            {"name": "Baies", "description": "Roses and blackcurrant leaves", "notes_top": "blackcurrant leaves", "notes_middle": "rose", "notes_base": "musk", "price_usd": 76, "size_oz": 6.5},
            {"name": "Figuier", "description": "Mediterranean fig tree", "notes_top": "fig leaves", "notes_middle": "fig tree wood", "notes_base": "fig milk", "price_usd": 76, "size_oz": 6.5},
            {"name": "Tubereuse", "description": "Creamy white tuberose", "notes_top": "orange blossom", "notes_middle": "tuberose", "notes_base": "musk", "price_usd": 76, "size_oz": 6.5},
            {"name": "Feu de Bois", "description": "Crackling wood fire", "notes_top": "smoky notes", "notes_middle": "rare woods", "notes_base": "musk", "price_usd": 76, "size_oz": 6.5},
            {"name": "Roses", "description": "Fresh rose bouquet", "notes_top": "rose petals", "notes_middle": "damascena rose", "notes_base": "honey", "price_usd": 76, "size_oz": 6.5},
        ]
    },
    {
        "name": "Jo Malone",
        "website": "https://www.jomalone.com",
        "country": "United Kingdom",
        "price_tier": "premium",
        "notes": "British fragrance house known for simple, elegant scents designed for layering.",
        "aliases": ["jo malone london", "JM"],
        "fragrances": [
            {"name": "Lime Basil & Mandarin", "description": "Signature citrus fragrance", "notes_top": "lime, mandarin", "notes_middle": "basil", "notes_base": "amberwood", "price_usd": 74, "size_oz": 7},
            {"name": "Pomegranate Noir", "description": "Rich pomegranate with pink pepper", "notes_top": "pomegranate, raspberry", "notes_middle": "casablanca lily, spicy pink pepper", "notes_base": "guaiacwood, patchouli", "price_usd": 74, "size_oz": 7},
            {"name": "English Pear & Freesia", "description": "Fresh pear and white freesia", "notes_top": "king william pear", "notes_middle": "freesia", "notes_base": "patchouli, amber", "price_usd": 74, "size_oz": 7},
            {"name": "Wood Sage & Sea Salt", "description": "Coastal escape", "notes_top": "ambrette seeds", "notes_middle": "sea salt", "notes_base": "sage", "price_usd": 74, "size_oz": 7},
            {"name": "Peony & Blush Suede", "description": "Flirtatious peony", "notes_top": "red apple", "notes_middle": "peony", "notes_base": "blush suede", "price_usd": 74, "size_oz": 7},
        ]
    },
    {
        "name": "Le Labo",
        "website": "https://www.lelabofragrances.com",
        "country": "United States",
        "price_tier": "luxury",
        "notes": "Artisanal NYC brand with hand-poured candles. Known for minimalist aesthetic.",
        "aliases": ["le labo ny", "lelabo"],
        "fragrances": [
            {"name": "Santal 26", "description": "Warm sandalwood", "notes_top": "amber, coco", "notes_middle": "sandalwood, cedar", "notes_base": "musk, leather", "price_usd": 82, "size_oz": 8.6},
            {"name": "Rose 31", "description": "Masculine rose", "notes_top": "cumin, rose", "notes_middle": "cedar", "notes_base": "amber, musk", "price_usd": 82, "size_oz": 8.6},
            {"name": "Thé Noir 29", "description": "Black tea", "notes_top": "bergamot, fig", "notes_middle": "black tea", "notes_base": "cedar, musk", "price_usd": 82, "size_oz": 8.6},
            {"name": "Laurier 62", "description": "Bay laurel and clary sage", "notes_top": "bay leaf", "notes_middle": "clary sage", "notes_base": "eucalyptus", "price_usd": 82, "size_oz": 8.6},
        ]
    },
    {
        "name": "Byredo",
        "website": "https://www.byredo.com",
        "country": "Sweden",
        "price_tier": "luxury",
        "notes": "Swedish luxury brand founded in 2006. Minimalist design, complex fragrances.",
        "aliases": [],
        "fragrances": [
            {"name": "Bibliothèque", "description": "Old library vibes", "notes_top": "peach, plum", "notes_middle": "violet, peony", "notes_base": "patchouli, vanilla, leather", "price_usd": 90, "size_oz": 8.5},
            {"name": "Burning Rose", "description": "Dark, smoky rose", "notes_top": "birch wood, rose petals", "notes_middle": "rose absolute", "notes_base": "leather, ebony", "price_usd": 90, "size_oz": 8.5},
            {"name": "Cotton Poplin", "description": "Fresh laundry", "notes_top": "bergamot, citrus", "notes_middle": "egyptian cotton", "notes_base": "musk, iris", "price_usd": 90, "size_oz": 8.5},
            {"name": "Safran", "description": "Warm saffron", "notes_top": "indian saffron, plum", "notes_middle": "violet, leather", "notes_base": "rasberry, cedar", "price_usd": 90, "size_oz": 8.5},
        ]
    },
    {
        "name": "Cire Trudon",
        "website": "https://www.ciretrudon.com",
        "country": "France",
        "price_tier": "luxury",
        "notes": "Oldest candle maker in the world, dating to 1643. Once supplied Versailles.",
        "aliases": ["CT", "trudon"],
        "fragrances": [
            {"name": "Abd El Kader", "description": "Moroccan mint tea", "notes_top": "spearmint, gunpowder tea", "notes_middle": "ginger", "notes_base": "musk, benzoin", "price_usd": 110, "size_oz": 9.5},
            {"name": "Ernesto", "description": "Tobacco and leather", "notes_top": "bergamot", "notes_middle": "tobacco, leather", "notes_base": "oak moss, musk", "price_usd": 110, "size_oz": 9.5},
            {"name": "Cyrnos", "description": "Mediterranean garden", "notes_top": "citrus, myrtle", "notes_middle": "jasmine, rose", "notes_base": "woods", "price_usd": 110, "size_oz": 9.5},
            {"name": "Solis Rex", "description": "French chateau at dawn", "notes_top": "bergamot", "notes_middle": "french galerie roses", "notes_base": "marble, honey", "price_usd": 110, "size_oz": 9.5},
            {"name": "Odalisque", "description": "Spiced floral", "notes_top": "cardamom", "notes_middle": "jasmine, vanilla", "notes_base": "musk", "price_usd": 110, "size_oz": 9.5},
        ]
    },
    {
        "name": "Boy Smells",
        "website": "https://www.boysmells.com",
        "country": "United States",
        "price_tier": "premium",
        "notes": "Modern, gender-inclusive brand founded in 2016. Colorful, playful aesthetic.",
        "aliases": ["BS"],
        "fragrances": [
            {"name": "Kush", "description": "Cannabis-inspired", "notes_top": "cannabis", "notes_middle": "suede, amber", "notes_base": "sandalwood, white musk", "price_usd": 39, "size_oz": 8.5},
            {"name": "Cedar Stack", "description": "Fresh cedar", "notes_top": "juniper berry", "notes_middle": "cedar, pine", "notes_base": "black pepper, fir needle", "price_usd": 39, "size_oz": 8.5},
            {"name": "Cinderose", "description": "Smoky rose", "notes_top": "black rose", "notes_middle": "dark oud", "notes_base": "amber, birch tar", "price_usd": 39, "size_oz": 8.5},
            {"name": "LES", "description": "Lower East Side vibes", "notes_top": "basil", "notes_middle": "tomato leaf", "notes_base": "vetiver, cilantro", "price_usd": 39, "size_oz": 8.5},
        ]
    },
    {
        "name": "P.F. Candle Co.",
        "website": "https://pfcandleco.com",
        "country": "United States",
        "price_tier": "mid",
        "notes": "Los Angeles-based indie brand. Hand-poured soy candles in amber jars.",
        "aliases": ["PF Candle", "PF", "PFCC"],
        "fragrances": [
            {"name": "Teakwood & Tobacco", "description": "Smoky and masculine", "notes_top": "tobacco", "notes_middle": "teakwood", "notes_base": "leather, musk", "price_usd": 26, "size_oz": 7.2},
            {"name": "Amber & Moss", "description": "Forest floor", "notes_top": "sage", "notes_middle": "moss, amber", "notes_base": "lavender", "price_usd": 26, "size_oz": 7.2},
            {"name": "Golden Coast", "description": "California dreaming", "notes_top": "eucalyptus", "notes_middle": "sea salt, sage", "notes_base": "redwood", "price_usd": 26, "size_oz": 7.2},
            {"name": "Piñon", "description": "Southwest desert", "notes_top": "piñon pine", "notes_middle": "balsam", "notes_base": "smoke", "price_usd": 26, "size_oz": 7.2},
            {"name": "Black Fig", "description": "Mediterranean fig", "notes_top": "fig", "notes_middle": "turkish rose", "notes_base": "bergamot", "price_usd": 26, "size_oz": 7.2},
        ]
    },
    {
        "name": "Voluspa",
        "website": "https://www.voluspa.com",
        "country": "United States",
        "price_tier": "mid",
        "notes": "LA-based brand known for decorative containers and coconut wax blend.",
        "aliases": [],
        "fragrances": [
            {"name": "Baltic Amber", "description": "Warm amber", "notes_top": "bergamot", "notes_middle": "amber resin", "notes_base": "sandalwood, vanilla", "price_usd": 28, "size_oz": 5.5},
            {"name": "French Cade Lavender", "description": "Herbal lavender", "notes_top": "french cade wood", "notes_middle": "lavender", "notes_base": "verbena", "price_usd": 28, "size_oz": 5.5},
            {"name": "Santiago Huckleberry", "description": "Wild berries", "notes_top": "huckleberry", "notes_middle": "sugar", "notes_base": "vanilla", "price_usd": 28, "size_oz": 5.5},
            {"name": "Goji Tarocco Orange", "description": "Citrus and berry", "notes_top": "tarocco orange", "notes_middle": "goji berry", "notes_base": "rooibos tea", "price_usd": 28, "size_oz": 5.5},
        ]
    },
    {
        "name": "Maison Margiela Replica",
        "website": "https://www.maisonmargiela-fragrances.us",
        "country": "France",
        "price_tier": "luxury",
        "notes": "Home fragrance line evoking specific memories and places.",
        "aliases": ["MM Replica", "Replica", "Margiela"],
        "fragrances": [
            {"name": "By the Fireplace", "description": "Cozy fireside", "notes_top": "cloves, pink pepper", "notes_middle": "chestnut", "notes_base": "guaiac wood, vanilla", "price_usd": 72, "size_oz": 5.8},
            {"name": "Jazz Club", "description": "Smoky lounge", "notes_top": "pink pepper", "notes_middle": "rum", "notes_base": "tobacco, vanilla", "price_usd": 72, "size_oz": 5.8},
            {"name": "Coffee Break", "description": "Morning coffee", "notes_top": "coffee, orange blossom", "notes_middle": "milk mousse", "notes_base": "vanilla, sandalwood", "price_usd": 72, "size_oz": 5.8},
            {"name": "Beach Walk", "description": "Ocean breeze", "notes_top": "bergamot, lemon", "notes_middle": "coconut milk, ylang ylang", "notes_base": "musk, benzoin", "price_usd": 72, "size_oz": 5.8},
        ]
    },
    {
        "name": "Nest New York",
        "website": "https://www.nestnewyork.com",
        "country": "United States",
        "price_tier": "premium",
        "notes": "Modern American luxury fragrance house founded by Laura Slatkin.",
        "aliases": ["NEST"],
        "fragrances": [
            {"name": "Grapefruit", "description": "Fresh citrus", "notes_top": "pink grapefruit", "notes_middle": "lily of the valley", "notes_base": "coriander", "price_usd": 48, "size_oz": 8.1},
            {"name": "Bamboo", "description": "Fresh and green", "notes_top": "white florals", "notes_middle": "bamboo", "notes_base": "musk", "price_usd": 48, "size_oz": 8.1},
            {"name": "Holiday", "description": "Festive blend", "notes_top": "pomegranate", "notes_middle": "pine, cloves", "notes_base": "cinnamon, vanilla", "price_usd": 48, "size_oz": 8.1},
            {"name": "Moroccan Amber", "description": "Exotic amber", "notes_top": "bergamot", "notes_middle": "amber", "notes_base": "eucalyptus, patchouli", "price_usd": 48, "size_oz": 8.1},
        ]
    },
    {
        "name": "Otherland",
        "website": "https://www.otherland.com",
        "country": "United States",
        "price_tier": "mid",
        "notes": "Direct-to-consumer brand with artistic packaging and playful scents.",
        "aliases": [],
        "fragrances": [
            {"name": "Cardamom Milk", "description": "Spiced milk", "notes_top": "saffron", "notes_middle": "cardamom", "notes_base": "milk, sandalwood", "price_usd": 36, "size_oz": 8},
            {"name": "Rattan", "description": "Bohemian living room", "notes_top": "ylang ylang", "notes_middle": "rattan", "notes_base": "sandalwood, tonka", "price_usd": 36, "size_oz": 8},
            {"name": "Sun Room", "description": "Citrus greenhouse", "notes_top": "grapefruit", "notes_middle": "orange blossom", "notes_base": "cardamom", "price_usd": 36, "size_oz": 8},
        ]
    },
    {
        "name": "Brooklyn Candle Studio",
        "website": "https://brooklyncandlestudio.com",
        "country": "United States",
        "price_tier": "mid",
        "notes": "Handcrafted in Brooklyn with eco-friendly soy wax and cotton wicks.",
        "aliases": ["BCS", "Brooklyn Candle"],
        "fragrances": [
            {"name": "Love Potion", "description": "Romantic floral", "notes_top": "rose petals", "notes_middle": "jasmine", "notes_base": "sandalwood", "price_usd": 30, "size_oz": 8},
            {"name": "Santal", "description": "Woody sandalwood", "notes_top": "cardamom", "notes_middle": "sandalwood", "notes_base": "musk", "price_usd": 30, "size_oz": 8},
            {"name": "Japanese Citrus", "description": "Bright and fresh", "notes_top": "yuzu, grapefruit", "notes_middle": "water hyacinth", "notes_base": "cedar", "price_usd": 30, "size_oz": 8},
        ]
    }
]


def seed_data():
    """Seed the database with candle houses and fragrances."""
    app = create_app()

    with app.app_context():
        # Check if data already exists
        if CandleHouse.query.count() > 0:
            print("Database already has data. Skipping seed.")
            return

        # Create Reddit data source
        reddit_source = DataSource(
            name="Reddit - r/luxurycandles",
            source_type="reddit",
            url="https://reddit.com/r/luxurycandles",
            config_json='{"subreddits": ["luxurycandles", "candles", "homefragrance"]}',
            active=True
        )
        db.session.add(reddit_source)

        # Create houses and fragrances
        for house_data in HOUSES:
            house = CandleHouse(
                name=house_data["name"],
                website=house_data.get("website"),
                country=house_data.get("country"),
                price_tier=house_data.get("price_tier"),
                notes=house_data.get("notes")
            )
            db.session.add(house)
            db.session.flush()  # Get house.id

            # Add aliases
            for alias_text in house_data.get("aliases", []):
                alias = Alias(
                    entity_type="house",
                    entity_id=house.id,
                    alias=alias_text.lower()
                )
                db.session.add(alias)

            # Add fragrances
            for frag_data in house_data.get("fragrances", []):
                fragrance = Fragrance(
                    house_id=house.id,
                    name=frag_data["name"],
                    description=frag_data.get("description"),
                    notes_top=frag_data.get("notes_top"),
                    notes_middle=frag_data.get("notes_middle"),
                    notes_base=frag_data.get("notes_base"),
                    price_usd=frag_data.get("price_usd"),
                    size_oz=frag_data.get("size_oz")
                )
                db.session.add(fragrance)

            print(f"Added: {house.name} with {len(house_data.get('fragrances', []))} fragrances")

        db.session.commit()
        print(f"\nSeeded {len(HOUSES)} candle houses!")
        print(f"Total fragrances: {Fragrance.query.count()}")


if __name__ == '__main__':
    seed_data()
