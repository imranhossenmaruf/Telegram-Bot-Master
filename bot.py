"""
Production-ready Telegram Bot
Stack: Python · Pyrogram · Motor (async MongoDB)
All logic lives in this single file.
"""

# ═══════════════════════════════════════════════════════════════════════════════
# IMPORTS
# ═══════════════════════════════════════════════════════════════════════════════
import asyncio
import logging
import random
import re
import string
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Optional

import motor.motor_asyncio
from pyrogram import Client, filters
from pyrogram.enums import ChatMemberStatus
from pyrogram.errors import (
    FloodWait,
    PeerIdInvalid,
    UserNotParticipant,
    UserIsBlocked,
    ChatAdminRequired,
)
from pyrogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

import config

# ═══════════════════════════════════════════════════════════════════════════════
# LOGGING
# ═══════════════════════════════════════════════════════════════════════════════
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("TelegramBot")

# ═══════════════════════════════════════════════════════════════════════════════
# MULTI-LANGUAGE TEXTS
# ═══════════════════════════════════════════════════════════════════════════════
TEXTS = {
    "en": {
        "welcome": (
            "👋 Welcome, **{name}**!\n\n"
            "I'm your all-in-one bot. Earn points, watch videos, and unlock premium!\n\n"
            "Use the buttons below to get started."
        ),
        "already_member": "✅ You are already a member!",
        "must_join": "🔒 You must join the following channels to use the bot:",
        "join_done": "✅ All channels joined! You can now use the bot.",
        "daily_claimed": "✅ Daily bonus claimed! +{pts} point(s). Streak: {streak} days 🔥",
        "daily_already": "⏳ You already claimed today's bonus. Come back tomorrow!",
        "spin_result_points": "🎰 You won **{pts}** point(s)!",
        "spin_result_premium": "🎰 WOW! You won **{days}** day(s) of Premium! 🎉",
        "spin_cooldown": "⏳ Spin again in {mins} minutes.",
        "no_points": "❌ You don't have enough points.",
        "premium_activated": "🎉 Premium activated! Expires: {expiry}",
        "already_premium": "💎 You are already Premium until {expiry}.",
        "premium_expired": "💔 Your premium has expired.",
        "referral_credited": "🎉 You earned 1 point for referring {name}!",
        "self_referral": "❌ You cannot refer yourself.",
        "points_earned": "+{pts} point(s) earned from referral reward!",
        "task_complete": "✅ Task completed! +{pts} point(s).",
        "task_already": "⚠️ You already completed this task.",
        "task_not_found": "❌ Task not found.",
        "task_verify_fail": "❌ Please join the channel first.",
        "video_cooldown": "⏳ Please wait {sec} seconds before requesting another video.",
        "video_not_found": "❌ Video not found.",
        "video_premium_only": "💎 This video is for Premium members only.",
        "banned": "🚫 You are banned from using this bot.",
        "coupon_valid": "✅ Coupon redeemed! +{days} day(s) of premium.",
        "coupon_invalid": "❌ Invalid or expired coupon.",
        "broadcast_done": "📢 Broadcast complete. ✅ {ok} sent | ❌ {fail} failed.",
        "stats_text": (
            "📊 **Bot Statistics**\n\n"
            "👥 Total users: {users}\n"
            "💎 Premium users: {premium}\n"
            "📋 Total tasks: {tasks}\n"
            "🎬 Total videos: {videos}\n"
        ),
        "my_status": (
            "👤 **Your Profile**\n\n"
            "🆔 ID: `{user_id}`\n"
            "💰 Points: {points}\n"
            "👥 Referrals: {referrals}\n"
            "💎 Premium: {premium_status}\n"
            "🔥 Streak: {streak} days\n"
            "🔗 Referral link: `{ref_link}`\n\n"
            "Progress to next reward: {progress}"
        ),
        "choose_language": "🌍 Choose your language:",
        "language_set": "✅ Language set to English!",
        "buy_info": (
            "💎 **Buy Premium**\n\n"
            "💳 Payment methods:\n"
            "• bKash / Nagad: Send to **01700000000**\n"
            "• Crypto: Ask admin for wallet\n"
            "• Manual: Contact @admin\n\n"
            "After payment, send proof to an admin for activation."
        ),
        "invite_earn": (
            "🎁 **Invite & Earn**\n\n"
            "Share your referral link and earn points!\n"
            "• 3 refs → 1 day premium\n"
            "• 10 refs → 5 days premium\n"
            "• 25 refs → 15 days premium\n\n"
            "Your link: `{ref_link}`"
        ),
    },
    "bn": {
        "welcome": (
            "👋 স্বাগতম, **{name}**!\n\n"
            "আমি আপনার অল-ইন-ওয়ান বট। পয়েন্ট অর্জন করুন, ভিডিও দেখুন এবং প্রিমিয়াম আনলক করুন!\n\n"
            "শুরু করতে নিচের বোতামগুলো ব্যবহার করুন।"
        ),
        "already_member": "✅ আপনি ইতিমধ্যে সদস্য!",
        "must_join": "🔒 বট ব্যবহার করতে নিচের চ্যানেলগুলোতে যোগ দিন:",
        "join_done": "✅ সব চ্যানেলে যোগ দেওয়া হয়েছে! এখন বট ব্যবহার করুন।",
        "daily_claimed": "✅ দৈনিক বোনাস পেয়েছেন! +{pts} পয়েন্ট। স্ট্রিক: {streak} দিন 🔥",
        "daily_already": "⏳ আজকের বোনাস ইতিমধ্যে নিয়েছেন। আগামীকাল আসুন!",
        "spin_result_points": "🎰 আপনি **{pts}** পয়েন্ট জিতেছেন!",
        "spin_result_premium": "🎰 অবিশ্বাস্য! আপনি **{days}** দিনের প্রিমিয়াম জিতেছেন! 🎉",
        "spin_cooldown": "⏳ {mins} মিনিট পরে আবার স্পিন করুন।",
        "no_points": "❌ আপনার কাছে পর্যাপ্ত পয়েন্ট নেই।",
        "premium_activated": "🎉 প্রিমিয়াম সক্রিয়! মেয়াদ: {expiry}",
        "already_premium": "💎 আপনি ইতিমধ্যে প্রিমিয়াম। মেয়াদ: {expiry}",
        "premium_expired": "💔 আপনার প্রিমিয়াম মেয়াদ শেষ।",
        "referral_credited": "🎉 {name} কে রেফার করে ১ পয়েন্ট পেয়েছেন!",
        "self_referral": "❌ নিজেকে রেফার করা যাবে না।",
        "points_earned": "রেফারেল পুরস্কার থেকে +{pts} পয়েন্ট পেয়েছেন!",
        "task_complete": "✅ টাস্ক সম্পন্ন! +{pts} পয়েন্ট।",
        "task_already": "⚠️ আপনি ইতিমধ্যে এই টাস্কটি সম্পন্ন করেছেন।",
        "task_not_found": "❌ টাস্ক পাওয়া যায়নি।",
        "task_verify_fail": "❌ আগে চ্যানেলে যোগ দিন।",
        "video_cooldown": "⏳ আরেকটি ভিডিওর জন্য {sec} সেকেন্ড অপেক্ষা করুন।",
        "video_not_found": "❌ ভিডিও পাওয়া যায়নি।",
        "video_premium_only": "💎 এই ভিডিওটি শুধু প্রিমিয়াম সদস্যদের জন্য।",
        "banned": "🚫 আপনাকে এই বট থেকে নিষিদ্ধ করা হয়েছে।",
        "coupon_valid": "✅ কুপন রিডিম হয়েছে! +{days} দিনের প্রিমিয়াম।",
        "coupon_invalid": "❌ অবৈধ বা মেয়াদোত্তীর্ণ কুপন।",
        "broadcast_done": "📢 ব্রডকাস্ট সম্পন্ন। ✅ {ok} পাঠানো | ❌ {fail} ব্যর্থ।",
        "stats_text": (
            "📊 **বট পরিসংখ্যান**\n\n"
            "👥 মোট ব্যবহারকারী: {users}\n"
            "💎 প্রিমিয়াম ব্যবহারকারী: {premium}\n"
            "📋 মোট টাস্ক: {tasks}\n"
            "🎬 মোট ভিডিও: {videos}\n"
        ),
        "my_status": (
            "👤 **আপনার প্রোফাইল**\n\n"
            "🆔 আইডি: `{user_id}`\n"
            "💰 পয়েন্ট: {points}\n"
            "👥 রেফারেল: {referrals}\n"
            "💎 প্রিমিয়াম: {premium_status}\n"
            "🔥 স্ট্রিক: {streak} দিন\n"
            "🔗 রেফারেল লিঙ্ক: `{ref_link}`\n\n"
            "পরবর্তী পুরস্কারের অগ্রগতি: {progress}"
        ),
        "choose_language": "🌍 ভাষা বেছে নিন:",
        "language_set": "✅ ভাষা বাংলায় সেট হয়েছে!",
        "buy_info": (
            "💎 **প্রিমিয়াম কিনুন**\n\n"
            "💳 পেমেন্ট পদ্ধতি:\n"
            "• bKash / Nagad: **01700000000** নম্বরে পাঠান\n"
            "• ক্রিপ্টো: ওয়ালেটের জন্য অ্যাডমিনকে জিজ্ঞেস করুন\n"
            "• ম্যানুয়াল: @admin-এ যোগাযোগ করুন\n\n"
            "পেমেন্টের পর প্রমাণ অ্যাডমিনকে পাঠান।"
        ),
        "invite_earn": (
            "🎁 **আমন্ত্রণ করুন ও আয় করুন**\n\n"
            "আপনার রেফারেল লিঙ্ক শেয়ার করুন এবং পয়েন্ট অর্জন করুন!\n"
            "• ৩ রেফ → ১ দিন প্রিমিয়াম\n"
            "• ১০ রেফ → ৫ দিন প্রিমিয়াম\n"
            "• ২৫ রেফ → ১৫ দিন প্রিমিয়াম\n\n"
            "আপনার লিঙ্ক: `{ref_link}`"
        ),
    },
}

