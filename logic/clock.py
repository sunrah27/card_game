from config import DAY_DURATION, WITCHING_HOUR_START


class GameClock:
    """
    Keeps track of in-game time: the day number, the time of day, pausing
    and game speed.

    Each frame, call `update(real_dt)` with the real seconds since the last
    frame. It returns the *game* seconds that passed (0 while paused, doubled
    at 2x speed, ...). Hand that number to everything that should follow game
    time, such as recipe progress bars.

    Other parts of the game can react to moments in the day by subscribing:

        clock.on("witching_hour", spawn_enemies)
        clock.on("new_day", start_new_day)

    Events:
        "new_day"        -> callback(day_number)    when a new day starts
        "witching_hour"  -> callback(day_number)    when the evening witching hour starts
    """

    DAY = "Day"
    WITCHING_HOUR = "Witching Hour"

    def __init__(self, day_duration: float = DAY_DURATION, witching_hour_start: float = WITCHING_HOUR_START):
        self.day_duration = day_duration
        self.witching_hour_start = witching_hour_start  # fraction of the day, e.g. 0.75
        self.day = 1
        self.time_of_day = 0.0      # seconds since the current day started
        self.total_time = 0.0       # game seconds since the game started
        self.speed = 1
        self.paused = False
        self._witching_hour_fired = False
        self._listeners = {}

    # ---------- Events ----------
    def on(self, event_name: str, callback):
        """Register `callback` to be called when `event_name` happens."""
        self._listeners.setdefault(event_name, []).append(callback)

    def _emit(self, event_name: str, *args):
        for callback in self._listeners.get(event_name, []):
            callback(*args)

    # ---------- Controls ----------
    def toggle_pause(self):
        self.paused = not self.paused

    def set_speed(self, speed: int):
        self.speed = speed
        self.paused = False

    # ---------- Queries ----------
    @property
    def day_progress(self) -> float:
        """0.0 at the start of the day, 1.0 at the very end."""
        return self.time_of_day / self.day_duration

    @property
    def phase(self) -> str:
        if self.day_progress >= self.witching_hour_start:
            return self.WITCHING_HOUR
        return self.DAY

    @property
    def is_witching_hour(self) -> bool:
        return self.phase == self.WITCHING_HOUR

    # ---------- Update ----------
    def update(self, real_dt: float) -> float:
        """Advance the clock. Returns the game time (seconds) that passed."""
        if self.paused:
            return 0.0

        game_dt = real_dt * self.speed
        self.total_time += game_dt
        self.time_of_day += game_dt

        # Evening: witching hour starts (fire once per day)
        if not self._witching_hour_fired and self.is_witching_hour:
            self._witching_hour_fired = True
            self._emit("witching_hour", self.day)

        # Midnight: roll over into the next day
        while self.time_of_day >= self.day_duration:
            self.time_of_day -= self.day_duration
            self.day += 1
            self._witching_hour_fired = False
            self._emit("new_day", self.day)

        return game_dt
