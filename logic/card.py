from config import HIT_FLASH_TIME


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
        shield (int): Shield points, removed before HP when taking damage.
        abilities (list): Ability objects this card can use (see logic/ability.py).
        attack_speed (float): Game seconds between attacks when fighting.
        loot (list[str]): Card library keys dropped when this card dies.
        hit_timer (float): Counts down after being hit. The renderer uses it to flash the card.

    Methods:
        is_dead(): True if the card has HP and it has reached 0.
        take_damage(amount): Removes shield first, then HP.
        get_ability(name) / perform_ability(name, ...): Find / use an ability by name.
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
        self.abilities = []
        self.attack_speed = 2.0
        self.loot = []
        self.hit_timer = 0.0

    def __repr__(self):
        return f"<{self.card_type} card: {self.name}>"

    # ---------- Sides ----------
    @property
    def is_hostile(self) -> bool:
        """Hostile cards fight against the player."""
        return self.card_type == "Enemy"

    @property
    def can_fight(self) -> bool:
        """Any card with an attack ability can take part in a fight."""
        return self.get_ability("attack") is not None

    # ---------- Health ----------
    def is_dead(self) -> bool:
        return self.hp != -1 and self.hp <= 0

    def take_damage(self, amount: int):
        blocked = min(self.shield, amount)
        self.shield -= blocked
        amount -= blocked
        self.hp = max(self.hp - amount, 0)
        self.hit_timer = HIT_FLASH_TIME

    # ---------- Abilities ----------
    def get_ability(self, ability_name: str):
        for ability in self.abilities:
            if ability.name == ability_name:
                return ability
        return None

    def perform_ability(self, ability_name: str, *args, **kwargs) -> bool:
        """Use an ability by name. Returns True if it fired."""
        ability = self.get_ability(ability_name)
        if ability:
            return ability.execute(self, *args, **kwargs)
        return False


class WitchCard(Card):
    """
    Class for Witch cards, representing units controlled by the player.

    Attributes:
        max_hp (int): Maximum HP of the Witch card.
        max_atk (int): Maximum attack value of the Witch card.
        max_shield (int): Maximum shield value of the Witch card.
    """
    def __init__(self, name: str, desc: str, flavour: str, sprite: str, colour: tuple, value: int, hp: int, atk: int, card_type: str, stack: int, abilities: list = None, attack_speed: float = 2.0):
        super().__init__(name, desc, flavour, sprite, colour, value, hp, atk, card_type, stack)
        self.max_hp = hp
        self.max_atk = atk
        self.max_shield = 0
        self.abilities = abilities or []
        self.attack_speed = attack_speed


class EnemyCard(Card):
    """
    Class for Enemy cards, representing units that the player needs to interact with or defeat.

    Attributes:
        max_hp (int): Maximum HP of the Enemy card.
    """
    def __init__(self, name: str, desc: str, flavour: str, sprite: str, colour: tuple, value: int, hp: int, atk: int, card_type: str, stack: int, abilities: list = None, attack_speed: float = 3.0, loot: list = None):
        super().__init__(name, desc, flavour, sprite, colour, value, hp, atk, card_type, stack)
        self.max_hp = hp
        self.abilities = abilities or []
        self.attack_speed = attack_speed
        self.loot = loot or []