# ═══════════════════════════════════════════════════════════════════════════════
# IN-MEMORY CACHE
# ═══════════════════════════════════════════════════════════════════════════════
user_cache: dict = {}           # user_id → user doc
rate_limit_store: dict = defaultdict(list)   # user_id → [timestamps]
video_cooldown_store: dict = {}  # user_id → timestamp
spin_cooldown_store: dict = {}   # user_id → timestamp

# ═══════════════════════════════════════════════════════════════════════════════
# MONGODB SETUP
# ═══════════════════════════════════════════════════════════════════════════════
_mongo_uri = config.MONGO_URI
if not (_mongo_uri.startswith("mongodb://") or _mongo_uri.startswith("mongodb+srv://")):
    logger.error(
        "MONGO_URI must start with 'mongodb://' or 'mongodb+srv://'. "
        "Example: mongodb+srv://user:pass@cluster0.xxxxx.mongodb.net/dbname"
    )
    raise SystemExit(1)

# Collections are initialised lazily after DB connection is verified in main()
mongo_client: motor.motor_asyncio.AsyncIOMotorClient = None  # type: ignore
db = None
users_col = None
tasks_col = None
videos_col = None
coupons_col = None
scheduled_col = None


def init_db():
    """Connect to MongoDB and bind collection globals."""
    global mongo_client, db, users_col, tasks_col, videos_col, coupons_col, scheduled_col
    mongo_client = motor.motor_asyncio.AsyncIOMotorClient(_mongo_uri, serverSelectionTimeoutMS=10000)
    db = mongo_client[config.DB_NAME]
    users_col = db["users"]
    tasks_col = db["tasks"]
    videos_col = db["videos"]
    coupons_col = db["coupons"]
    scheduled_col = db["scheduled_broadcasts"]

# ═══════════════════════════════════════════════════════════════════════════════
# PYROGRAM CLIENT
# ═══════════════════════════════════════════════════════════════════════════════
app = Client(
    "bot_session",
    api_id=config.API_ID,
    api_hash=config.API_HASH,
    bot_token=config.BOT_TOKEN,
)

# ═══════════════════════════════════════════════════════════════════════════════
# HELPERS — TEXT & KEYBOARD
# ═══════════════════════════════════════════════════════════════════════════════

def t(lang: str, key: str, **kwargs) -> str:
    """Fetch a translated string and format with kwargs."""
    lang = lang if lang in TEXTS else config.DEFAULT_LANGUAGE
    template = TEXTS[lang].get(key, TEXTS["en"].get(key, key))
    return template.format(**kwargs) if kwargs else template


