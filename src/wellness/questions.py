"""18-question wellness quiz registry.

Each user-facing question is a "disguised" lifestyle item whose 4 Likert
options (scored 0-3) feed one or more clinical scale items. Bilingual text
(English + Bangla) lives alongside each question to keep a single
source of truth.

Scale item IDs:
    PHQ-9  Q1..Q9   (depression)
    GAD-7  Q1..Q7   (anxiety)
    PSS-4  Q1..Q4   (perceived stress; Q2 & Q3 are reverse-scored)
    WHO-5  Q1..Q5   (wellbeing; entire scale is positively-worded)

Scoring rules:
    - For positive-worded items (WHO-5, PSS-4 Q2/Q3, "cheerful" PHQ-9 Q2 mapping
      where applicable), the option order is reversed at scoring time. The
      `reverse` flag on each ScaleMap tells the scorer to use 3 - selected_value.
    - WHO-5 native scoring is 0-5 per item but we keep our 0-3 Likert and
      multiply at scale-summation time (see scales.py).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from .i18n import Locale

ScaleName = Literal["PHQ9", "GAD7", "PSS4", "WHO5"]


@dataclass(frozen=True)
class ScaleMap:
    """Maps a question's answer onto a specific scale item."""
    scale: ScaleName
    item: int               # 1-indexed item number within the scale
    reverse: bool = False   # if True, score = 3 - selected_value


@dataclass(frozen=True)
class Option:
    """One Likert option. `value` is always 0..3."""
    value: int
    text_en: str
    text_bn: str

    def text(self, locale: Locale) -> str:
        return self.text_en if locale == "en" else self.text_bn


@dataclass(frozen=True)
class Question:
    """A single disguised wellness question."""
    id: int
    text_en: str
    text_bn: str
    options: tuple[Option, ...]
    maps: tuple[ScaleMap, ...]          # one or more clinical mappings
    is_safety_item: bool = False        # PHQ-9 Q9 — direct, not disguised
    axes: tuple[str, ...] = field(default_factory=tuple)  # radar axes touched

    def text(self, locale: Locale) -> str:
        return self.text_en if locale == "en" else self.text_bn


# ---------------------------------------------------------------------------
# Standard 4-point Likert option sets used across most questions
# ---------------------------------------------------------------------------
# "Frequency" set — used for PHQ-9 / GAD-7 style items (0=never ... 3=nearly every day)
FREQ_OPTIONS: tuple[Option, ...] = (
    Option(0, "Almost never", "প্রায় কখনোই না"),
    Option(1, "A few days", "কিছু দিন"),
    Option(2, "More than half the days", "অর্ধেকের বেশি দিন"),
    Option(3, "Nearly every day", "প্রায় প্রতিদিন"),
)

# Reversed wording for positive items — visually identical scale, but the
# user reads it the same way. Reverse-scoring happens in scoring code.
FREQ_OPTIONS_POSITIVE: tuple[Option, ...] = (
    Option(0, "Almost never", "প্রায় কখনোই না"),
    Option(1, "Some of the time", "মাঝে মাঝে"),
    Option(2, "Most of the time", "বেশিরভাগ সময়"),
    Option(3, "All of the time", "সব সময়"),
)

# PSS-4 style — "How often have you felt..."
PSS_OPTIONS: tuple[Option, ...] = (
    Option(0, "Never", "কখনোই না"),
    Option(1, "Almost never", "প্রায় কখনোই না"),
    Option(2, "Sometimes", "মাঝে মাঝে"),
    Option(3, "Very often", "খুব প্রায়ই"),
)

# Suicide-screening item — direct, empathetic, distinct option wording
SAFETY_OPTIONS: tuple[Option, ...] = (
    Option(0, "Not at all", "একদমই না"),
    Option(1, "Several days", "কয়েক দিন"),
    Option(2, "More than half the days", "অর্ধেকের বেশি দিন"),
    Option(3, "Nearly every day", "প্রায় প্রতিদিন"),
)


