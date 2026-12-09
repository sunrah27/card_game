import random


class Combat:
    """
    A fight happening inside one stack.

    Works like a recipe Task: the Board creates one when a stack contains a
    player unit AND a hostile card, and removes it when that stops being true
    (one side died, or the player dragged their unit out to retreat).

    Every fighter has its own attack timer that grows with game time. When a
    timer reaches the card's attack_speed, the card uses its "attack" ability.

    Targeting:
        - Player units all focus the first enemy in the stack.
        - Enemies pick a random player unit.
    """
    def __init__(self):
        self.timers = {}            # card -> game seconds since its last attack

    # ---------- Who is fighting ----------
    @staticmethod
    def sides(cards):
        """Split cards into (player units, enemies). Ignores cards that can't fight."""
        units = [c for c in cards if c.can_fight and not c.is_hostile and not c.is_dead()]
        enemies = [c for c in cards if c.can_fight and c.is_hostile and not c.is_dead()]
        return units, enemies

    @staticmethod
    def is_fight(cards) -> bool:
        units, enemies = Combat.sides(cards)
        return bool(units) and bool(enemies)

    def progress(self, card) -> float:
        """0.0 -> 1.0 until this card's next attack. Used by the renderer."""
        return min(self.timers.get(card, 0.0) / card.attack_speed, 1.0)

    # ---------- Update ----------
    def update(self, cards, game_dt: float, enemy_power: float = 1) -> list:
        """
        Advance every fighter's attack timer by game_dt and resolve attacks.
        Returns the cards that died this frame (the Board removes them).
        """
        units, enemies = self.sides(cards)
        fighters = units + enemies

        # Forget timers for cards that left the fight
        self.timers = {card: t for card, t in self.timers.items() if card in fighters}

        for card in fighters:
            if card.is_dead():
                continue
            targets = [t for t in (units if card.is_hostile else enemies) if not t.is_dead()]
            if not targets:
                break                               # the other side is all dead

            self.timers[card] = self.timers.get(card, 0.0) + game_dt
            if self.timers[card] >= card.attack_speed:
                self.timers[card] -= card.attack_speed
                target = random.choice(targets) if card.is_hostile else targets[0]
                power = enemy_power if card.is_hostile else 1
                card.perform_ability("attack", target, power=power)

        return [card for card in fighters if card.is_dead()]