def main_menu_keyboard(lang: str = "en") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📢 Update Channel", url=config.UPDATE_CHANNEL_URL),
            InlineKeyboardButton("👥 Community", url=config.COMMUNITY_URL),
        ],
        [
            InlineKeyboardButton("🎁 Invite & Earn", callback_data="invite_earn"),
            InlineKeyboardButton("👤 My Status", callback_data="my_status"),
        ],
        [
            InlineKeyboardButton("🎮 Tasks", callback_data="tasks_menu"),
            InlineKeyboardButton("🌍 Language", callback_data="language_menu"),
        ],
        [
            InlineKeyboardButton("💎 Buy Premium", callback_data="buy_premium"),
        ],
    ])


def force_join_keyboard(channels: list) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(f"Join @{ch}", url=f"https://t.me/{ch}")]
        for ch in channels
    ]
    buttons.append([InlineKeyboardButton("✅ I've Joined", callback_data="check_join")])
    return InlineKeyboardMarkup(buttons)


def progress_bar(current: int, target: int, length: int = 10) -> str:
    filled = int((current / target) * length) if target else 0
    return "▓" * filled + "░" * (length - filled) + f" {current}/{target}"


# ═══════════════════════════════════════════════════════════════════════════════
# HELPERS — DATABASE
# ═══════════════════════════════════════════════════════════════════════════════

async def get_user(user_id: int) -> dict:
    """Return cached user doc or fetch from DB, creating if absent."""
    if user_id in user_cache:
        return user_cache[user_id]
    user = await users_col.find_one({"user_id": user_id})
    if user:
        user_cache[user_id] = user
    return user


async def create_user(user_id: int, name: str, lang: str = "en",
                      referred_by: Optional[int] = None) -> dict:
    """Insert a new user document."""
    now = datetime.now(timezone.utc)
    doc = {
        "user_id": user_id,
        "name": name,
        "points": 0,
        "referrals": 0,
        "referred_by": referred_by,
        "is_premium": False,
        "premium_expiry": None,
        "completed_tasks": [],
        "language": lang,
        "joined_at": now,
        "last_daily": None,
        "streak": 0,
        "last_spin": None,
        "is_banned": False,
    }
    await users_col.insert_one(doc)
    user_cache[user_id] = doc
    return doc


async def update_user(user_id: int, update: dict):
    """Apply a MongoDB update dict and invalidate cache."""
    await users_col.update_one({"user_id": user_id}, update)
    user_cache.pop(user_id, None)


async def add_points(user_id: int, pts: int):
    await update_user(user_id, {"$inc": {"points": pts}})


async def is_premium(user: dict) -> bool:
    if not user.get("is_premium"):
        return False
    expiry = user.get("premium_expiry")
    if expiry and expiry < datetime.now(timezone.utc):
        await update_user(user["user_id"], {"$set": {"is_premium": False, "premium_expiry": None}})
        return False
    return True


async def activate_premium(user_id: int, days: int):
    now = datetime.now(timezone.utc)
    user = await get_user(user_id)
    current_expiry = user.get("premium_expiry")
    if current_expiry and current_expiry > now:
        new_expiry = current_expiry + timedelta(days=days)
    else:
        new_expiry = now + timedelta(days=days)
    await update_user(user_id, {
        "$set": {"is_premium": True, "premium_expiry": new_expiry}
    })
    return new_expiry


# ═══════════════════════════════════════════════════════════════════════════════
# HELPERS — FORCE JOIN CHECK
# ═══════════════════════════════════════════════════════════════════════════════

async def check_force_join(user_id: int) -> list:
    """Return list of channels the user has NOT joined."""
    missing = []
    for ch in config.FORCE_JOIN_CHANNELS:
        try:
            member = await app.get_chat_member(ch, user_id)
            if member.status in (
                ChatMemberStatus.BANNED,
                ChatMemberStatus.LEFT,
            ):
                missing.append(ch)
        except (UserNotParticipant, PeerIdInvalid):
            missing.append(ch)
        except Exception:
            pass
    return missing


# ═══════════════════════════════════════════════════════════════════════════════
# HELPERS — RATE LIMIT
# ═══════════════════════════════════════════════════════════════════════════════

def is_rate_limited(user_id: int) -> bool:
    now = time.time()
    window = config.RATE_LIMIT_WINDOW
    timestamps = rate_limit_store[user_id]
    # purge old
    rate_limit_store[user_id] = [t for t in timestamps if now - t < window]
    if len(rate_limit_store[user_id]) >= config.RATE_LIMIT_MAX:
        return True
    rate_limit_store[user_id].append(now)
    return False


# ═══════════════════════════════════════════════════════════════════════════════
# HELPERS — LOG CHANNEL
# ═══════════════════════════════════════════════════════════════════════════════

async def send_log(text: str):
    if not config.LOG_CHANNEL:
        return
    try:
        await app.send_message(config.LOG_CHANNEL, text)
    except Exception as e:
        logger.warning(f"Log channel send failed: {e}")


# ═══════════════════════════════════════════════════════════════════════════════
# DECORATORS / GUARDS
# ═══════════════════════════════════════════════════════════════════════════════

async def guard(message: Message) -> Optional[dict]:
    """
    Common guard: checks rate limit, ban, and force-join.
    Returns user doc on pass, or None (after replying) on fail.
    """
    uid = message.from_user.id
    if is_rate_limited(uid):
        return None
    user = await get_user(uid)
    if not user:
        return None  # caller should handle new-user creation
    lang = user.get("language", "en")
    if user.get("is_banned"):
        await message.reply(t(lang, "banned"))
        return None
    missing = await check_force_join(uid)
    if missing:
        await message.reply(
            t(lang, "must_join"),
            reply_markup=force_join_keyboard(missing),
        )
        return None
    return user


# ═══════════════════════════════════════════════════════════════════════════════
# REFERRAL REWARD CHECK
# ═══════════════════════════════════════════════════════════════════════════════

async def check_referral_rewards(referrer_id: int):
    """After incrementing referral count, check if user hit a reward milestone."""
    referrer = await get_user(referrer_id)
    if not referrer:
        return
    refs = referrer.get("referrals", 0)
    lang = referrer.get("language", "en")
    for threshold, days in sorted(config.REFERRAL_REWARDS.items()):
        if refs == threshold:
            expiry = await activate_premium(referrer_id, days)
            await app.send_message(
                referrer_id,
                t(lang, "premium_activated", expiry=expiry.strftime("%Y-%m-%d %H:%M UTC")),
            )
            break


# ═══════════════════════════════════════════════════════════════════════════════
# /start HANDLER
# ═══════════════════════════════════════════════════════════════════════════════

