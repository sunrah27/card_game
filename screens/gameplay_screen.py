import pygame
from logic.board import Board
from logic.clock import GameClock
from logic.card_library import create_card
from ui.ui_manager import Button
from ui.render import Render
from config import *


class GameplayScreen:
    """
    Glue between the player, the game logic and the renderer.

        handle_input(events)  -> turns mouse/keyboard events into Board / Clock calls
        update(dt)            -> moves time forward (Clock), then the world (Board)
        render()              -> asks Render to draw the Board and HUD

    No game rules live here and no card drawing code lives here.
    """
    BANNER_TIME = 2.5   # seconds a banner message stays on screen

    def __init__(self, screen, game_state_manager):
        self.screen = screen
        self.game_state_manager = game_state_manager

        self.renderer = Render(self.screen)

        # UI
        self.add_card_button = Button("Add Card", 0, SCREEN_HEIGHT - 100, 150, 100, self.add_card,
                                      bg_normal=(255, 0, 0, 255), bg_hover=(150, 0, 0, 255), bg_pressed=(150, 0, 0, 255))
        self.new_game()

    def new_game(self):
        """Start (or restart) a game with a fresh board and clock."""
        self.board = Board()
        self.board.blocked_areas.append(tuple(self.add_card_button.rect))
        self.clock = GameClock()
        self.game_over = False
        self.banner_text = None
        self.banner_timer = 0.0

        # Things that happen at certain times of day
        self.clock.on("witching_hour", self.on_witching_hour)
        self.clock.on("new_day", self.on_new_day)

        self.setup_game()

    def setup_game(self):
        self.board.add_stack(100, 100, [create_card("fire_witch")])
        self.board.add_stack(300, 100, [create_card("ninja")])
        self.board.add_stack(500, 100, [create_card("worker")])
        self.board.add_stack(800, 100, [create_card("forest")])
        self.board.add_stack(1000, 100, [create_card("forest")])
        self.show_banner(f"Day {self.clock.day}")

    # ---------- Timed events ----------
    def on_witching_hour(self, day):
        self.show_banner("The Witching Hour")
        for _ in range(day):                         # one more zombie each night
            self.board.spawn_card(create_card("zombie"))

    def on_new_day(self, day):
        self.show_banner(f"Day {day}")

    def show_banner(self, text):
        self.banner_text = text
        self.banner_timer = self.BANNER_TIME

    # ---------- Input ----------
    def handle_input(self, events):
        if self.game_over:
            for event in events:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.new_game()
            return

        self.add_card_button.update()

        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not self.add_card_button.is_clicked(event.pos):
                    self.board.pick_up(event.pos)

            elif event.type == pygame.MOUSEMOTION:
                self.board.drag_to(event.pos)

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.board.drop()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.clock.toggle_pause()
                elif event.key == pygame.K_1:
                    self.clock.set_speed(GAME_SPEEDS[0])
                elif event.key == pygame.K_2:
                    self.clock.set_speed(GAME_SPEEDS[1])
                elif event.key == pygame.K_3:
                    self.clock.set_speed(GAME_SPEEDS[2])

    # ---------- Update ----------
    def update(self, dt):
        """dt = real seconds since the last frame."""
        game_dt = self.clock.update(dt)
        enemy_power = WITCHING_HOUR_ENEMY_POWER if self.clock.is_witching_hour else 1
        self.board.update(game_dt, enemy_power)

        if not self.game_over and not self.board.has_units():
            self.game_over = True
            self.clock.paused = True
            self.board.drop()

        if self.banner_timer > 0:
            self.banner_timer -= dt

    # ---------- Render ----------
    def render(self):
        self.renderer.draw_board(self.board, self.clock)
        self.renderer.draw_hud(self.clock)
        self.add_card_button.render(self.screen)

        if self.game_over:
            self.renderer.draw_banner("Your coven has fallen", subtext=f"You survived until day {self.clock.day}  -  press R to start again")
        elif self.banner_timer > 0 and self.banner_text:
            fade = min(1.0, self.banner_timer / 0.5)      # fade out in the last half second
            self.renderer.draw_banner(self.banner_text, int(255 * fade))

    # ---------- Buttons ----------
    def add_card(self):
        new_x = 5
        new_y = SCREEN_HEIGHT - 100 - 10 - CARD_HEIGHT

        stack = self.board.stack_at(new_x, new_y)
        if stack:
            stack.add_card(create_card("fire_witch"))
        else:
            self.board.add_stack(new_x, new_y, [create_card("fire_witch")])
