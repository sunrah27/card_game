import random
from logic.stack import Stack
from logic.card import Card
from logic.card_library import create_card
from logic.recipe import Task, find_recipe
from logic.combat import Combat
from config import CARD_WIDTH, CARD_HEIGHT, SNAP_DISTANCE, SCREEN_WIDTH, SCREEN_HEIGHT, HUD_HEIGHT


class Board:
    """
    The game world: every stack on the table and the rules for moving them.

    This is pure game logic - no pygame and no drawing. The gameplay screen
    turns mouse events into calls like `pick_up()`, `drag_to()` and `drop()`,
    and the Render class reads `stacks` to draw them.

    Attributes:
        stacks (list[Stack]): All stacks. Later stacks are drawn on top.
        dragging (Stack | None): The stack currently held by the mouse.
    """
    def __init__(self):
        self.stacks = []
        self.dragging = None
        self._drag_offset = (0, 0)

        # Playable area (stacks are kept inside this)
        self.min_x, self.min_y = 0, HUD_HEIGHT
        self.max_x, self.max_y = SCREEN_WIDTH - CARD_WIDTH, SCREEN_HEIGHT - CARD_HEIGHT

        # Areas new cards should not spawn in, as (x, y, width, height), e.g. where a UI button sits
        self.blocked_areas = []

    # ---------- Creating cards ----------
    def add_stack(self, x, y, cards) -> Stack:
        stack = Stack(x, y, list(cards))
        self.stacks.append(stack)
        return stack

    def spawn_card(self, card: Card, near: tuple = None) -> Stack:
        """Place a new card on the board in a free spot, close to `near` if given."""
        x, y = self._find_free_spot(near)
        return self.add_stack(x, y, [card])

    def stack_at(self, x, y):
        """Return the stack whose top-left corner is exactly (x, y), if any."""
        for stack in self.stacks:
            if stack.x == x and stack.y == y:
                return stack
        return None

    # ---------- Dragging ----------
    def pick_up(self, mouse_pos) -> bool:
        """Start dragging the card under the mouse (and every card below it)."""
        for stack in reversed(self.stacks):          # top-most stack first
            index = stack.get_clicked_card_index(mouse_pos)
            if index == -1:
                continue
            if any(card.is_hostile for card in stack.cards[index:]):
                return False                         # enemies can't be picked up
            self.dragging = stack.split(index)
            self._drag_offset = (mouse_pos[0] - self.dragging.x, mouse_pos[1] - self.dragging.y)
            self.stacks.append(self.dragging)        # held stack is drawn on top
            self._remove_empty_stacks()
            return True
        return False

    def drag_to(self, mouse_pos):
        if self.dragging:
            self.dragging.move_to(mouse_pos[0] - self._drag_offset[0], mouse_pos[1] - self._drag_offset[1])

    def drop(self):
        """Drop the held stack: join the nearest stack within SNAP_DISTANCE, or stay where it is."""
        if not self.dragging:
            return
        target = self._closest_stack_to(self.dragging)
        if target:
            for card in self.dragging.cards:
                target.add_card(card)
            self.stacks.remove(self.dragging)
        else:
            self._clamp(self.dragging)
        self.dragging = None

    # ---------- Queries ----------
    def has_units(self) -> bool:
        """True while the player still has at least one unit that can fight."""
        return any(card.can_fight and not card.is_hostile
                   for stack in self.stacks for card in stack.cards)

    # ---------- Time ----------
    def update(self, game_dt: float, enemy_power: float = 1):
        """
        Advance everything that depends on time by `game_dt` game seconds.
        Called once per frame by the gameplay screen with time from the GameClock.

        Each stack is either fighting (unit + hostile) or working on a recipe.
        Fights take priority, so a stack under attack stops producing.
        """
        for stack in list(self.stacks):
            for card in stack.cards:                  # count down hit flashes
                if card.hit_timer > 0:
                    card.hit_timer = max(card.hit_timer - game_dt, 0.0)

            if stack is self.dragging:
                continue                              # no progress while held

            if Combat.is_fight(stack.cards):
                stack.task = None
                self._update_combat(stack, game_dt, enemy_power)
            else:
                stack.combat = None                   # fight over / retreated
                self._update_task(stack, game_dt)
        self._remove_empty_stacks()

    def _update_combat(self, stack: Stack, game_dt: float, enemy_power: float):
        if stack.combat is None:
            stack.combat = Combat()
            print(f"Fight started: {', '.join(c.name for c in stack.cards)}")

        for card in stack.combat.update(stack.cards, game_dt, enemy_power):
            self._kill(stack, card)

        if not Combat.is_fight(stack.cards):
            stack.combat = None
            print("Fight over")

    def _kill(self, stack: Stack, card: Card):
        """Remove a dead card and drop its loot next to the stack."""
        print(f"{card.name} died")
        stack.remove_card(card)
        for key in card.loot:
            self.spawn_card(create_card(key), near=(stack.x, stack.y))

    def _update_task(self, stack: Stack, game_dt: float):
        recipe = find_recipe(stack.cards)

        if recipe is None:
            stack.task = None                         # cards don't make a recipe
            return
        if stack.task is None or stack.task.recipe is not recipe:
            stack.task = Task(recipe)                 # new recipe: start from zero

        stack.task.elapsed += game_dt
        if stack.task.is_done:
            self._complete_task(stack)

    def _complete_task(self, stack: Stack):
        recipe = stack.task.recipe
        for name in recipe.consumes:
            card = next((c for c in stack.cards if c.name == name), None)
            if card:
                stack.remove_card(card)
        for key in recipe.produces:
            self.spawn_card(create_card(key), near=(stack.x, stack.y))
        print(f"{recipe.name} finished -> {', '.join(recipe.produces)}")
        stack.task = None                             # restarts next frame if still matching

    # ---------- Helpers ----------
    def _closest_stack_to(self, moving: Stack):
        closest, min_distance = None, float("inf")
        for stack in self.stacks:
            if stack is moving or not stack.cards:
                continue
            dx = moving.x - stack.x
            dy = moving.y - stack.bottom_y()
            distance = (dx ** 2 + dy ** 2) ** 0.5
            if distance < SNAP_DISTANCE and distance < min_distance:
                closest, min_distance = stack, distance
        return closest

    def _clamp(self, stack: Stack):
        stack.x = max(self.min_x, min(stack.x, self.max_x))
        stack.y = max(self.min_y, min(stack.y, self.max_y))

    def _remove_empty_stacks(self):
        self.stacks[:] = [s for s in self.stacks if s.cards]

    def _overlaps_any(self, x, y) -> bool:
        for sx, sy, sw, sh in [stack.bounds() for stack in self.stacks] + self.blocked_areas:
            if x < sx + sw and x + CARD_WIDTH > sx and y < sy + sh and y + CARD_HEIGHT > sy:
                return True
        return False

    def _find_free_spot(self, near: tuple = None) -> tuple:
        """Find a spot that doesn't overlap other stacks. Tries close to `near` first."""
        if near:
            step_x, step_y = CARD_WIDTH + 20, CARD_HEIGHT // 2
            for ring in range(1, 4):
                for dx, dy in ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)):
                    x = min(max(near[0] + dx * step_x * ring, self.min_x), self.max_x)
                    y = min(max(near[1] + dy * step_y * ring, self.min_y), self.max_y)
                    if not self._overlaps_any(x, y):
                        return (x, y)
        for _ in range(50):
            x = random.randint(self.min_x, self.max_x)
            y = random.randint(self.min_y, self.max_y)
            if not self._overlaps_any(x, y):
                return (x, y)
        # Board is too crowded to find a free spot - just put it somewhere
        return (random.randint(self.min_x, self.max_x), random.randint(self.min_y, self.max_y))
