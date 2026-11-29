"""
card_library.py - One place that knows how to build every card in the game.

Always create cards with `create_card("key")`. Every call returns a brand new
Card object, so two Fire Witches on the board are two separate cards (changing
one's HP will not change the other).
"""
from logic.card import Card, WitchCard, EnemyCard


def _fire_witch():
    return WitchCard("Fire Witch", "A fiery sorceress.", "Hot-headed and fearless.", "witch.png", (237, 81, 185), -1, 4, 1, "Witch", 1)

def _ninja():
    return WitchCard("Ninja", "A sneaky ninja.", "Quiet and stealthy, hides in the shadows.", "ninja.png", (237, 181, 185), -1, 2, 2, "Witch", 1)

def _worker():
    return WitchCard("Worker", "A hard worker.", "A busy body always building something.", "boy.png", (50, 50, 250), -1, 1, 4, "Witch", 1)

def _zombie():
    return EnemyCard("Zombie", "A sneaky zombie.", "Smelly and green.", "zombine.png", (216, 57, 71), -1, 2, 1, "Enemy", 1)

def _forest():
    return Card("Forest", "A dark, quiet forest.", "Who knows what grows in here?", None, (40, 110, 60), -1, -1, 0, "Location", 1)

def _herb():
    return Card("Herb", "A useful herb.", "Smells faintly of magic.", None, (120, 190, 80), 1, -1, 0, "Resource", 1)

def _wood():
    return Card("Wood", "A bundle of wood.", "Good for building.", None, (140, 95, 55), 1, -1, 0, "Resource", 1)


CARD_LIBRARY = {
    "fire_witch": _fire_witch,
    "ninja": _ninja,
    "worker": _worker,
    "zombie": _zombie,
    "forest": _forest,
    "herb": _herb,
    "wood": _wood,
}


def create_card(key: str) -> Card:
    """Create a new card from the library by its key (e.g. 'fire_witch')."""
    if key not in CARD_LIBRARY:
        raise KeyError(f"Unknown card '{key}'. Known cards: {', '.join(CARD_LIBRARY)}")
    return CARD_LIBRARY[key]()