@app.on_message(filters.command("start") & filters.private)
async def start_handler(client: Client, message: Message):
    uid = message.from_user.id
    name = message.from_user.first_name or "User"
    args = message.text.split(maxsplit=1)
    param = args[1] if len(args) > 1 else ""

    # ── Deep link: video ──────────────────────────────────────────────────────
    if param.startswith("video_"):
        video_id = param[6:]
        user = await get_user(uid)
        if not user:
            user = await create_user(uid, name)
        lang = user.get("language", "en")
        if user.get("is_banned"):
            return await message.reply(t(lang, "banned"))
        missing = await check_force_join(uid)
        if missing:
            return await message.reply(t(lang, "must_join"), reply_markup=force_join_keyboard(missing))
        await send_video_by_id(message, user, video_id)
        return

    # ── Deep link: task ───────────────────────────────────────────────────────
    if param.startswith("task_"):
        task_id = param[5:]
        user = await get_user(uid)
        if not user:
            user = await create_user(uid, name)
        await complete_task_flow(message, user, task_id)
        return

    # ── New user / referral ───────────────────────────────────────────────────
    existing = await get_user(uid)
    is_new = existing is None
    referred_by: Optional[int] = None

    if is_new and param and param.isdigit():
        ref_id = int(param)
        if ref_id != uid:
            referred_by = ref_id

    if is_new:
        tg_lang = message.from_user.language_code or "en"
        lang = "bn" if tg_lang.startswith("bn") else "en"
        user = await create_user(uid, name, lang=lang, referred_by=referred_by)
        await send_log(f"👤 New user: [{name}](tg://user?id={uid}) | ID: `{uid}`")

        if referred_by:
            referrer = await get_user(referred_by)
            if referrer:
                rlang = referrer.get("language", "en")
                await update_user(referred_by, {"$inc": {"referrals": 1, "points": 1}})
                await app.send_message(
                    referred_by,
                    t(rlang, "referral_credited", name=name),
                )
                await check_referral_rewards(referred_by)
                await send_log(f"🔗 Referral: [{name}](tg://user?id={uid}) referred by `{referred_by}`")
    else:
        user = existing

    lang = user.get("language", "en")
    if user.get("is_banned"):
        return await message.reply(t(lang, "banned"))

    missing = await check_force_join(uid)
    if missing:
        return await message.reply(t(lang, "must_join"), reply_markup=force_join_keyboard(missing))

    bot_username = (await client.get_me()).username
    ref_link = f"https://t.me/{bot_username}?start={uid}"

    await message.reply(
        t(lang, "welcome", name=name),
        reply_markup=main_menu_keyboard(lang),
    )


# ═══════════════════════════════════════════════════════════════════════════════
# /daily HANDLER
# ═══════════════════════════════════════════════════════════════════════════════

@app.on_message(filters.command("daily") & filters.private)
async def daily_handler(client: Client, message: Message):
    user = await guard(message)
    if not user:
        return
    uid = user["user_id"]
    lang = user.get("language", "en")
    now = datetime.now(timezone.utc)
    last = user.get("last_daily")

    if last:
        last = last.replace(tzinfo=timezone.utc) if last.tzinfo is None else last
        if (now - last).total_seconds() < 86400:
            return await message.reply(t(lang, "daily_already"))

    streak = user.get("streak", 0)
    if last and (now - last).days <= 1:
        streak += 1
    else:
        streak = 1

    pts = config.DAILY_BASE_POINTS
    if streak >= config.STREAK_BONUS_THRESHOLD:
        pts += config.STREAK_BONUS_POINTS

    await update_user(uid, {
        "$set": {"last_daily": now, "streak": streak},
        "$inc": {"points": pts},
    })
    await message.reply(t(lang, "daily_claimed", pts=pts, streak=streak))


# ═══════════════════════════════════════════════════════════════════════════════
# /spin HANDLER
# ═══════════════════════════════════════════════════════════════════════════════

@app.on_message(filters.command("spin") & filters.private)
async def spin_handler(client: Client, message: Message):
    user = await guard(message)
    if not user:
        return
    uid = user["user_id"]
    lang = user.get("language", "en")
    now = time.time()

    last_spin = spin_cooldown_store.get(uid, 0)
    remaining = int(config.SPIN_COOLDOWN - (now - last_spin))
    if remaining > 0:
        mins = remaining // 60
        return await message.reply(t(lang, "spin_cooldown", mins=mins))

    spin_cooldown_store[uid] = now

    weights = [r[0] for r in config.SPIN_REWARDS]
    chosen = random.choices(config.SPIN_REWARDS, weights=weights, k=1)[0]
    _, reward_type, value = chosen

    if reward_type == "points":
        await add_points(uid, value)
        await message.reply(t(lang, "spin_result_points", pts=value))
    else:
        expiry = await activate_premium(uid, value)
        await message.reply(t(lang, "spin_result_premium", days=value))
        await send_log(f"🎰 Spin premium: user `{uid}` won {value} day(s)")


# ═══════════════════════════════════════════════════════════════════════════════
# /tasks HANDLER
# ═══════════════════════════════════════════════════════════════════════════════

@app.on_message(filters.command("tasks") & filters.private)
async def tasks_handler(client: Client, message: Message):
    user = await guard(message)
    if not user:
        return
    lang = user.get("language", "en")
    completed = user.get("completed_tasks", [])
    all_tasks = await tasks_col.find({}).to_list(None)

    if not all_tasks:
        return await message.reply("📋 No tasks available right now.")

    text = "🎮 **Available Tasks**\n\n"
    buttons = []
    for task in all_tasks:
        tid = task["task_id"]
        done = "✅" if tid in completed else "🔘"
        reward = task.get("reward", 1)
        text += f"{done} `{tid}` — {task.get('type','').upper()}: {task.get('value','')} (+{reward} pt)\n"
        if tid not in completed:
            buttons.append([InlineKeyboardButton(
                f"Complete: {tid}",
                callback_data=f"dotask_{tid}",
            )])

    await message.reply(text, reply_markup=InlineKeyboardMarkup(buttons) if buttons else None)


async def complete_task_flow(message: Message, user: dict, task_id: str):
    uid = user["user_id"]
    lang = user.get("language", "en")
    completed = user.get("completed_tasks", [])

    if task_id in completed:
        return await message.reply(t(lang, "task_already"))

    task = await tasks_col.find_one({"task_id": task_id})
    if not task:
        return await message.reply(t(lang, "task_not_found"))

    if task["type"] == "join":
        missing = await check_force_join(uid)
        channel = task.get("value", "")
        if channel and channel in missing:
            return await message.reply(
                t(lang, "task_verify_fail"),
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton(f"Join @{channel}", url=f"https://t.me/{channel}")],
                ]),
            )

    reward = task.get("reward", 1)
    await update_user(uid, {
        "$push": {"completed_tasks": task_id},
        "$inc": {"points": reward},
    })
    await message.reply(t(lang, "task_complete", pts=reward))


