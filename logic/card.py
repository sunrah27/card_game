class Card:
    """
    Base class for all cards in the game.

    A Card is pure game data. It does not know where it is on screen or how
    it is drawn - the Stack it belongs to owns the position, and the Render
    class (ui/render.py) decides how it looks.

    Attributes:
        name (str): Name of the card.
        desc (str): Description of the card.
        flavour (str): Additional flavour text for the card.
        sprite (str | None): File name of the image in assets/sprites (None = no image).
        colour (tuple): RGB tuple representing the colour of the card.
        value (int): Value of the card, used for various game mechanics (-1 = not shown).
        hp (int): Hit points of the card (-1 = card has no health).
        atk (int): Attack value of the card.
        card_type (str): The type of the card (e.g., Witch, Resource, Enemy, Location).
        stack (int): Whether the card can be stacked with others (1 = yes, 0 = no).
        shield (int): Shield points (0 for most cards).

    Methods:
        use():
            Placeholder method for card actions. Intended to be overridden by subclasses.
        is_dead():
            Checks if the card's HP is zero or less, indicating it's dead.
    """
    def __init__(self, name: str, desc: str, flavour: str, sprite: str, colour: tuple, value: int, hp: int, atk: int, card_type: str, stack: int):
        self.name = name
        self.desc = desc
        self.flavour = flavour
        self.sprite = sprite
        self.colour = colour
        self.value = value
        self.hp = hp
        self.atk = atk
        self.card_type = card_type
        self.stack = stack
        self.shield = 0

    def __repr__(self):
        return f"<{self.card_type} card: {self.name}>"

    def use(self):
        pass

    def is_dead(self):
        return self.hp != -1 and self.hp <= 0


class WitchCard(Card):
    """
    Class for Witch cards, representing units controlled by the player.

    Attributes:
        max_hp (int): Maximum HP of the Witch card.
        max_atk (int): Maximum attack value of the Witch card.
        max_shield (int): Maximum shield value of the Witch card.
        abilities (list): List of abilities the Witch can perform (not implemented yet).
    """
    def __init__(self, name: str, desc: str, flavour: str, sprite: str, colour: tuple, value: int, hp: int, atk: int, card_type: str, stack: int, abilities: list = None):
        super().__init__(name, desc, flavour, sprite, colour, value, hp, atk, card_type, stack)
        self.max_hp = hp
        self.max_atk = atk
        self.max_shield = 0
        self.abilities = abilities or []


class EnemyCard(Card):
    """
    Class for Enemy cards, representing units that the player needs to interact with or defeat.

    Attributes:
        max_hp (int): Maximum HP of the Enemy card.
        abilities (list): List of abilities the Enemy can perform (not implemented yet).
    """
    def __init__(self, name: str, desc: str, flavour: str, sprite: str, colour: tuple, value: int, hp: int, atk: int, card_type: str, stack: int, abilities: list = None):
        super().__init__(name, desc, flavour, sprite, colour, value, hp, atk, card_type, stack)
        self.max_hp = hp
        self.abilities = abilities or []
