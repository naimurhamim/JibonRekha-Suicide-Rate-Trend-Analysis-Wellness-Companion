"""Locale-aware personalized insight generator.

Given a ScoringResult and the predicted wellness state, produces a short
warm-toned reflection paragraph in Bangla or English. Deterministic
template-based: no LLM, no network call.
"""
from __future__ import annotations

from .classifier import WellnessPrediction
from .i18n import Locale, t
from .scales import ScoringResult


# ---------------------------------------------------------------------------
# State-level lead-in lines
# ---------------------------------------------------------------------------
_STATE_OPENERS: dict[str, dict[str, str]] = {
    "Thriving": {
        "en": "You sound like you're in a really good place right now. The way you're answering shows steady mood, calm thoughts, and good energy.",
        "bn": "মনে হচ্ছে আপনি এখন বেশ ভালো জায়গায় আছেন। আপনার উত্তরগুলোতে স্থিতিশীল মন, শান্ত চিন্তা, এবং ভালো এনার্জির ছাপ আছে।",
    },
    "Coping Well": {
        "en": "Things look mostly okay. There are some small bumps, but you're handling them — a few simple habits can keep you on track.",
        "bn": "বেশিরভাগই ঠিকঠাক চলছে। কিছু ছোট-খাটো চাপ আছে, কিন্তু আপনি সেগুলো সামলাচ্ছেন — অল্প কিছু সহজ অভ্যাস আপনাকে আরও স্থির রাখতে পারে।",
    },
    "Feeling the Strain": {
        "en": "It looks like the last couple of weeks have been heavier than usual. Several signs — your mood, your worries, or your energy — are pointing in the same direction.",
        "bn": "মনে হচ্ছে গত কিছু সপ্তাহ আপনার জন্য একটু বেশিই ভারী যাচ্ছে। কয়েকটি সংকেত — আপনার মন, দুশ্চিন্তা, বা এনার্জি — একই দিকেই ইশারা করছে।",
    },
    "Needs Support": {
        "en": "What you've shared suggests you're going through a genuinely hard time right now. You don't have to carry this alone — please consider reaching out.",
        "bn": "আপনি যা শেয়ার করেছেন তা থেকে মনে হচ্ছে এখন আপনি সত্যিই কঠিন সময়ের মধ্যে আছেন। এটি একা বহন করতে হবে না — দয়া করে কারো সাথে কথা বলার কথা ভাবুন।",
    },
}


# ---------------------------------------------------------------------------
# Per-axis nudges (only mentioned if axis < 50 = lower wellness)
# ---------------------------------------------------------------------------
_AXIS_NUDGES: dict[str, dict[str, str]] = {
    "sleep": {
        "en": "Sleep stood out as a stress point — even a small wind-down routine before bed can help.",
        "bn": "ঘুমের ক্ষেত্রটা একটু চাপের জায়গা হয়ে উঠেছে — ঘুমানোর আগে অল্প সময়ের একটা শান্ত রুটিন কাজে দিতে পারে।",
    },
    "energy": {
        "en": "Your daily energy felt lower than usual. Short walks, sunlight, and small meals through the day often help bring it back.",
        "bn": "আপনার দৈনিক এনার্জি একটু কম মনে হচ্ছিল। ছোট হাঁটা, রোদ, এবং দিনে কয়েকবার অল্প খাওয়া অনেক সময় কাজে লাগে।",
    },
    "mood": {
        "en": "Your mood has been a bit dimmer than your usual self. Try noting one tiny thing that went well each day — it nudges the baseline up over time.",
        "bn": "আপনার মন স্বাভাবিকের চেয়ে একটু মলিন ছিল। প্রতিদিন ছোট্ট একটা ভালো ব্যাপার লিখে রাখার চেষ্টা করুন — সময়ের সাথে এটা মনের ভিত্তি ওপরের দিকে টানে।",
    },
    "anxiety": {
        "en": "Worry and tension showed up often. A 4-second-in / 6-second-out breath, even just a few rounds, calms the nervous system quickly.",
        "bn": "দুশ্চিন্তা ও টেনশন বেশ কয়েকবার সামনে এসেছে। ৪ সেকেন্ড নিঃশ্বাস নিয়ে, ৬ সেকেন্ডে ছাড়ুন — কয়েকবার করলেই শরীর একটু শান্ত হয়।",
    },
    "stress": {
        "en": "You're carrying a lot at once. Picking even one thing to drop or postpone this week can make the rest feel lighter.",
        "bn": "একসাথে অনেক কিছু সামলাচ্ছেন। এই সপ্তাহে একটা জিনিসও ছাড়তে বা পিছিয়ে দিতে পারলে বাকিটা হালকা লাগবে।",
    },
    "social": {
        "en": "Connection has been a little thin. A short, low-effort message to one person you trust can shift the whole day.",
        "bn": "মানুষজনের সাথে সংযোগ একটু পাতলা ছিল। বিশ্বস্ত একজনকে অল্প একটা মেসেজও পাঠালে দিনটা বদলে যেতে পারে।",
    },
}


# ---------------------------------------------------------------------------
# Closing line based on confidence / safety
# ---------------------------------------------------------------------------
_CLOSERS: dict[str, dict[str, str]] = {
    "uncertain": {
        "en": "Some answers were on the edge between states, so this snapshot is approximate. Take it as one signal among many.",
        "bn": "কিছু উত্তর দুই অবস্থার মাঝামাঝি ছিল, তাই এই ছবিটা আনুমানিক। অনেক সংকেতের একটা হিসেবে দেখুন।",
    },
    "low_confidence": {
        "en": "Because a few questions were skipped, this reflection is approximate.",
        "bn": "কয়েকটি প্রশ্ন এড়ানো হয়েছে, তাই এই প্রতিফলন আনুমানিক।",
    },
    "safety": {
        "en": "If you've had thoughts of harming yourself, please reach out to someone today. The helplines below are free and confidential.",
        "bn": "যদি নিজেকে কষ্ট দেওয়ার চিন্তা মনে এসে থাকে, দয়া করে আজই কারো সাথে কথা বলুন। নিচের হেল্পলাইনগুলো বিনামূল্যে এবং গোপনীয়।",
    },
}


def generate_insight(
    scoring: ScoringResult,
    prediction: WellnessPrediction,
    locale: Locale,
) -> str:
    """Build a 2-3 sentence personalized insight in the user's locale."""
    lines: list[str] = []

    opener = _STATE_OPENERS.get(prediction.state, _STATE_OPENERS["Coping Well"])
    lines.append(opener.get(locale, opener["en"]))

    # Pick up to 2 weakest axes (lowest values, only if below 60)
    weakest = sorted(scoring.axes.items(), key=lambda kv: kv[1])
    nudges_added = 0
    for axis, value in weakest:
        if value >= 60:
            break
        nudge = _AXIS_NUDGES.get(axis)
        if nudge:
            lines.append(nudge.get(locale, nudge["en"]))
            nudges_added += 1
        if nudges_added >= 2:
            break

    # Closers
    if scoring.safety_flag:
        c = _CLOSERS["safety"]
        lines.append(c.get(locale, c["en"]))
    elif scoring.low_confidence:
        c = _CLOSERS["low_confidence"]
        lines.append(c.get(locale, c["en"]))
    elif prediction.is_uncertain:
        c = _CLOSERS["uncertain"]
        lines.append(c.get(locale, c["en"]))

    return " ".join(lines)


__all__ = ["generate_insight"]