# ═══════════════════════════════════════════════════════════════════════════════
# /videos HANDLER
# ═══════════════════════════════════════════════════════════════════════════════

@app.on_message(filters.command("videos") & filters.private)
async def videos_handler(client: Client, message: Message):
    user = await guard(message)
    if not user:
        return
    lang = user.get("language", "en")
    uid = user["user_id"]
    premium = await is_premium(user)

    # Category buttons
    categories = await videos_col.distinct("category")
    if not categories:
        return await message.reply("🎬 No videos available.")
    buttons = [[InlineKeyboardButton(cat.capitalize(), callback_data=f"vcat_{cat}")] for cat in categories]
    await message.reply("🎬 **Choose a category:**", reply_markup=InlineKeyboardMarkup(buttons))


async def send_video_by_id(message: Message, user: dict, video_id: str):
    uid = user["user_id"]
    lang = user.get("language", "en")
    premium = await is_premium(user)

    now = time.time()
    last = video_cooldown_store.get(uid, 0)
    if not premium:
        remaining = int(config.FREE_VIDEO_COOLDOWN - (now - last))
        if remaining > 0:
            return await message.reply(t(lang, "video_cooldown", sec=remaining))

    video = await videos_col.find_one({"video_id": video_id})
    if not video:
        return await message.reply(t(lang, "video_not_found"))

    if video.get("is_premium") and not premium:
        return await message.reply(t(lang, "video_premium_only"))

    video_cooldown_store[uid] = now
    sent = await message.reply_video(
        video=video["file_id"],
        caption=f"🎬 {video.get('category', '').capitalize()}",
        has_spoiler=True,
    )
    # Schedule auto-delete
    asyncio.create_task(auto_delete_message(sent, config.VIDEO_AUTO_DELETE))


async def auto_delete_message(msg: Message, delay: int):
    await asyncio.sleep(delay)
    try:
        await msg.delete()
    except Exception:
        pass


@app.on_message(filters.command("search") & filters.private)
async def search_videos(client: Client, message: Message):
    user = await guard(message)
    if not user:
        return
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        return await message.reply("Usage: /search <keyword>")
    query = args[1]
    results = await videos_col.find(
        {"$or": [
            {"video_id": {"$regex": query, "$options": "i"}},
            {"category": {"$regex": query, "$options": "i"}},
        ]}
    ).limit(5).to_list(None)
    if not results:
        return await message.reply("❌ No results found.")
    buttons = [[InlineKeyboardButton(f"🎬 {v['video_id']} [{v['category']}]",
                                     callback_data=f"vplay_{v['video_id']}")] for v in results]
    await message.reply("🔍 Search results:", reply_markup=InlineKeyboardMarkup(buttons))


@app.on_message(filters.command("recent") & filters.private)
async def recent_videos(client: Client, message: Message):
    user = await guard(message)
    if not user:
        return
    results = await videos_col.find({}).sort("added_at", -1).limit(5).to_list(None)
    if not results:
        return await message.reply("❌ No videos yet.")
    buttons = [[InlineKeyboardButton(f"🎬 {v['video_id']} [{v['category']}]",
                                     callback_data=f"vplay_{v['video_id']}")] for v in results]
    await message.reply("🆕 **Recent Videos:**", reply_markup=InlineKeyboardMarkup(buttons))


@app.on_message(filters.command("trending") & filters.private)
async def trending_videos(client: Client, message: Message):
    user = await guard(message)
    if not user:
        return
    # Trending = most recently added (can be replaced with view-count logic)
    results = await videos_col.find({}).sort("added_at", -1).limit(5).to_list(None)
    if not results:
        return await message.reply("❌ No videos yet.")
    buttons = [[InlineKeyboardButton(f"🔥 {v['video_id']} [{v['category']}]",
                                     callback_data=f"vplay_{v['video_id']}")] for v in results]
    await message.reply("🔥 **Trending Videos:**", reply_markup=InlineKeyboardMarkup(buttons))


# ═══════════════════════════════════════════════════════════════════════════════
# /redeem COUPON HANDLER
# ═══════════════════════════════════════════════════════════════════════════════

@app.on_message(filters.command("redeem") & filters.private)
async def redeem_handler(client: Client, message: Message):
    user = await guard(message)
    if not user:
        return
    uid = user["user_id"]
    lang = user.get("language", "en")
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        return await message.reply("Usage: /redeem <CODE>")
    code = args[1].strip().upper()
    coupon = await coupons_col.find_one({"code": code, "used": False})
    if not coupon:
        return await message.reply(t(lang, "coupon_invalid"))
    days = coupon.get("days", 1)
    expiry = await activate_premium(uid, days)
    await coupons_col.update_one({"code": code}, {"$set": {"used": True, "used_by": uid}})
    await message.reply(t(lang, "coupon_valid", days=days))
    await send_log(f"🎟️ Coupon `{code}` redeemed by `{uid}` (+{days} days)")


# ═══════════════════════════════════════════════════════════════════════════════
# /buy HANDLER
# ═══════════════════════════════════════════════════════════════════════════════

@app.on_message(filters.command("buy") & filters.private)
async def buy_handler(client: Client, message: Message):
    user = await guard(message)
    if not user:
        return
    lang = user.get("language", "en")
    await message.reply(t(lang, "buy_info"))


# ═══════════════════════════════════════════════════════════════════════════════
# /language HANDLER
# ═══════════════════════════════════════════════════════════════════════════════

@app.on_message(filters.command("language") & filters.private)
async def language_handler(client: Client, message: Message):
    user = await guard(message)
    if not user:
        return
    lang = user.get("language", "en")
    await message.reply(
        t(lang, "choose_language"),
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
             InlineKeyboardButton("🇧🇩 বাংলা", callback_data="lang_bn")],
        ]),
    )


# ═══════════════════════════════════════════════════════════════════════════════
# ─────────────── ADMIN COMMANDS ───────────────────────────────────────────────
# ═══════════════════════════════════════════════════════════════════════════════

def admin_filter(_, __, message: Message):
    return message.from_user and message.from_user.id in config.ADMIN_IDS


admin_only = filters.create(admin_filter)


