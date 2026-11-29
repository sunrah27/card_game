"""
recipe.py - Timed actions that happen when certain cards are stacked together.

Like Stacklands / WitchHand: put the right cards in a stack and a progress bar
starts. When the bar fills up, the recipe produces new cards (and can use up
some of the cards in the stack). If the stack still matches afterwards, the
bar starts again.
"""
from collections import Counter


class Recipe:
    """
    Attributes:
        name (str): Shown on the progress bar (e.g. "Gathering herbs").
        ingredients (dict[str, int]): Exact card names -> how many are needed.
        duration (float): Game seconds it takes to finish.
        produces (list[str]): Card library keys created when it finishes.
        consumes (list[str]): Card names removed from the stack when it finishes.
    """
    def __init__(self, name: str, ingredients: dict, duration: float, produces: list, consumes: list = None):
        self.name = name
        self.ingredients = Counter(ingredients)
        self.duration = duration
        self.produces = produces
        self.consumes = consumes or []

    def matches(self, cards) -> bool:
        """True if the stack contains exactly these ingredients, nothing more."""
        return Counter(card.name for card in cards) == self.ingredients


class Task:
    """A recipe that a particular stack is currently working on."""
    def __init__(self, recipe: Recipe):
        self.recipe = recipe
        self.elapsed = 0.0

    @property
    def progress(self) -> float:
        """0.0 -> 1.0, used by the renderer to draw the progress bar."""
        return min(self.elapsed / self.recipe.duration, 1.0)

    @property
    def is_done(self) -> bool:
        return self.elapsed >= self.recipe.duration


# Add new recipes here. Order matters: the first match wins.
RECIPES = [
    Recipe("Gathering herbs", {"Fire Witch": 1, "Forest": 1}, duration=8, produces=["herb"]),
    Recipe("Chopping wood", {"Worker": 1, "Forest": 1}, duration=10, produces=["wood"]),
    Recipe("Scouting", {"Ninja": 1, "Forest": 1}, duration=15, produces=["herb", "wood"]),
]


def find_recipe(cards):
    """Return the first recipe the cards match, or None."""
    for recipe in RECIPES:
        if recipe.matches(cards):
            return recipe
    return None
