"""Entity matcher service for detecting candle houses and fragrances in text."""

import re
from typing import List, Tuple
from app.models import db, CandleHouse, Fragrance, Alias, MentionEntity, Mention


class EntityMatcher:
    """Matches text content to known candle houses and fragrances."""

    def __init__(self):
        """Initialize matcher with entity data from database."""
        self._houses = {}
        self._fragrances = {}
        self._aliases = {}
        self._patterns = {}
        self._loaded = False

    def load_entities(self):
        """Load all entities and aliases from database."""
        # Load houses
        for house in CandleHouse.query.all():
            self._houses[house.id] = house.name
            # Create pattern for house name
            pattern = self._create_pattern(house.name)
            self._patterns[pattern] = ('house', house.id, 1.0)

        # Load fragrances
        for fragrance in Fragrance.query.all():
            self._fragrances[fragrance.id] = {
                'name': fragrance.name,
                'house_id': fragrance.house_id,
                'house_name': self._houses.get(fragrance.house_id, '')
            }
            # Create pattern for fragrance name
            pattern = self._create_pattern(fragrance.name)
            self._patterns[pattern] = ('fragrance', fragrance.id, 1.0)

            # Also create combined pattern "House - Fragrance" and "House Fragrance"
            house_name = self._houses.get(fragrance.house_id, '')
            if house_name:
                combined1 = self._create_pattern(f"{house_name} {fragrance.name}")
                combined2 = self._create_pattern(f"{house_name}'s {fragrance.name}")
                self._patterns[combined1] = ('fragrance', fragrance.id, 1.0)
                self._patterns[combined2] = ('fragrance', fragrance.id, 1.0)

        # Load aliases
        for alias in Alias.query.all():
            pattern = self._create_pattern(alias.alias)
            # Aliases have slightly lower confidence since they might be ambiguous
            self._patterns[pattern] = (alias.entity_type, alias.entity_id, 0.9)

        self._loaded = True

    def _create_pattern(self, text: str) -> re.Pattern:
        """Create a regex pattern for matching text.

        Args:
            text: Text to create pattern from

        Returns:
            Compiled regex pattern
        """
        # Escape special regex characters
        escaped = re.escape(text.lower())
        # Allow for common variations (apostrophes, hyphens, spaces)
        escaped = escaped.replace(r"\ ", r"[\s\-']*")
        escaped = escaped.replace(r"'", r"['\u2019]?")
        # Word boundaries to avoid partial matches
        pattern = rf'\b{escaped}\b'
        return re.compile(pattern, re.IGNORECASE)

    def find_entities(self, text: str) -> List[Tuple[str, int, float]]:
        """Find all entity mentions in text.

        Args:
            text: Text to search

        Returns:
            List of tuples (entity_type, entity_id, confidence)
        """
        if not self._loaded:
            self.load_entities()

        if not text:
            return []

        found = []
        text_lower = text.lower()

        for pattern, (entity_type, entity_id, base_confidence) in self._patterns.items():
            if pattern.search(text_lower):
                found.append((entity_type, entity_id, base_confidence))

        # Deduplicate (keep highest confidence for each entity)
        entity_map = {}
        for entity_type, entity_id, confidence in found:
            key = (entity_type, entity_id)
            if key not in entity_map or entity_map[key] < confidence:
                entity_map[key] = confidence

        return [(et, eid, conf) for (et, eid), conf in entity_map.items()]

    def process_mention(self, mention: Mention) -> List[MentionEntity]:
        """Process a mention and create entity links.

        Args:
            mention: Mention to process

        Returns:
            List of created MentionEntity objects
        """
        if not self._loaded:
            self.load_entities()

        # Combine title and content for matching
        text = ''
        if mention.title:
            text += mention.title + ' '
        if mention.content:
            text += mention.content

        entities = self.find_entities(text)
        created = []

        for entity_type, entity_id, confidence in entities:
            # Check if link already exists
            existing = MentionEntity.query.filter_by(
                mention_id=mention.id,
                entity_type=entity_type,
                entity_id=entity_id
            ).first()

            if not existing:
                entity = MentionEntity(
                    mention_id=mention.id,
                    entity_type=entity_type,
                    entity_id=entity_id,
                    confidence=confidence
                )
                db.session.add(entity)
                created.append(entity)

        mention.processed = True
        return created


# Singleton instance
_matcher = None


def get_matcher() -> EntityMatcher:
    """Get the singleton EntityMatcher instance.

    Returns:
        EntityMatcher instance
    """
    global _matcher
    if _matcher is None:
        _matcher = EntityMatcher()
    return _matcher


def reload_matcher():
    """Reload the matcher with fresh data from database."""
    global _matcher
    _matcher = EntityMatcher()
    _matcher.load_entities()