@app.on_message(filters.command("stats") & admin_only & filters.private)
async def admin_stats(client: Client, message: Message):
    total = await users_col.count_documents({})
    premium = await users_col.count_documents({"is_premium": True})
    task_count = await tasks_col.count_documents({})
    video_count = await videos_col.count_documents({})
    await message.reply(
        t("en", "stats_text", users=total, premium=premium, tasks=task_count, videos=video_count)
    )


@app.on_message(filters.command("analytics") & admin_only & filters.private)
async def admin_analytics(client: Client, message: Message):
    now = datetime.now(timezone.utc)
    day_ago = now - timedelta(days=1)
    week_ago = now - timedelta(days=7)
    new_today = await users_col.count_documents({"joined_at": {"$gte": day_ago}})
    new_week = await users_col.count_documents({"joined_at": {"$gte": week_ago}})
    active_today = await users_col.count_documents({"last_daily": {"$gte": day_ago}})
    await message.reply(
        f"📈 **Analytics**\n\n"
        f"New today: {new_today}\n"
        f"New this week: {new_week}\n"
        f"Active today: {active_today}\n"
    )


@app.on_message(filters.command("broadcast") & admin_only & filters.private)
async def admin_broadcast(client: Client, message: Message):
    if not message.reply_to_message:
        return await message.reply("Reply to a message to broadcast it.")
    all_users = await users_col.find({}, {"user_id": 1}).to_list(None)
    ok, fail = 0, 0
    for u in all_users:
        uid = u["user_id"]
        try:
            await message.reply_to_message.copy(uid)
            ok += 1
            await asyncio.sleep(0.05)
        except FloodWait as e:
            await asyncio.sleep(e.value + 1)
            try:
                await message.reply_to_message.copy(uid)
                ok += 1
            except Exception:
                fail += 1
        except (UserIsBlocked, PeerIdInvalid):
            fail += 1
        except Exception:
            fail += 1
    await message.reply(t("en", "broadcast_done", ok=ok, fail=fail))


@app.on_message(filters.command("ban") & admin_only & filters.private)
async def admin_ban(client: Client, message: Message):
    args = message.text.split()
    if len(args) < 2:
        return await message.reply("Usage: /ban <user_id>")
    try:
        target = int(args[1])
    except ValueError:
        return await message.reply("Invalid user ID.")
    await update_user(target, {"$set": {"is_banned": True}})
    await message.reply(f"✅ User `{target}` banned.")


@app.on_message(filters.command("unban") & admin_only & filters.private)
async def admin_unban(client: Client, message: Message):
    args = message.text.split()
    if len(args) < 2:
        return await message.reply("Usage: /unban <user_id>")
    try:
        target = int(args[1])
    except ValueError:
        return await message.reply("Invalid user ID.")
    await update_user(target, {"$set": {"is_banned": False}})
    await message.reply(f"✅ User `{target}` unbanned.")


@app.on_message(filters.command("addtask") & admin_only & filters.private)
async def admin_add_task(client: Client, message: Message):
    """Usage: /addtask <task_id> <type:join|link|custom> <value> [reward=1]"""
    parts = message.text.split(maxsplit=4)
    if len(parts) < 4:
        return await message.reply("Usage: /addtask <id> <type> <value> [reward]")
    _, tid, ttype, value = parts[:4]
    reward = int(parts[4]) if len(parts) == 5 else 1
    existing = await tasks_col.find_one({"task_id": tid})
    if existing:
        return await message.reply(f"❌ Task `{tid}` already exists.")
    await tasks_col.insert_one({
        "task_id": tid,
        "type": ttype,
        "value": value,
        "reward": reward,
    })
    await message.reply(f"✅ Task `{tid}` added.")


@app.on_message(filters.command("deltask") & admin_only & filters.private)
async def admin_del_task(client: Client, message: Message):
    parts = message.text.split()
    if len(parts) < 2:
        return await message.reply("Usage: /deltask <task_id>")
    tid = parts[1]
    await tasks_col.delete_one({"task_id": tid})
    await message.reply(f"✅ Task `{tid}` deleted.")


@app.on_message(filters.command("taskslist") & admin_only & filters.private)
async def admin_tasks_list(client: Client, message: Message):
    all_tasks = await tasks_col.find({}).to_list(None)
    if not all_tasks:
        return await message.reply("No tasks.")
    text = "📋 **All Tasks:**\n\n"
    for task in all_tasks:
        text += (f"• `{task['task_id']}` | {task['type']} | "
                 f"{task['value']} | +{task.get('reward',1)} pt\n")
    await message.reply(text)


@app.on_message(filters.command("addvideo") & admin_only & filters.private)
async def admin_add_video(client: Client, message: Message):
    """Reply to a video with /addvideo <video_id> <category> [premium=0]"""
    parts = message.text.split(maxsplit=3)
    if len(parts) < 3:
        return await message.reply("Usage: /addvideo <id> <category> [1=premium]")
    if not message.reply_to_message or not message.reply_to_message.video:
        return await message.reply("Reply to a video message.")
    vid_id = parts[1]
    category = parts[2]
    is_prem = bool(int(parts[3])) if len(parts) == 4 else False
    file_id = message.reply_to_message.video.file_id
    await videos_col.insert_one({
        "video_id": vid_id,
        "file_id": file_id,
        "category": category,
        "is_premium": is_prem,
        "added_at": datetime.now(timezone.utc),
    })
    await message.reply(f"✅ Video `{vid_id}` added to `{category}`.")


@app.on_message(filters.command("delvideo") & admin_only & filters.private)
async def admin_del_video(client: Client, message: Message):
    parts = message.text.split()
    if len(parts) < 2:
        return await message.reply("Usage: /delvideo <video_id>")
    await videos_col.delete_one({"video_id": parts[1]})
    await message.reply(f"✅ Video `{parts[1]}` deleted.")


@app.on_message(filters.command("setlog") & admin_only & filters.private)
async def admin_set_log(client: Client, message: Message):
    """Sets the current chat as log channel."""
    config.LOG_CHANNEL = message.chat.id
    await message.reply(f"✅ Log channel set to `{message.chat.id}`.")


