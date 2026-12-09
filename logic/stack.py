from logic.card import Card
from config import CARD_WIDTH, CARD_HEIGHT, STACK_OFFSET


class Stack:
    """
    Represents a stack of cards on the board.

    The Stack owns the position. Card i in the stack sits at
    (x, y + i * STACK_OFFSET). This is pure logic - no pygame - so the
    Render class reads these positions to draw, but never changes them.

    Attributes:
        x (float): The x-coordinate of the stack's top-left corner.
        y (float): The y-coordinate of the stack's top-left corner.
        cards (list[Card]): The cards in the stack, top card first.
        task (Task | None): The timed recipe this stack is currently working on.
        combat (Combat | None): The fight happening in this stack, if any.
    """
    def __init__(self, x, y, cards=None):
        self.x = x
        self.y = y
        self.cards = cards if cards else []
        self.task = None
        self.combat = None

    def __iter__(self):
        return iter(self.cards)

    def __len__(self):
        return len(self.cards)

    def __str__(self):
        card_names = [card.name for card in self.cards]
        return f"Stack at ({self.x}, {self.y}) with cards: {', '.join(card_names)}"

    # ---------- Positions ----------
    def card_position(self, index: int) -> tuple:
        """Top-left (x, y) of the card at `index`."""
        return (self.x, self.y + index * STACK_OFFSET)

    def bottom_y(self) -> float:
        """The y-coordinate where the next card added would sit."""
        return self.y + len(self.cards) * STACK_OFFSET

    def bounds(self) -> tuple:
        """(x, y, width, height) of the whole stack."""
        height = CARD_HEIGHT + max(len(self.cards) - 1, 0) * STACK_OFFSET
        return (self.x, self.y, CARD_WIDTH, height)

    # ---------- Card management ----------
    def add_card(self, card: Card):
        """Adds a card to the bottom of the stack."""
        self.cards.append(card)

    def remove_card(self, card: Card):
        self.cards.remove(card)

    def get_clicked_card_index(self, mouse_pos) -> int:
        """
        Returns the index of the card under `mouse_pos`, or -1 if none.
        Checks from the last (front-most) card backwards, because later cards
        are drawn on top of earlier ones.
        """
        mx, my = mouse_pos
        for i in reversed(range(len(self.cards))):
            cx, cy = self.card_position(i)
            if cx <= mx < cx + CARD_WIDTH and cy <= my < cy + CARD_HEIGHT:
                return i
        return -1

    def split(self, index):
        """
        Splits the stack at `index`. Cards from `index` onward move into a new
        Stack, which is returned. Returns None if the index is out of range.
        """
        if index < 0 or index >= len(self.cards):
            return None
        new_x, new_y = self.card_position(index)
        new_stack = Stack(new_x, new_y, self.cards[index:])
        self.cards = self.cards[:index]
        return new_stack

    def move_to(self, x, y):
        self.x = x
        self.y = y
