import os
from typing import List

# ── Telegram credentials ──────────────────────────────────────────────────────
BOT_TOKEN: str = os.environ.get("BOT_TOKEN", "")
API_ID: int = int(os.environ.get("API_ID", "0"))
API_HASH: str = os.environ.get("API_HASH", "")

# ── MongoDB ───────────────────────────────────────────────────────────────────
MONGO_URI: str = os.environ.get("MONGO_URI", "")
DB_NAME: str = os.environ.get("DB_NAME", "telegram_bot")

# ── Admin & channel config ────────────────────────────────────────────────────
# Comma-separated list of admin user IDs
_raw_admin = os.environ.get("ADMIN_IDS", "")
ADMIN_IDS: List[int] = [int(x.strip()) for x in _raw_admin.split(",") if x.strip()]

# Channel / community links
UPDATE_CHANNEL_URL: str = os.environ.get("UPDATE_CHANNEL_URL", "https://t.me/yourchannel")
COMMUNITY_URL: str = os.environ.get("COMMUNITY_URL", "https://t.me/yourcommunity")

# Channel username(s) that users MUST join (force-join).
# Comma-separated usernames WITHOUT @, e.g. "mychannel1,mychannel2"
_raw_force = os.environ.get("FORCE_JOIN_CHANNELS", "")
FORCE_JOIN_CHANNELS: List[str] = [x.strip() for x in _raw_force.split(",") if x.strip()]

# Log channel chat_id (numeric, e.g. -1001234567890)
LOG_CHANNEL: int = int(os.environ.get("LOG_CHANNEL", "0"))

# ── Referral reward thresholds ────────────────────────────────────────────────
REFERRAL_REWARDS = {
    3: 1,    # 3 points  → 1 day premium
    10: 5,   # 10 points → 5 days premium
    25: 15,  # 25 points → 15 days premium
}

# ── Point costs for premium purchase (manual redemption) ─────────────────────
PREMIUM_COST_DAYS = {
    1: 3,
    5: 10,
    15: 25,
}

# ── Daily bonus & streak ──────────────────────────────────────────────────────
DAILY_BASE_POINTS: int = 1
STREAK_BONUS_THRESHOLD: int = 7   # streak days before extra bonus kicks in
STREAK_BONUS_POINTS: int = 2      # extra points per day after threshold

# ── Cooldowns (seconds) ───────────────────────────────────────────────────────
FREE_VIDEO_COOLDOWN: int = 60     # seconds between video requests for free users
SPIN_COOLDOWN: int = 3600         # 1 hour spin cooldown

# ── Auto-delete video messages (seconds) ─────────────────────────────────────
VIDEO_AUTO_DELETE: int = 1200     # 20 minutes

# ── Rate-limiting ─────────────────────────────────────────────────────────────
RATE_LIMIT_WINDOW: int = 10       # seconds
RATE_LIMIT_MAX: int = 5           # max messages per window per user

# ── Spin reward table ─────────────────────────────────────────────────────────
# Each entry: (weight, reward_type, value)
# reward_type: "points" | "premium_days"
SPIN_REWARDS = [
    (50, "points", 1),
    (25, "points", 2),
    (15, "points", 3),
    (8,  "premium_days", 1),
    (2,  "premium_days", 3),
]

# ── Supported languages ───────────────────────────────────────────────────────
SUPPORTED_LANGUAGES = ["en", "bn"]
DEFAULT_LANGUAGE = "en"