@app.on_message(filters.command("setchannel") & admin_only & filters.private)
async def admin_set_channel(client: Client, message: Message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        return await message.reply("Usage: /setchannel <url>")
    config.UPDATE_CHANNEL_URL = parts[1].strip()
    await message.reply(f"✅ Update channel set to {config.UPDATE_CHANNEL_URL}")


@app.on_message(filters.command("setforcejoin") & admin_only & filters.private)
async def admin_set_force_join(client: Client, message: Message):
    """Usage: /setforcejoin channel1,channel2"""
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        return await message.reply("Usage: /setforcejoin channel1,channel2")
    channels = [x.strip().lstrip("@") for x in parts[1].split(",") if x.strip()]
    config.FORCE_JOIN_CHANNELS = channels
    await message.reply(f"✅ Force-join channels: {channels}")


@app.on_message(filters.command("addcoupon") & admin_only & filters.private)
async def admin_add_coupon(client: Client, message: Message):
    """Usage: /addcoupon <CODE> <days>"""
    parts = message.text.split()
    if len(parts) < 3:
        return await message.reply("Usage: /addcoupon <CODE> <days>")
    code = parts[1].upper()
    days = int(parts[2])
    await coupons_col.insert_one({"code": code, "days": days, "used": False})
    await message.reply(f"✅ Coupon `{code}` created (+{days} days).")


@app.on_message(filters.command("givepremium") & admin_only & filters.private)
async def admin_give_premium(client: Client, message: Message):
    """Usage: /givepremium <user_id> <days>"""
    parts = message.text.split()
    if len(parts) < 3:
        return await message.reply("Usage: /givepremium <user_id> <days>")
    target = int(parts[1])
    days = int(parts[2])
    expiry = await activate_premium(target, days)
    await message.reply(f"✅ Premium given to `{target}` until {expiry.strftime('%Y-%m-%d')}.")
    try:
        user = await get_user(target)
        lang = user.get("language", "en") if user else "en"
        await app.send_message(target, t(lang, "premium_activated", expiry=expiry.strftime("%Y-%m-%d %H:%M UTC")))
    except Exception:
        pass


# ═══════════════════════════════════════════════════════════════════════════════
# CALLBACK QUERY HANDLER
# ═══════════════════════════════════════════════════════════════════════════════

@app.on_callback_query()
async def callback_handler(client: Client, query: CallbackQuery):
    uid = query.from_user.id
    data = query.data

    user = await get_user(uid)
    if not user:
        user = await create_user(uid, query.from_user.first_name or "User")
    lang = user.get("language", "en")

    if user.get("is_banned"):
        return await query.answer(t(lang, "banned"), show_alert=True)

    # ── Language selection ─────────────────────────────────────────────────────
    if data.startswith("lang_"):
        new_lang = data[5:]
        if new_lang in config.SUPPORTED_LANGUAGES:
            await update_user(uid, {"$set": {"language": new_lang}})
            await query.answer(t(new_lang, "language_set"), show_alert=True)
            await query.message.edit_text(
                t(new_lang, "welcome", name=query.from_user.first_name or "User"),
                reply_markup=main_menu_keyboard(new_lang),
            )
        return

    # ── Language menu ──────────────────────────────────────────────────────────
    if data == "language_menu":
        await query.message.edit_text(
            t(lang, "choose_language"),
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
                 InlineKeyboardButton("🇧🇩 বাংলা", callback_data="lang_bn")],
                [InlineKeyboardButton("« Back", callback_data="back_main")],
            ]),
        )
        return

    # ── Check force join ───────────────────────────────────────────────────────
    if data == "check_join":
        missing = await check_force_join(uid)
        if missing:
            await query.answer("❌ You haven't joined all channels yet!", show_alert=True)
        else:
            await query.answer("✅ Verified!", show_alert=True)
            bot_username = (await client.get_me()).username
            ref_link = f"https://t.me/{bot_username}?start={uid}"
            await query.message.edit_text(
                t(lang, "welcome", name=query.from_user.first_name or "User"),
                reply_markup=main_menu_keyboard(lang),
            )
        return

    # ── My status ─────────────────────────────────────────────────────────────
    if data == "my_status":
        user = await get_user(uid)
        premium = await is_premium(user)
        bot_username = (await client.get_me()).username
        ref_link = f"https://t.me/{bot_username}?start={uid}"
        pts = user.get("points", 0)
        refs = user.get("referrals", 0)
        # Determine next reward threshold
        next_thresh = None
        for thresh in sorted(config.REFERRAL_REWARDS.keys()):
            if refs < thresh:
                next_thresh = thresh
                break
        if next_thresh:
            prog = progress_bar(refs, next_thresh)
        else:
            prog = "🏆 Max rewards unlocked!"
        if premium:
            expiry = user.get("premium_expiry")
            pstatus = f"✅ Until {expiry.strftime('%Y-%m-%d') if expiry else '?'}"
        else:
            pstatus = "❌ Not premium"
        await query.message.edit_text(
            t(lang, "my_status",
              user_id=uid,
              points=pts,
              referrals=refs,
              premium_status=pstatus,
              streak=user.get("streak", 0),
              ref_link=ref_link,
              progress=prog),
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("💎 Redeem Points", callback_data="redeem_points")],
                [InlineKeyboardButton("« Back", callback_data="back_main")],
            ]),
        )
        return

    # ── Redeem points for premium ──────────────────────────────────────────────
    if data == "redeem_points":
        user = await get_user(uid)
        pts = user.get("points", 0)
        buttons = []
        for days, cost in sorted(config.PREMIUM_COST_DAYS.items()):
            label = f"{days} day(s) — {cost} pts"
            if pts >= cost:
                buttons.append([InlineKeyboardButton(label, callback_data=f"buyprem_{days}")])
            else:
                buttons.append([InlineKeyboardButton(f"❌ {label}", callback_data="noop")])
        buttons.append([InlineKeyboardButton("« Back", callback_data="my_status")])
        await query.message.edit_text(
            f"💰 Your points: **{pts}**\n\nSelect premium duration:",
            reply_markup=InlineKeyboardMarkup(buttons),
        )
        return

    if data.startswith("buyprem_"):
        days = int(data[8:])
        cost = config.PREMIUM_COST_DAYS.get(days)
        if cost is None:
            return await query.answer("Invalid option.", show_alert=True)
        user = await get_user(uid)
        if user.get("points", 0) < cost:
            return await query.answer(t(lang, "no_points"), show_alert=True)
        await update_user(uid, {"$inc": {"points": -cost}})
        expiry = await activate_premium(uid, days)
        await query.answer(t(lang, "premium_activated", expiry=expiry.strftime("%Y-%m-%d")), show_alert=True)
        await send_log(f"💎 Premium purchased: user `{uid}` — {days} days via points")
        await query.message.edit_text(
            t(lang, "premium_activated", expiry=expiry.strftime("%Y-%m-%d %H:%M UTC")),
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("« Back", callback_data="my_status")]]),
        )
        return

    # ── Invite & Earn ──────────────────────────────────────────────────────────
    if data == "invite_earn":
        bot_username = (await client.get_me()).username
        ref_link = f"https://t.me/{bot_username}?start={uid}"
        await query.message.edit_text(
            t(lang, "invite_earn", ref_link=ref_link),
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("« Back", callback_data="back_main")]]),
        )
        return

    # ── Buy premium ────────────────────────────────────────────────────────────
    if data == "buy_premium":
        await query.message.edit_text(
            t(lang, "buy_info"),
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("« Back", callback_data="back_main")]]),
        )
        return

    # ── Tasks menu ─────────────────────────────────────────────────────────────
    if data == "tasks_menu":
        completed = user.get("completed_tasks", [])
        all_tasks = await tasks_col.find({}).to_list(None)
        if not all_tasks:
            await query.answer("No tasks available.", show_alert=True)
            return
        text = "🎮 **Tasks**\n\n"
        buttons = []
        for task in all_tasks:
            tid = task["task_id"]
            done = "✅" if tid in completed else "🔘"
            text += f"{done} `{tid}` — +{task.get('reward',1)} pt\n"
            if tid not in completed:
                buttons.append([InlineKeyboardButton(f"Do: {tid}", callback_data=f"dotask_{tid}")])
        buttons.append([InlineKeyboardButton("« Back", callback_data="back_main")])
        await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup(buttons))
        return

    # ── Complete task ──────────────────────────────────────────────────────────
    if data.startswith("dotask_"):
        task_id = data[7:]
        await complete_task_flow(query.message, user, task_id)
        await query.answer()
        return

    # ── Video category ─────────────────────────────────────────────────────────
    if data.startswith("vcat_"):
        category = data[5:]
        videos = await videos_col.find({"category": category}).limit(10).to_list(None)
        if not videos:
            return await query.answer("No videos in this category.", show_alert=True)
        buttons = []
        for v in videos:
            prem = "💎 " if v.get("is_premium") else ""
            buttons.append([InlineKeyboardButton(f"{prem}🎬 {v['video_id']}", callback_data=f"vplay_{v['video_id']}")])
        buttons.append([InlineKeyboardButton("« Back", callback_data="back_main")])
        await query.message.edit_text(f"🎬 **{category.capitalize()} Videos:**", reply_markup=InlineKeyboardMarkup(buttons))
        return

    # ── Play video ─────────────────────────────────────────────────────────────
    if data.startswith("vplay_"):
        video_id = data[6:]
        await send_video_by_id(query.message, user, video_id)
        await query.answer()
        return

    # ── Back to main ───────────────────────────────────────────────────────────
    if data == "back_main":
        bot_username = (await client.get_me()).username
        await query.message.edit_text(
            t(lang, "welcome", name=query.from_user.first_name or "User"),
            reply_markup=main_menu_keyboard(lang),
        )
        return

    # ── No-op ──────────────────────────────────────────────────────────────────
    if data == "noop":
        await query.answer(t(lang, "no_points"), show_alert=True)
        return

    await query.answer()