# ---------------------------------------------------------------------------
# The 18 disguised questions
# ---------------------------------------------------------------------------
QUESTIONS: tuple[Question, ...] = (
    # 1 — Sleep quality (PHQ-9 Q3 + WHO-5 Q4)
    Question(
        id=1,
        text_en="Over the past two weeks, how often have you struggled with your sleep — either trouble falling asleep, staying asleep, or sleeping too much?",
        text_bn="গত দুই সপ্তাহে কত দিন আপনার ঘুমে সমস্যা হয়েছে — ঘুম আসতে দেরি, ঘুম ভেঙে যাওয়া, অথবা অতিরিক্ত ঘুম?",
        options=FREQ_OPTIONS,
        maps=(
            ScaleMap("PHQ9", 3),
            ScaleMap("WHO5", 4, reverse=True),  # WHO-5 Q4 = "I woke up feeling fresh and rested"
        ),
        axes=("sleep",),
    ),
    # 2 — Daytime energy (PHQ-9 Q4 + WHO-5 Q3)
    Question(
        id=2,
        text_en="Over the past two weeks, how often have you felt low on energy or unusually tired during the day?",
        text_bn="গত দুই সপ্তাহে কত দিন আপনি দিনের বেলা শক্তি কম অনুভব করেছেন বা বেশি ক্লান্ত লেগেছে?",
        options=FREQ_OPTIONS,
        maps=(
            ScaleMap("PHQ9", 4),
            ScaleMap("WHO5", 3, reverse=True),  # WHO-5 Q3 = "I felt active and vigorous"
        ),
        axes=("energy",),
    ),
    # 3 — Cheerful moments (PHQ-9 Q2 reverse + WHO-5 Q1 direct)
    Question(
        id=3,
        text_en="Over the past two weeks, how often have you felt cheerful and in good spirits?",
        text_bn="গত দুই সপ্তাহে কত দিন আপনি খুশি এবং প্রফুল্ল অনুভব করেছেন?",
        options=FREQ_OPTIONS_POSITIVE,
        maps=(
            # PHQ-9 Q2 asks about feeling DOWN — reverse maps cheerful → not-down
            ScaleMap("PHQ9", 2, reverse=True),
            # WHO-5 Q1 asks about feeling cheerful — same direction, no reverse
            ScaleMap("WHO5", 1, reverse=False),
        ),
        axes=("mood",),
    ),
    # 4 — Interest in things (PHQ-9 Q1 reverse + WHO-5 Q5 direct)
    Question(
        id=4,
        text_en="Over the past two weeks, how often have you genuinely enjoyed or felt interested in the things you usually do?",
        text_bn="গত দুই সপ্তাহে কত দিন আপনি সাধারণত যা করেন তাতে সত্যিই আগ্রহ বা আনন্দ পেয়েছেন?",
        options=FREQ_OPTIONS_POSITIVE,
        maps=(
            ScaleMap("PHQ9", 1, reverse=True),    # PHQ-9 Q1 asks LACK of interest
            ScaleMap("WHO5", 5, reverse=False),   # WHO-5 Q5 same direction
        ),
        axes=("mood", "social"),
    ),
    # 5 — Calm vs tense (GAD-7 Q1 reverse + WHO-5 Q2 direct)
    Question(
        id=5,
        text_en="Over the past two weeks, how often have you felt calm and relaxed?",
        text_bn="গত দুই সপ্তাহে কত দিন আপনি শান্ত এবং চিন্তামুক্ত অনুভব করেছেন?",
        options=FREQ_OPTIONS_POSITIVE,
        maps=(
            ScaleMap("GAD7", 1, reverse=True),   # GAD-7 Q1 asks NERVOUS/anxious
            ScaleMap("WHO5", 2, reverse=False),  # WHO-5 Q2 same direction
        ),
        axes=("anxiety",),
    ),
    # 6 — Worry control (GAD-7 Q2 + Q3)
    Question(
        id=6,
        text_en="Over the past two weeks, how often have you found it hard to stop or control worrying once it starts?",
        text_bn="গত দুই সপ্তাহে কত দিন একবার দুশ্চিন্তা শুরু হলে সেটা থামানো বা নিয়ন্ত্রণ করা কঠিন মনে হয়েছে?",
        options=FREQ_OPTIONS,
        maps=(
            ScaleMap("GAD7", 2),
            ScaleMap("GAD7", 3),  # "worrying too much about different things"
        ),
        axes=("anxiety",),
    ),
    # 7 — Ability to relax (GAD-7 Q4)
    Question(
        id=7,
        text_en="Over the past two weeks, how often has it been hard for you to relax, even when you had time?",
        text_bn="গত দুই সপ্তাহে কত দিন সময় থাকা সত্ত্বেও আপনি ঠিকমতো বিশ্রাম বা রিল্যাক্স করতে পারেননি?",
        options=FREQ_OPTIONS,
        maps=(ScaleMap("GAD7", 4),),
        axes=("anxiety", "stress"),
    ),
    # 8 — Restlessness (GAD-7 Q5 + PHQ-9 Q8)
    Question(
        id=8,
        text_en="Over the past two weeks, how often have you felt fidgety or so restless that it was hard to sit still?",
        text_bn="গত দুই সপ্তাহে কত দিন আপনি এতটাই অস্থির অনুভব করেছেন যে স্থির হয়ে বসা কঠিন ছিল?",
        options=FREQ_OPTIONS,
        maps=(
            ScaleMap("GAD7", 5),
            ScaleMap("PHQ9", 8),  # psychomotor agitation
        ),
        axes=("anxiety", "energy"),
    ),
    # 9 — Irritability (GAD-7 Q6)
    Question(
        id=9,
        text_en="Over the past two weeks, how often have small things irritated or annoyed you more than usual?",
        text_bn="গত দুই সপ্তাহে কত দিন ছোট-খাটো ব্যাপারে আপনি স্বাভাবিকের চেয়ে বেশি বিরক্ত বা ক্ষুব্ধ হয়েছেন?",
        options=FREQ_OPTIONS,
        maps=(ScaleMap("GAD7", 6),),
        axes=("anxiety", "social"),
    ),
    # 10 — Apprehension (GAD-7 Q7)
    Question(
        id=10,
        text_en="Over the past two weeks, how often have you felt afraid that something bad might happen, without a clear reason?",
        text_bn="গত দুই সপ্তাহে কত দিন কোনো স্পষ্ট কারণ ছাড়াই মনে হয়েছে যে খারাপ কিছু ঘটতে পারে?",
        options=FREQ_OPTIONS,
        maps=(ScaleMap("GAD7", 7),),
        axes=("anxiety",),
    ),
    # 11 — Appetite (PHQ-9 Q5)
    Question(
        id=11,
        text_en="Over the past two weeks, how often has your appetite been off — eating much less, or eating much more than usual?",
        text_bn="গত দুই সপ্তাহে কত দিন আপনার ক্ষুধা স্বাভাবিক ছিল না — অনেক কম খাওয়া, বা অনেক বেশি খাওয়া?",
        options=FREQ_OPTIONS,
        maps=(ScaleMap("PHQ9", 5),),
        axes=("energy",),
    ),
    # 12 — Self-worth (PHQ-9 Q6)
    Question(
        id=12,
        text_en="Over the past two weeks, how often have you felt bad about yourself — like you've let yourself or your family down?",
        text_bn="গত দুই সপ্তাহে কত দিন নিজেকে নিয়ে খারাপ লেগেছে — মনে হয়েছে নিজেকে বা পরিবারকে হতাশ করেছেন?",
        options=FREQ_OPTIONS,
        maps=(ScaleMap("PHQ9", 6),),
        axes=("mood",),
    ),
    # 13 — Concentration (PHQ-9 Q7)
    Question(
        id=13,
        text_en="Over the past two weeks, how often have you found it hard to focus on things like reading, work, or conversations?",
        text_bn="গত দুই সপ্তাহে কত দিন পড়াশোনা, কাজ, বা কথাবার্তায় মনোযোগ দিতে কষ্ট হয়েছে?",
        options=FREQ_OPTIONS,
        maps=(ScaleMap("PHQ9", 7),),
        axes=("energy",),
    ),
    # 14 — Sense of control (PSS-4 Q1)
    Question(
        id=14,
        text_en="In the last month, how often have you felt unable to control the important things in your life?",
        text_bn="গত এক মাসে কত দিন মনে হয়েছে আপনার জীবনের গুরুত্বপূর্ণ বিষয়গুলো আপনার নিয়ন্ত্রণে নেই?",
        options=PSS_OPTIONS,
        maps=(ScaleMap("PSS4", 1),),
        axes=("stress",),
    ),
    # 15 — Confidence in coping (PSS-4 Q2 reverse)
    Question(
        id=15,
        text_en="In the last month, how often have you felt confident in your ability to handle your personal problems?",
        text_bn="গত এক মাসে কত দিন আপনি নিজের ব্যক্তিগত সমস্যা সামলাতে পারবেন বলে আত্মবিশ্বাস অনুভব করেছেন?",
        options=PSS_OPTIONS,
        maps=(ScaleMap("PSS4", 2, reverse=True),),
        axes=("stress", "mood"),
    ),
    # 16 — Things going your way (PSS-4 Q3 reverse)
    Question(
        id=16,
        text_en="In the last month, how often have you felt that things were going your way?",
        text_bn="গত এক মাসে কত দিন মনে হয়েছে যে সব কিছু আপনার পক্ষে যাচ্ছে?",
        options=PSS_OPTIONS,
        maps=(ScaleMap("PSS4", 3, reverse=True),),
        axes=("stress", "social"),
    ),
    # 17 — Overwhelmed (PSS-4 Q4)
    Question(
        id=17,
        text_en="In the last month, how often have difficulties piled up so high that you felt you couldn't overcome them?",
        text_bn="গত এক মাসে কত দিন মনে হয়েছে এত সমস্যা জমে গেছে যে আপনি সেগুলো সামলাতে পারবেন না?",
        options=PSS_OPTIONS,
        maps=(ScaleMap("PSS4", 4),),
        axes=("stress",),
    ),
    # 18 — Direct safety item (PHQ-9 Q9) — empathetic, NOT disguised
    Question(
        id=18,
        text_en="This last question is a sensitive but important one. Over the past two weeks, how often have you had thoughts that you would be better off not being here, or thoughts of hurting yourself in some way?",
        text_bn="শেষ এই প্রশ্নটি একটু সংবেদনশীল কিন্তু গুরুত্বপূর্ণ। গত দুই সপ্তাহে কত দিন আপনার মনে হয়েছে আপনি এখানে না থাকলেই ভালো হতো, বা নিজেকে কোনোভাবে কষ্ট দেওয়ার চিন্তা এসেছে?",
        options=SAFETY_OPTIONS,
        maps=(ScaleMap("PHQ9", 9),),
        is_safety_item=True,
        axes=("mood",),
    ),
)


