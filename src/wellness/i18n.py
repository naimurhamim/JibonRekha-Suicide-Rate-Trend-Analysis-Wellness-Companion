"""Bilingual translation registry for the wellness section.

All UI strings used by the wellness pages live here, keyed by string ID.
Locale falls back to English if a key is missing for the active locale.
"""
from __future__ import annotations

import logging
from typing import Literal

import streamlit as st

logger = logging.getLogger(__name__)

Locale = Literal["en", "bn"]
DEFAULT_LOCALE: Locale = "bn"


# ---------------------------------------------------------------------------
# Translation registry
# ---------------------------------------------------------------------------
TRANSLATIONS: dict[str, dict[str, str]] = {
    # ---------------- Sidebar / navigation ----------------
    "nav.wellness": {
        "en": "Wellness Check-In",
        "bn": "মানসিক যত্ন",
    },
    "nav.overview": {"en": "Overview", "bn": "ওভারভিউ"},
    "nav.trends": {"en": "Trend Analysis", "bn": "ট্রেন্ড বিশ্লেষণ"},
    "nav.forecast": {"en": "Forecasting", "bn": "পূর্বাভাস"},
    "nav.clustering": {"en": "Risk Clustering", "bn": "ঝুঁকি ক্লাস্টারিং"},
    "nav.classifier": {"en": "Risk Classifier", "bn": "ঝুঁকি শ্রেণিবিভাগ"},
    "sidebar.language": {"en": "Language", "bn": "ভাষা"},

    # ---------------- Landing ----------------
    "landing.title": {
        "en": "MonerKotha — Wellness Check-In",
        "bn": "মনের কথা — মানসিক যত্ন",
    },
    "landing.subtitle": {
        "en": "A 3-minute reflection on how you've been feeling.",
        "bn": "৩ মিনিটে নিজের মন কেমন আছে তার একটু খোঁজ।",
    },
    "landing.card_time": {"en": "~ 3 minutes", "bn": "~ ৩ মিনিট"},
    "landing.card_questions": {"en": "18 questions", "bn": "১৮টি প্রশ্ন"},
    "landing.card_private": {"en": "Stays on your device", "bn": "ডেটা আপনার ডিভাইসেই থাকবে"},
    "landing.intro": {
        "en": (
            "Take a quiet moment for yourself. Answer each question honestly — "
            "there are no right or wrong answers. Your responses stay in your "
            "browser session and are never sent anywhere."
        ),
        "bn": (
            "একটু শান্ত সময় বের করে নিজের জন্য বসুন। প্রতিটি প্রশ্নের উত্তর সততার সাথে দিন — "
            "ভুল বা সঠিক বলে কিছু নেই। আপনার উত্তরগুলো আপনার ব্রাউজার সেশনেই থাকবে, "
            "কোথাও পাঠানো হবে না।"
        ),
    },
    "landing.start": {"en": "Start Check-In", "bn": "শুরু করুন"},
    "landing.disclaimer_short": {
        "en": (
            "This is a wellness reflection tool, not a clinical diagnosis. "
            "If you're in crisis, please reach out — helpline: MD Naimur Rashid +880 1860 594639."
        ),
        "bn": (
            "এটি একটি মানসিক প্রতিফলন (reflection) টুল, কোনো ক্লিনিকাল ডায়াগনোসিস নয়। "
            "যদি আপনি কঠিন সময়ের মধ্যে থাকেন, কাউকে জানান — হেল্পলাইন: এমডি নাইমুর রশিদ +৮৮০ ১৮৬০ ৫৯৪৬৩৯।"
        ),
    },
    "landing.recent_warning": {
        "en": "Your last check-in was {days} day(s) ago. We usually recommend waiting at least 7 days between check-ins for clearer trends.",
        "bn": "আপনার সর্বশেষ চেক-ইন ছিল {days} দিন আগে। ট্রেন্ড পরিষ্কার বুঝতে চাইলে অন্তত ৭ দিন বিরতি দেওয়াই ভালো।",
    },

    # ---------------- Quiz UI ----------------
    "quiz.progress": {
        "en": "Question {current} of {total}",
        "bn": "প্রশ্ন {current} / {total}",
    },
    "quiz.skip": {"en": "Skip this question", "bn": "এই প্রশ্ন এড়িয়ে যান"},
    "quiz.next": {"en": "Next", "bn": "পরবর্তী"},
    "quiz.previous": {"en": "Previous", "bn": "পূর্ববর্তী"},
    "quiz.submit": {"en": "See my results", "bn": "ফলাফল দেখুন"},
    "quiz.choose_option": {
        "en": "Please choose an option (or skip).",
        "bn": "একটি অপশন নির্বাচন করুন (অথবা এড়িয়ে যান)।",
    },
    "quiz.lang_for_this": {"en": "Language", "bn": "ভাষা"},
    "quiz.gentle_note_q18": {
        "en": "The next question is a sensitive one. Take your time.",
        "bn": "পরের প্রশ্নটি একটু সংবেদনশীল। ধীরে-সুস্থে উত্তর দিন।",
    },
    "quiz.exit": {"en": "Exit quiz", "bn": "কুইজ থেকে বের হন"},
    "quiz.resume_notice": {
        "en": "You have a check-in in progress. Resuming from question {current}.",
        "bn": "একটি চেক-ইন এখনো চলছে। প্রশ্ন {current} থেকে আবার শুরু করছি।",
    },

    # ---------------- Results ----------------
    "results.title": {"en": "Your Wellness Snapshot", "bn": "আপনার মানসিক ছবি"},
    "results.score_label": {"en": "Wellness score", "bn": "মানসিক স্কোর"},
    "results.state_label": {"en": "Wellness state", "bn": "অবস্থা"},
    "results.confidence_low": {
        "en": "Uncertain — closest to {state}",
        "bn": "নিশ্চিত নয় — {state}-এর কাছাকাছি",
    },
    "results.low_confidence_flag": {
        "en": "Some answers were skipped, so this result is approximate.",
        "bn": "কিছু প্রশ্ন এড়ানো হয়েছে, তাই এই ফলাফল আনুমানিক।",
    },
    "results.radar_title": {"en": "Six wellness areas", "bn": "ছয়টি ক্ষেত্র"},
    "results.proba_title": {"en": "How close to each state", "bn": "প্রতিটি অবস্থার সম্ভাবনা"},
    "results.scales_title": {"en": "Clinical scale breakdown", "bn": "ক্লিনিকাল স্কেল বিশ্লেষণ"},
    "results.insights_title": {"en": "A reflection for you", "bn": "আপনার জন্য একটু ভাবনা"},
    "results.disclosure_title": {
        "en": "About this check-in",
        "bn": "এই চেক-ইন সম্পর্কে",
    },
    "results.disclosure_body": {
        "en": (
            "The 18 questions you just answered map to four clinically-validated "
            "mental-health screening scales: **PHQ-9** (depression), **GAD-7** (anxiety), "
            "**PSS-4** (perceived stress), and **WHO-5** (wellbeing). This tool is NOT a "
            "clinical diagnosis. If anything you read here resonates strongly, "
            "please consider reaching out to a mental-health professional."
        ),
        "bn": (
            "আপনি যে ১৮টি প্রশ্নের উত্তর দিয়েছেন সেগুলো চারটি ক্লিনিকালি-বৈধ মানসিক স্বাস্থ্য "
            "স্ক্রিনিং স্কেলের সাথে মিলে যায়: **PHQ-9** (বিষণ্নতা), **GAD-7** (উদ্বেগ), "
            "**PSS-4** (মানসিক চাপ), এবং **WHO-5** (সুস্থতা)। এটি কোনো ক্লিনিকাল ডায়াগনোসিস "
            "নয়। যদি কিছু পড়ে মনে হয় ভেতরে ভেতরে মিলে যাচ্ছে, একজন মানসিক স্বাস্থ্য "
            "বিশেষজ্ঞের সাথে কথা বলার কথা বিবেচনা করতে পারেন।"
        ),
    },
    "results.download": {
        "en": "Download my results (CSV)",
        "bn": "আমার ফলাফল ডাউনলোড করুন (CSV)",
    },
    "results.retake": {"en": "Take another check-in", "bn": "আবার চেক-ইন করুন"},

    # ---------------- History ----------------
    "history.title": {"en": "My check-in history", "bn": "আমার চেক-ইন ইতিহাস"},
    "history.chart_title": {
        "en": "Wellness score over time",
        "bn": "সময়ের সাথে মানসিক স্কোর",
    },
    "history.download": {
        "en": "Download history (CSV)",
        "bn": "ইতিহাস ডাউনলোড (CSV)",
    },
    "history.upload_label": {
        "en": "Upload previous history CSV to merge",
        "bn": "আগের ইতিহাস CSV আপলোড করে যোগ করুন",
    },
    "history.upload_success": {
        "en": "Merged {n} previous check-in(s) into your history.",
        "bn": "{n}টি আগের চেক-ইন আপনার ইতিহাসে যোগ করা হলো।",
    },
    "history.empty": {
        "en": "Complete one more check-in to see your trend.",
        "bn": "আরেকটি চেক-ইন সম্পূর্ণ করলে ট্রেন্ড দেখাতে পারব।",
    },

    # ---------------- Crisis ----------------
    "crisis.title": {
        "en": "We're glad you're here.",
        "bn": "আপনি এখানে আছেন বলে আমরা ভরসা পাচ্ছি।",
    },
    "crisis.body": {
        "en": (
            "Some of what you shared suggests you might be going through a really hard time. "
            "Please consider reaching out — you don't have to do this alone."
        ),
        "bn": (
            "আপনার দেওয়া কিছু উত্তর থেকে মনে হচ্ছে আপনি হয়তো খুব কঠিন সময় পার করছেন। "
            "একা থাকতে হবে না — কাউকে জানান।"
        ),
    },
    "crisis.helpline_kaanpeteroi": {
        "en": "MD Naimur Rashid (Bangladesh): +880 1860 594639",
        "bn": "এমডি নাইমুর রশিদ (বাংলাদেশ): +৮৮০ ১৮৬০ ৫৯৪৬৩৯",
    },
    "crisis.helpline_shuni": {
        # Kept as alias for backward compatibility; not rendered separately.
        "en": "MD Naimur Rashid (Bangladesh): +880 1860 594639",
        "bn": "এমডি নাইমুর রশিদ (বাংলাদেশ): +৮৮০ ১৮৬০ ৫৯৪৬৩৯",
    },
    "credit.built_by": {
        "en": "Built by MD Naimur Rashid",
        "bn": "নির্মাতা — এমডি নাইমুর রশিদ",
    },
    "credit.contact": {
        "en": "Contact: +880 1860 594639",
        "bn": "যোগাযোগ: +৮৮০ ১৮৬০ ৫৯৪৬৩৯",
    },
    "crisis.encourage": {
        "en": "Talking to a trusted friend, family member, or professional can really help.",
        "bn": "বিশ্বস্ত বন্ধু, পরিবারের কেউ, বা একজন পেশাদারের সাথে কথা বললে অনেকটা হালকা লাগতে পারে।",
    },
    "crisis.acknowledge": {
        "en": "I've seen this — continue check-in",
        "bn": "দেখেছি — চেক-ইন চালিয়ে যান",
    },

    # ---------------- Wellness states ----------------
    "state.thriving": {"en": "Thriving", "bn": "ভালো আছেন"},
    "state.coping_well": {"en": "Coping Well", "bn": "সামলাচ্ছেন"},
    "state.feeling_strain": {"en": "Feeling the Strain", "bn": "চাপ অনুভব করছেন"},
    "state.needs_support": {"en": "Needs Support", "bn": "একটু সহায়তা দরকার"},

    # ---------------- Scale band labels ----------------
    "band.minimal": {"en": "Minimal", "bn": "সামান্য"},
    "band.mild": {"en": "Mild", "bn": "হালকা"},
    "band.moderate": {"en": "Moderate", "bn": "মাঝারি"},
    "band.mod_severe": {"en": "Moderately Severe", "bn": "মাঝারি-তীব্র"},
    "band.severe": {"en": "Severe", "bn": "তীব্র"},
    "band.low_wellbeing": {"en": "Low wellbeing", "bn": "সুস্থতা কম"},
    "band.good_wellbeing": {"en": "Good wellbeing", "bn": "সুস্থতা ভালো"},
    "band.high_stress": {"en": "High stress", "bn": "উচ্চ চাপ"},
    "band.moderate_stress": {"en": "Moderate stress", "bn": "মাঝারি চাপ"},
    "band.low_stress": {"en": "Low stress", "bn": "কম চাপ"},

    # ---------------- Scale labels ----------------
    "scale.phq9": {"en": "PHQ-9 (Depression)", "bn": "PHQ-9 (বিষণ্নতা)"},
    "scale.gad7": {"en": "GAD-7 (Anxiety)", "bn": "GAD-7 (উদ্বেগ)"},
    "scale.pss4": {"en": "PSS-4 (Stress)", "bn": "PSS-4 (চাপ)"},
    "scale.who5": {"en": "WHO-5 (Wellbeing)", "bn": "WHO-5 (সুস্থতা)"},

    # ---------------- Radar axes ----------------
    "axis.mood": {"en": "Mood", "bn": "মন"},
    "axis.anxiety": {"en": "Anxiety", "bn": "উদ্বেগ"},
    "axis.stress": {"en": "Stress", "bn": "চাপ"},
    "axis.sleep": {"en": "Sleep", "bn": "ঘুম"},
    "axis.social": {"en": "Social", "bn": "সামাজিক"},
    "axis.energy": {"en": "Energy", "bn": "প্রাণশক্তি"},
}


# ---------------------------------------------------------------------------
# Public helpers
# ---------------------------------------------------------------------------
def get_locale() -> Locale:
    """Return the active app-level locale from session state."""
    if "wellness_locale" not in st.session_state:
        st.session_state.wellness_locale = DEFAULT_LOCALE
    return st.session_state.wellness_locale  # type: ignore[return-value]


def set_locale(locale: Locale) -> None:
    st.session_state.wellness_locale = locale


def t(key: str, locale: Locale | None = None, **fmt) -> str:
    """Translate a key into the active (or specified) locale.

    Falls back to English if missing, then to the key itself.
    """
    loc = locale or get_locale()
    entry = TRANSLATIONS.get(key)
    if entry is None:
        logger.warning("Missing translation key: %s", key)
        return key

    text = entry.get(loc)
    if text is None:
        logger.warning("Missing %s translation for key %s; falling back to en", loc, key)
        text = entry.get("en", key)

    if fmt:
        try:
            text = text.format(**fmt)
        except (KeyError, IndexError) as exc:
            logger.warning("Format error for key %s: %s", key, exc)
    return text


__all__ = ["Locale", "DEFAULT_LOCALE", "TRANSLATIONS", "get_locale", "set_locale", "t"]
