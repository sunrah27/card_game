import os
import pygame
from config import *


ASSET_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")


class Render:
    """
    Draws the game. It only READS game objects (Board, Stack, Card, GameClock)
    and never changes them, so all game rules stay in logic/.

    Rule of thumb:
        logic/  decides WHAT is happening  (positions, stats, timers)
        ui/     decides HOW it looks       (colours, fonts, sizes, images)

    Performance:
        - Fonts are created once in __init__.
        - Sprites are loaded and scaled once (_sprite_cache).
        - Each card face is drawn once to its own Surface and reused every
          frame (_card_cache). If a card's stats change, its look changes, so
          a new face is drawn automatically.
    """
    SHADOW_OFFSET = 7
    CARD_PADDING = 12
    HEADER_HEIGHT = 30
    BORDER = 2
    BORDER_RADIUS = 7
    SPRITE_SIZE = 100

    def __init__(self, screen) -> None:
        self.screen = screen
        self.font_card = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 22)
        self.font_hud = pygame.font.Font(None, 30)
        self.font_banner = pygame.font.Font(None, 72)
        self._sprite_cache = {}
        self._card_cache = {}

        # Pre-made overlay used to darken the board during the witching hour
        self._night_overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        self._night_overlay.fill((*DARK_PURPLE, 140))

        # Pre-made red card shape used to flash a card when it gets hit
        self._hit_overlay = pygame.Surface((CARD_WIDTH, CARD_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(self._hit_overlay, (255, 0, 0, 255), self._hit_overlay.get_rect(), border_radius=self.BORDER_RADIUS)

    # =====================================================================
    # Board
    # =====================================================================
    def draw_board(self, board, clock=None) -> None:
        """Draw the background, every stack and their progress bars."""
        self.screen.fill(BG_COLOUR)
        if clock and clock.is_witching_hour:
            self.screen.blit(self._night_overlay, (0, 0))

        for stack in board.stacks:
            self.draw_stack(stack, lifted=stack is board.dragging)

    def draw_stack(self, stack, lifted: bool = False) -> None:
        """Draw every card of a stack at the positions the Stack gives us."""
        lift = -6 if lifted else 0            # held stacks float slightly
        for i, card in enumerate(stack.cards):
            x, y = stack.card_position(i)
            self.draw_card(card, x, y + lift)
            if stack.combat and card.can_fight:
                self.draw_attack_timer(x, y + lift, stack.combat.progress(card), card.is_hostile)
            if card.hit_timer > 0:
                self.draw_hit_flash(x, y + lift, card.hit_timer / HIT_FLASH_TIME)

        if stack.combat:
            self.draw_progress_bar(stack.x, stack.y + lift - 22, 1.0, "Fighting!", fill=RED)
        elif stack.task:
            self.draw_progress_bar(stack.x, stack.y + lift - 22, stack.task.progress, stack.task.recipe.name)

    def draw_attack_timer(self, x, y, progress: float, hostile: bool) -> None:
        """Thin bar in the card's top edge (the part still visible inside a stack)."""
        bar_x, bar_y = x + self.CARD_PADDING, y + 3
        bar_w, bar_h = CARD_WIDTH - 2 * self.CARD_PADDING, 6
        pygame.draw.rect(self.screen, BLACK, (bar_x, bar_y, bar_w, bar_h), border_radius=3)
        inner = int((bar_w - 2) * progress)
        if inner > 0:
            colour = RED if hostile else WHITE
            pygame.draw.rect(self.screen, colour, (bar_x + 1, bar_y + 1, inner, bar_h - 2), border_radius=2)

    def draw_hit_flash(self, x, y, strength: float) -> None:
        """Red tint over a card. strength goes 1.0 -> 0.0 as the flash fades."""
        self._hit_overlay.set_alpha(int(150 * strength))
        self.screen.blit(self._hit_overlay, (x, y))

    def draw_progress_bar(self, x, y, progress: float, label: str = "", fill: tuple = YELLOW) -> None:
        width, height = CARD_WIDTH, 18
        pygame.draw.rect(self.screen, BLACK, (x, y, width, height), border_radius=4)
        inner = int((width - 4) * progress)
        if inner > 0:
            pygame.draw.rect(self.screen, fill, (x + 2, y + 2, inner, height - 4), border_radius=3)
        if label:
            centre = (x + width // 2, y + height // 2 + 1)
            outline = self.font_small.render(label, True, BLACK)
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                self.screen.blit(outline, outline.get_rect(center=(centre[0] + ox, centre[1] + oy)))
            text = self.font_small.render(label, True, WHITE)
            self.screen.blit(text, text.get_rect(center=centre))

    # =====================================================================
    # Cards
    # =====================================================================
    def draw_card(self, card, x, y) -> None:
        """Draw `card` with its top-left corner at (x, y)."""
        surface = self._get_card_surface(card)
        self.screen.blit(surface, (x, y))

    def _card_key(self, card) -> tuple:
        """Everything that affects how a card looks. Same key = same picture."""
        return (card.name, card.sprite, card.colour, card.value, card.hp, card.atk, card.shield)

    def _get_card_surface(self, card) -> pygame.Surface:
        key = self._card_key(card)
        if key not in self._card_cache:
            self._card_cache[key] = self._build_card_surface(card)
        return self._card_cache[key]

    def _build_card_surface(self, card) -> pygame.Surface:
        """Draw a card face (with shadow) onto its own transparent Surface."""
        w, h = CARD_WIDTH, CARD_HEIGHT
        pad, border, header_h, radius = self.CARD_PADDING, self.BORDER, self.HEADER_HEIGHT, self.BORDER_RADIUS
        surface = pygame.Surface((w + self.SHADOW_OFFSET, h + self.SHADOW_OFFSET), pygame.SRCALPHA)

        # Shadow
        shadow = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0, 0, 0, 100), shadow.get_rect(), border_radius=radius)
        surface.blit(shadow, (self.SHADOW_OFFSET, self.SHADOW_OFFSET))

        # Card body
        pygame.draw.rect(surface, card.colour, (0, 0, w, h), 0, radius)

        # Dark frame (header + border)
        frame = pygame.Surface((w - 2 * pad, h - 2 * pad), pygame.SRCALPHA)
        frame.fill((0, 0, 0, 180))
        surface.blit(frame, (pad, pad))

        # Inner body
        pygame.draw.rect(surface, card.colour, (pad + border, pad + border + header_h,
                                                w - 2 * pad - 2 * border, h - 2 * pad - 2 * border - header_h))

        # Sprite (or a placeholder letter if the card has no image)
        sprite = self._get_sprite(card.sprite)
        centre = (w // 2, h // 2)
        if sprite:
            surface.blit(sprite, sprite.get_rect(center=centre))
        else:
            pygame.draw.circle(surface, (0, 0, 0, 90), centre, 36)
            letter = self.font_banner.render(card.name[:1], True, WHITE)
            surface.blit(letter, letter.get_rect(center=(centre[0], centre[1] + 2)))

        # Name
        name = self.font_card.render(card.name, True, WHITE)
        surface.blit(name, name.get_rect(center=(w // 2, pad + header_h // 2 + 1)))

        # Bottom stats: value (resources) or attack (units) on the left, HP on the right
        bottom_y = h - pad - border - self.font_card.get_height() - 5
        if card.value != -1:
            left = self.font_card.render(str(card.value), True, WHITE)
        elif card.hp != -1:
            left = self.font_card.render(str(card.atk), True, WHITE)
        else:
            left = None
        if left:
            surface.blit(left, (pad + border + 5, bottom_y))
        if card.hp != -1:
            hp = self.font_card.render(str(card.hp), True, WHITE)
            surface.blit(hp, (w - pad - border - hp.get_width() - 5, bottom_y))

        # Shield (top right)
        if card.shield > 0:
            shield = self.font_card.render(str(card.shield), True, WHITE)
            surface.blit(shield, (w - pad - border - shield.get_width() - 5, pad + 5))

        return surface

    def _get_sprite(self, sprite_name):
        """Load + scale a sprite once. Returns None if there is no image."""
        if not sprite_name:
            return None
        if sprite_name not in self._sprite_cache:
            try:
                image = pygame.image.load(os.path.join(ASSET_DIR, "sprites", sprite_name)).convert_alpha()
                image = pygame.transform.smoothscale(image, (self.SPRITE_SIZE, self.SPRITE_SIZE))
            except (pygame.error, FileNotFoundError) as e:
                print(f"Error loading image '{sprite_name}': {e}")
                image = None                  # cache the failure so we don't retry every frame
            self._sprite_cache[sprite_name] = image
        return self._sprite_cache[sprite_name]

    # =====================================================================
    # HUD
    # =====================================================================
    def draw_hud(self, clock) -> None:
        """Top bar: day number, phase, day progress, speed / pause."""
        width = self.screen.get_width()
        pygame.draw.rect(self.screen, DARK_PURPLE, (0, 0, width, HUD_HEIGHT))

        # Day + phase
        phase_colour = PURPLE if clock.is_witching_hour else YELLOW
        day_text = self.font_hud.render(f"Day {clock.day}", True, WHITE)
        phase_text = self.font_hud.render(clock.phase, True, phase_colour)
        self.screen.blit(day_text, (15, 11))
        self.screen.blit(phase_text, (15 + day_text.get_width() + 15, 11))

        # Day progress bar, with the witching hour section shaded purple
        bar_x, bar_y, bar_w, bar_h = 300, 12, 500, 16
        witching_x = bar_x + int(bar_w * clock.witching_hour_start)
        pygame.draw.rect(self.screen, (70, 60, 40), (bar_x, bar_y, bar_w, bar_h), border_radius=4)
        pygame.draw.rect(self.screen, (60, 35, 90), (witching_x, bar_y, bar_x + bar_w - witching_x, bar_h),
                         border_top_right_radius=4, border_bottom_right_radius=4)
        marker_x = bar_x + int(bar_w * clock.day_progress)
        pygame.draw.rect(self.screen, WHITE, (marker_x - 2, bar_y - 3, 4, bar_h + 6))

        # Speed / pause + controls hint
        status = "PAUSED" if clock.paused else f"Speed x{clock.speed}"
        status_text = self.font_hud.render(status, True, RED if clock.paused else WHITE)
        self.screen.blit(status_text, (830, 11))
        hint = self.font_small.render("Space: pause   1/2/3: speed", True, (190, 180, 200))
        self.screen.blit(hint, (width - hint.get_width() - 15, 13))

    def draw_banner(self, text: str, alpha: int = 255, subtext: str = None) -> None:
        """Big centred message, e.g. 'Day 2' or 'The Witching Hour', with optional smaller line below."""
        label = self.font_banner.render(text, True, WHITE)
        label.set_alpha(alpha)
        sub = self.font_hud.render(subtext, True, WHITE) if subtext else None
        width = max(label.get_width(), sub.get_width() if sub else 0) + 60
        height = label.get_height() + 30 + (sub.get_height() + 10 if sub else 0)

        backing = pygame.Surface((width, height), pygame.SRCALPHA)
        backing.fill((0, 0, 0, int(140 * alpha / 255)))
        rect = backing.get_rect(center=(self.screen.get_width() // 2, self.screen.get_height() // 2 - 100))
        self.screen.blit(backing, rect)
        self.screen.blit(label, label.get_rect(midtop=(rect.centerx, rect.top + 15)))
        if sub:
            sub.set_alpha(alpha)
            self.screen.blit(sub, sub.get_rect(midbottom=(rect.centerx, rect.bottom - 12)))
