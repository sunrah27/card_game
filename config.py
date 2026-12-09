SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 800
ARENA_WIDTH = 1200
ARENA_HEIGHT = 720
FPS = 120

# Card / stack layout (shared by logic and rendering so they always agree)
CARD_WIDTH = 150
CARD_HEIGHT = 210
STACK_OFFSET = 30           # Vertical gap between cards in a stack
SNAP_DISTANCE = 100         # How close a dropped stack must be to join another stack

# Time
DAY_DURATION = 60           # Length of one full day in seconds (at 1x speed)
WITCHING_HOUR_START = 0.75  # Fraction of the day when the witching hour begins
GAME_SPEEDS = (1, 2, 3)     # Speed multipliers selectable with keys 1, 2, 3

# Combat
WITCHING_HOUR_ENEMY_POWER = 2   # Enemy damage multiplier during the witching hour
HIT_FLASH_TIME = 0.3            # Seconds a card flashes red after being hit

# HUD
HUD_HEIGHT = 40

# Colours I like to use
LIGHT_GREEN = (0, 255, 143)
RED = (255, 75, 57)
BLUE = (0, 87, 255)
PURPLE = (155, 95, 255)
DARK_PURPLE = (35, 23, 44)
PINK = (237, 81, 185)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 170, 0)

BG_COLOUR = (0, 200, 150)
