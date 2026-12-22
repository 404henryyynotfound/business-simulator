# config.py

# Window & Display Settings
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
GAME_TITLE = "Business Simulator 2026"

# Currency & Starting Economy
CURRENCY_NAME = "Buckeroos"
CURRENCY_SYMBOL = "Ƀ"
STARTING_BUCKEROOS = 5000
SANDBOX_BUCKEROOS = 10_000_000

# IPO & Corporate Milestones
IPO_VALUATION_REQUIREMENT = 250_000
CAREER_WIN_VALUATION = 1_000_000
INITIAL_SHARES = 100_000

# Game Modes
GAME_MODES = ["Career", "Sandbox", "Endless"]

# Retro Pixel Palette (RGB)
COLORS = {
    "bg_dark": (18, 22, 33),
    "panel_bg": (28, 34, 48),
    "panel_border": (74, 86, 114),
    "accent_gold": (245, 197, 66),    # Buckeroos & highlights
    "accent_green": (72, 199, 116),   # Profit / positive stats
    "accent_red": (235, 87, 87),      # Loss / debt / alerts
    "accent_blue": (66, 153, 225),    # Buttons / active tabs
    "text_primary": (240, 244, 248),
    "text_muted": (148, 163, 184),
    "input_bg": (15, 18, 26),
    "input_active": (99, 179, 237),
}

# City Districts (Coffee Inc 2-style real estate & foot traffic)
DEFAULT_DISTRICTS = [
    {"id": "downtown", "name": "Downtown Financial", "base_rent": 1200, "foot_traffic": 95, "wealth": 90},
    {"id": "midtown", "name": "Midtown Plaza", "base_rent": 850, "foot_traffic": 80, "wealth": 75},
    {"id": "tech_park", "name": "Silicon Alley", "base_rent": 950, "foot_traffic": 70, "wealth": 88},
    {"id": "campus", "name": "University District", "base_rent": 500, "foot_traffic": 85, "wealth": 45},
    {"id": "suburbs", "name": "Oakwood Suburbs", "base_rent": 400, "foot_traffic": 55, "wealth": 65},
]

# Groq AI Model Settings (Key is passed in-memory from setup screen, never stored here)
GROQ_MODEL = "llama-3.3-70b-versatile"