# ═══════════════════════════════════════════════════════════════════════════════
# BACKGROUND TASKS
# ═══════════════════════════════════════════════════════════════════════════════

async def premium_expiry_checker():
    """Periodically expire premium for users whose time has passed."""
    while True:
        try:
            now = datetime.now(timezone.utc)
            expired = await users_col.find({
                "is_premium": True,
                "premium_expiry": {"$lt": now},
            }).to_list(None)
            for user in expired:
                uid = user["user_id"]
                await users_col.update_one(
                    {"user_id": uid},
                    {"$set": {"is_premium": False, "premium_expiry": None}},
                )
                user_cache.pop(uid, None)
                lang = user.get("language", "en")
                try:
                    await app.send_message(uid, t(lang, "premium_expired"))
                except Exception:
                    pass
                await send_log(f"💔 Premium expired for user `{uid}`")
        except Exception as e:
            logger.error(f"premium_expiry_checker error: {e}")
        await asyncio.sleep(3600)  # check every hour


async def scheduled_broadcast_runner():
    """Run any scheduled broadcasts whose time has arrived."""
    while True:
        try:
            now = datetime.now(timezone.utc)
            pending = await scheduled_col.find({
                "sent": False,
                "send_at": {"$lte": now},
            }).to_list(None)
            for sched in pending:
                all_users = await users_col.find({}, {"user_id": 1}).to_list(None)
                text = sched.get("text", "")
                ok, fail = 0, 0
                for u in all_users:
                    try:
                        await app.send_message(u["user_id"], text)
                        ok += 1
                        await asyncio.sleep(0.05)
                    except FloodWait as e:
                        await asyncio.sleep(e.value + 1)
                    except Exception:
                        fail += 1
                await scheduled_col.update_one(
                    {"_id": sched["_id"]},
                    {"$set": {"sent": True, "ok": ok, "fail": fail}},
                )
                await send_log(f"📅 Scheduled broadcast sent. ✅{ok} ❌{fail}")
        except Exception as e:
            logger.error(f"scheduled_broadcast_runner error: {e}")
        await asyncio.sleep(60)  # check every minute


# ═══════════════════════════════════════════════════════════════════════════════
# INDEXES
# ═══════════════════════════════════════════════════════════════════════════════

async def ensure_indexes():
    await users_col.create_index("user_id", unique=True)
    await tasks_col.create_index("task_id", unique=True)
    await videos_col.create_index("video_id", unique=True)
    await videos_col.create_index("category")
    await coupons_col.create_index("code", unique=True)
    logger.info("MongoDB indexes ensured.")


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN ENTRY
# ═══════════════════════════════════════════════════════════════════════════════

async def main():
    # Connect to MongoDB first
    init_db()
    try:
        await mongo_client.admin.command("ping")
        logger.info("MongoDB connected successfully.")
    except Exception as e:
        logger.error(f"MongoDB connection failed: {e}")
        logger.error(
            "Check your MONGO_URI. For Atlas clusters the full hostname is required, e.g.:\n"
            "  mongodb+srv://user:pass@cluster0.abc123.mongodb.net/?retryWrites=true&w=majority"
        )
        raise SystemExit(1)

    await ensure_indexes()
    # Launch background tasks
    asyncio.create_task(premium_expiry_checker())
    asyncio.create_task(scheduled_broadcast_runner())
    logger.info("Bot starting...")
    await app.start()
    me = await app.get_me()
    logger.info(f"Bot running as @{me.username}")
    await send_log(f"🤖 Bot started as @{me.username}")
    # Keep running
    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