# Sanity check: scales should have full coverage at module-load time.
def _validate_coverage() -> None:
    """Ensure every clinical scale item is mapped at least once."""
    expected = {
        "PHQ9": set(range(1, 10)),
        "GAD7": set(range(1, 8)),
        "PSS4": set(range(1, 5)),
        "WHO5": set(range(1, 6)),
    }
    seen: dict[str, set[int]] = {k: set() for k in expected}
    for q in QUESTIONS:
        for m in q.maps:
            seen[m.scale].add(m.item)

    missing = {k: sorted(expected[k] - seen[k]) for k in expected if expected[k] - seen[k]}
    if missing:
        raise RuntimeError(f"Wellness questions missing scale items: {missing}")


_validate_coverage()


def get_question(qid: int) -> Question:
    for q in QUESTIONS:
        if q.id == qid:
            return q
    raise KeyError(f"Unknown question id: {qid}")


SAFETY_QUESTION_ID: int = next(q.id for q in QUESTIONS if q.is_safety_item)


__all__ = [
    "QUESTIONS",
    "SAFETY_QUESTION_ID",
    "Question",
    "Option",
    "ScaleMap",
    "ScaleName",
    "get_question",
    "FREQ_OPTIONS",
    "FREQ_OPTIONS_POSITIVE",
    "PSS_OPTIONS",
    "SAFETY_OPTIONS",
]
