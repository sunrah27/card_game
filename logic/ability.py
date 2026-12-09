class Abilities():
    """
    Ability class to define possible actions for cards.

    Arguments:
        name (str): The name of the ability (e.g., 'explore', 'attack').

    Methods:
        condition(): The condition for the ability to trigger. Defined in subclass.
        execute(): Executes action() if condition() is met.
        action(): Performs the specific ability. Defined in subclass.

    Abilities do not track time themselves. Whatever uses them (e.g. Combat)
    decides WHEN they fire using game time, so pausing / game speed just work.
    """
    def __init__(self, name: str):
        self.name = name

    def condition(self, card, *args, **kwargs):     # method will be overwritten by subclass
        return True

    def execute(self, card, *args, **kwargs) -> bool:
        """Runs action() if condition() passes. Returns True if the ability fired."""
        if self.condition(card, *args, **kwargs):
            self.action(card, *args, **kwargs)
            return True
        return False

    def action(self, card, *args, **kwargs):        # method will be overwritten by subclass
        pass


class Attack(Abilities):
    """
    Standard attack: hits a card on the opposite side (player unit <-> hostile).

    Keyword args:
        power (float): Damage multiplier, e.g. enemies are stronger during the witching hour.
    """
    def __init__(self):
        super().__init__("attack")

    def condition(self, card, target, power: float = 1):
        return target.is_hostile != card.is_hostile and not target.is_dead()

    def action(self, card, target, power: float = 1):
        damage = int(card.atk * power)
        target.take_damage(damage)
        print(f"{card.name} hits {target.name} for {damage} ({target.name} HP: {target.hp})")


class Explore(Abilities):
    """Not implemented yet."""
    def __init__(self):
        super().__init__("explore")


class Summon(Abilities):
    """Not implemented yet."""
    def __init__(self):
        super().__init__("summon")


# These are functions, not lists, so every card gets its OWN ability objects.
# (A shared list would mean every witch shares the same Attack object.)
def witch_abilities():
    return [Attack()]

def enemy_abilities():
    return [Attack()]
