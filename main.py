# main.py
import os
import sys

# Fix ALSA "cannot find card '0'" on Linux servers / Chromebooks without sound cards
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
from groq import Groq
from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, COLORS

GAME_TITLE = "Business Simulator 2026"

class BusinessSimulatorApp:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(GAME_TITLE)
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        # Reads directly from your GitHub Secret / environment variable
        api_key = os.environ.get("GROQ_API_KEY", "").strip()
        self.groq_client = Groq(api_key=api_key) if api_key else None
        self.game_state = None

        self.current_screen_name = "setup"
        self.active_screen = self._load_screen("setup")

    def _load_screen(self, screen_name: str):
        if screen_name == "setup":
            try:
                from ui.setup_screen import SetupScreen
                return SetupScreen(self)
            except ImportError:
                status = "GROQ CONNECTED" if self.groq_client else "GROQ_API_KEY NOT SET IN ENV"
                return PlaceholderScreen(self, f"{status} — Ready for ui/setup_screen.py")
        elif screen_name == "game":
            try:
                from ui.game_screen import GameScreen
                return GameScreen(self)
            except ImportError:
                return PlaceholderScreen(self, "EXECUTIVE HUB — Ready for ui/game_screen.py")

    def switch_screen(self, screen_name: str):
        self.current_screen_name = screen_name
        self.active_screen = self._load_screen(screen_name)

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.active_screen.handle_event(event)

            self.active_screen.update(dt)

            self.screen.fill(COLORS["bg_dark"])
            self.active_screen.draw(self.screen)
            pygame.display.flip()

        pygame.quit()
        sys.exit()

class PlaceholderScreen:
    """Fallback screen until ui/setup_screen.py and ui/game_screen.py are created."""
    def __init__(self, app: BusinessSimulatorApp, message: str):
        self.app = app
        self.message = message
        self.font_title = pygame.font.SysFont("couriernew", 32, bold=True)
        self.font_sub = pygame.font.SysFont("couriernew", 18)

    def handle_event(self, event):
        pass

    def update(self, dt: float):
        pass

    def draw(self, surface: pygame.Surface):
        color = COLORS["accent_green"] if self.app.groq_client else COLORS["accent_red"]
        t1 = self.font_title.render(GAME_TITLE, True, COLORS["accent_gold"])
        t2 = self.font_sub.render(self.message, True, color)
        surface.blit(t1, t1.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 25)))
        surface.blit(t2, t2.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 25)))

if __name__ == "__main__":
    app = BusinessSimulatorApp()
    app.run()
