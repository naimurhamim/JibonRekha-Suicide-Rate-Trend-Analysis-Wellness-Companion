"""MonerKotha — Wellness Check-In page.

Stage machine driven by st.session_state.wellness_stage:
    landing -> quiz -> results
"""
from __future__ import annotations

from datetime import datetime, timedelta

import pandas as pd
import streamlit as st

from app.components.wellness_charts import (
    history_line_chart,
    state_probability_bar,
    wellness_radar,
    wellness_score_gauge,
)
from app.theme import state_badge
from src.wellness.classifier import (
    WELLNESS_STATES,
    STATE_TO_I18N,
    WellnessPrediction,
    get_or_train_classifier,
    predict_state,
)
from src.wellness.i18n import Locale, get_locale, t
from src.wellness.insights import generate_insight
from src.wellness.questions import QUESTIONS, SAFETY_QUESTION_ID, Question
from src.wellness.scales import ScoringResult, score


# ---------------------------------------------------------------------------
# Session-state keys
# ---------------------------------------------------------------------------
SS_STAGE = "wellness_stage"               # "landing" | "quiz" | "results"
SS_QINDEX = "wellness_q_index"            # 0-based question index
SS_ANSWERS = "wellness_answers"           # dict[int, int|None]
SS_QLOCALE = "wellness_q_locale"          # dict[int, Locale] — per-question overrides
SS_HISTORY = "wellness_history"           # list[dict]
SS_LAST_RESULT = "wellness_last_result"   # dict carrying last submission
SS_SAFETY_ACK = "wellness_safety_ack"     # bool — user acknowledged in-quiz crisis card


# ---------------------------------------------------------------------------
# Initialization
# ---------------------------------------------------------------------------
def _init_state() -> None:
    st.session_state.setdefault(SS_STAGE, "landing")
    st.session_state.setdefault(SS_QINDEX, 0)
    st.session_state.setdefault(SS_ANSWERS, {})
    st.session_state.setdefault(SS_QLOCALE, {})
    st.session_state.setdefault(SS_HISTORY, [])
    st.session_state.setdefault(SS_LAST_RESULT, None)
    st.session_state.setdefault(SS_SAFETY_ACK, False)


def _reset_quiz_state() -> None:
    st.session_state[SS_QINDEX] = 0
    st.session_state[SS_ANSWERS] = {}
    st.session_state[SS_QLOCALE] = {}
    st.session_state[SS_SAFETY_ACK] = False


# ---------------------------------------------------------------------------
# Effective per-question locale
# ---------------------------------------------------------------------------
def _question_locale(qid: int) -> Locale:
    overrides = st.session_state[SS_QLOCALE]
    return overrides.get(qid, get_locale())


# ---------------------------------------------------------------------------
# Crisis card (used both mid-quiz and on results)
# ---------------------------------------------------------------------------
def _crisis_card() -> None:
    st.markdown(
        f"""
        <div class="jr-crisis-card">
            <h4>{t('crisis.title')}</h4>
            <p>{t('crisis.body')}</p>
            <p><strong>{t('crisis.helpline_kaanpeteroi')}</strong></p>
            <p>{t('crisis.encourage')}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Landing
# ---------------------------------------------------------------------------
def _render_landing() -> None:
    st.subheader(t("landing.title"))
    st.write(t("landing.subtitle"))

    c1, c2, c3 = st.columns(3)
    c1.metric("⏱", t("landing.card_time"))
    c2.metric("📋", t("landing.card_questions"))
    c3.metric("🔒", t("landing.card_private"))

    st.write(t("landing.intro"))

    # 7-day soft warning
    history = st.session_state[SS_HISTORY]
    if history:
        last_ts = pd.to_datetime(history[-1]["timestamp"])
        delta = datetime.now() - last_ts.to_pydatetime()
        if delta < timedelta(days=7):
            st.info(t("landing.recent_warning", days=delta.days))

    # Resume notice if there's an in-progress quiz
    if st.session_state[SS_ANSWERS] and st.session_state[SS_QINDEX] > 0:
        st.warning(t("quiz.resume_notice", current=st.session_state[SS_QINDEX] + 1))

    if st.button(t("landing.start"), type="primary", key="wellness_start_btn"):
        if not st.session_state[SS_ANSWERS]:
            _reset_quiz_state()
        st.session_state[SS_STAGE] = "quiz"
        st.rerun()

    st.caption(t("landing.disclaimer_short"))


# ---------------------------------------------------------------------------
# Per-question render
# ---------------------------------------------------------------------------
def _render_question(question: Question, total: int) -> None:
    qid = question.id
    q_locale = _question_locale(qid)
    answers: dict[int, int | None] = st.session_state[SS_ANSWERS]
    current_index = st.session_state[SS_QINDEX]

    # Header row: progress + per-question language toggle
    head_l, head_r = st.columns([3, 1])
    with head_l:
        st.caption(t("quiz.progress", current=current_index + 1, total=total))
        # Visual progress bar with hearts
        filled_hearts = "💚" * (current_index + 1)
        empty_hearts = "🤍" * (total - current_index - 1)
        st.markdown(f"<div style='letter-spacing: 2px; font-size: 1.1rem;'>{filled_hearts}{empty_hearts}</div>", unsafe_allow_html=True)
    with head_r:
        new_loc = st.radio(
            t("quiz.lang_for_this"),
            options=["en", "bn"],
            format_func=lambda code: "EN" if code == "en" else "বাং",
            index=0 if q_locale == "en" else 1,
            horizontal=True,
            key=f"q_loc_{qid}",
            label_visibility="collapsed",
        )
        if new_loc != q_locale:
            st.session_state[SS_QLOCALE][qid] = new_loc  # type: ignore[index]
            st.rerun()

    # Gentle note before the safety question
    if question.is_safety_item:
        st.info(t("quiz.gentle_note_q18"))

    # Question card
    st.markdown(
        f"""
        <div class="jr-question-card">
            <div class="jr-q-label">Q{question.id}</div>
            <p class="jr-q-text">{question.text(q_locale)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Build options including a "Skip" sentinel
    SKIP_VALUE = -1
    option_labels = [opt.text(q_locale) for opt in question.options]
    option_values = [opt.value for opt in question.options]
    option_labels.append(t("quiz.skip"))
    option_values.append(SKIP_VALUE)

    # Pre-select previously stored answer if any
    prev = answers.get(qid, "__unset__")
    if prev is None:
        default_idx = len(option_values) - 1   # skip
    elif isinstance(prev, int) and prev in option_values:
        default_idx = option_values.index(prev)
    else:
        default_idx = None  # nothing selected yet

    def _on_radio_change():
        idx = st.session_state[f"q_radio_{qid}_{q_locale}"]
        if idx is not None:
            chosen_val = option_values[idx]
            answers[qid] = None if chosen_val == SKIP_VALUE else int(chosen_val)
            st.session_state[SS_ANSWERS] = answers
            # Auto-advance
            if current_index < total - 1:
                st.session_state[SS_QINDEX] = current_index + 1

    selected_idx = st.radio(
        label=t("quiz.choose_option"),
        options=range(len(option_labels)),
        format_func=lambda i: option_labels[i],
        index=default_idx,
        key=f"q_radio_{qid}_{q_locale}",
        label_visibility="collapsed",
        on_change=_on_radio_change
    )


# ---------------------------------------------------------------------------
# Quiz stage
# ---------------------------------------------------------------------------
def _render_quiz() -> None:
    total = len(QUESTIONS)
    idx = st.session_state[SS_QINDEX]
    idx = max(0, min(total - 1, idx))
    question = QUESTIONS[idx]

    # If user is sitting on the safety question and just selected nonzero,
    # show the in-quiz crisis card before letting them proceed.
    answers = st.session_state[SS_ANSWERS]
    safety_value = answers.get(SAFETY_QUESTION_ID)
    needs_safety_ack = (
        question.is_safety_item
        and safety_value is not None
        and safety_value > 0
        and not st.session_state[SS_SAFETY_ACK]
    )

    if needs_safety_ack:
        _crisis_card()
        if st.button(t("crisis.acknowledge"), key="wellness_safety_ack_btn", type="primary"):
            st.session_state[SS_SAFETY_ACK] = True
            st.rerun()
        st.markdown("---")

    _render_question(question, total)

    # Navigation buttons
    is_first = idx == 0
    is_last = idx == total - 1
    nav_l, _nav_m, nav_r = st.columns([1, 1, 1])

    with nav_l:
        if not is_first:
            if st.button(t("quiz.previous"), key="wellness_prev"):
                st.session_state[SS_QINDEX] = idx - 1
                st.rerun()
        else:
            if st.button(t("quiz.exit"), key="wellness_exit"):
                st.session_state[SS_STAGE] = "landing"
                st.rerun()

    with nav_r:
        if is_last:
            # Submit is gated: if the user has flagged distress on Q18, they
            # must acknowledge the crisis card before we finalize results.
            submit_disabled = needs_safety_ack
            if st.button(
                t("quiz.submit"),
                key="wellness_submit",
                type="primary",
                disabled=submit_disabled,
            ):
                _finalize_quiz()
                st.rerun()
        else:
            if st.button(t("quiz.next"), key="wellness_next", type="primary"):
                st.session_state[SS_QINDEX] = idx + 1
                st.rerun()


def _finalize_quiz() -> None:
    answers = st.session_state[SS_ANSWERS]
    scoring = score(answers)
    bundle = get_or_train_classifier()
    prediction = predict_state(bundle, scoring)
    locale = get_locale()
    insight = generate_insight(scoring, prediction, locale)

    timestamp = datetime.now()
    record = {
        "timestamp": timestamp.isoformat(timespec="seconds"),
        "wellness_score": scoring.wellness_score,
        "state": prediction.state,
        "phq9": scoring.scales["PHQ9"].raw,
        "gad7": scoring.scales["GAD7"].raw,
        "pss4": scoring.scales["PSS4"].raw,
        "who5_pct": scoring.scales["WHO5"].extra.get("percentage", 0.0),
        "safety_flag": scoring.safety_flag,
        "low_confidence": scoring.low_confidence,
        "locale": locale,
        # Store answers as JSON-ish dict so download/upload round-trips cleanly
        "answers": {str(k): v for k, v in answers.items()},
    }
    st.session_state[SS_HISTORY].append(record)
    st.session_state[SS_LAST_RESULT] = {
        "scoring": scoring,
        "prediction": prediction,
        "insight": insight,
        "record": record,
    }
    st.session_state[SS_STAGE] = "results"


# ---------------------------------------------------------------------------
# Results stage
# ---------------------------------------------------------------------------
def _band_label(scale_band_key: str) -> str:
    return t(scale_band_key)


def _state_label_map() -> dict[str, str]:
    return {s: t(STATE_TO_I18N[s]) for s in WELLNESS_STATES}


def _axis_label_map() -> dict[str, str]:
    return {
        "mood": t("axis.mood"),
        "anxiety": t("axis.anxiety"),
        "stress": t("axis.stress"),
        "sleep": t("axis.sleep"),
        "social": t("axis.social"),
        "energy": t("axis.energy"),
    }


def _render_results() -> None:
    last = st.session_state[SS_LAST_RESULT]
    if not last:
        st.warning("No results to show — please complete a check-in first.")
        st.session_state[SS_STAGE] = "landing"
        return

    scoring: ScoringResult = last["scoring"]
    prediction: WellnessPrediction = last["prediction"]
    insight: str = last["insight"]
    state_label_map = _state_label_map()
    state_label = state_label_map[prediction.state]

    # Crisis trigger combines scoring-side flag with prediction-side condition
    # (Needs Support probability >= 0.6) per Requirement 6.2.
    crisis = (
        scoring.crisis_flag
        or (
            prediction.state == "Needs Support"
            and prediction.probabilities.get("Needs Support", 0.0) >= 0.6
        )
    )

    st.subheader(t("results.title"))

    if crisis:
        _crisis_card()

    # Top row: score gauge + state + insight
    top_l, top_r = st.columns([1, 2])
    with top_l:
        st.plotly_chart(
            wellness_score_gauge(scoring.wellness_score, t("results.score_label")),
            use_container_width=True,
        )

    with top_r:
        st.markdown(f"#### {t('results.state_label')}")
        if prediction.is_uncertain:
            st.markdown(
                t("results.confidence_low", state=state_label),
                help=None,
            )
        st.markdown(state_badge(prediction.state, state_label), unsafe_allow_html=True)

        if scoring.low_confidence:
            st.caption("⚠ " + t("results.low_confidence_flag"))

        st.markdown(f"#### {t('results.insights_title')}")
        st.write(insight)

        # Personalized Action Plan
        st.markdown(f"#### 🎯 Your Action Plan")
        st.info("Based on your score, we suggest:")
        if prediction.state == "Needs Support":
            st.markdown("- **Reach out immediately:** Talk to a trusted friend or family member right now.\n- **Call a helpline:** Kaan Pete Roi (+880 1779554391) is available to listen.\n- **Seek professional help:** A therapist or doctor can help you navigate this difficult time.")
        elif prediction.state == "Feeling the Strain":
            st.markdown("- **Take a step back:** Identify what's causing the most stress and see if you can reduce it.\n- **Self-care:** Make sure you are sleeping enough and eating well.\n- **Talk it out:** Sharing your feelings with someone you trust can lighten the load.")
        elif prediction.state == "Coping Well":
            st.markdown("- **Maintain balance:** Keep doing the healthy activities that are working for you.\n- **Stay connected:** Regular social interaction helps maintain good mental health.\n- **Monitor stress:** Be aware of your limits and don't take on too much.")
        else:
            st.markdown("- **Keep thriving:** Your mental health is currently a strong point.\n- **Build resilience:** Use this time to build good habits (exercise, meditation).\n- **Support others:** You might have the capacity to be a listening ear for someone else.")

    st.markdown("---")

    # Radar + probability bar
    rad_l, rad_r = st.columns(2)
    with rad_l:
        st.plotly_chart(
            wellness_radar(scoring.axes, _axis_label_map(), title=t("results.radar_title")),
            use_container_width=True,
        )
    with rad_r:
        st.plotly_chart(
            state_probability_bar(
                prediction.probabilities,
                state_label_map,
                title=t("results.proba_title"),
            ),
            use_container_width=True,
        )

    st.markdown("---")

    # Per-scale clinical breakdown
    st.markdown(f"#### {t('results.scales_title')}")
    s_cols = st.columns(4)
    scale_meta = [
        ("PHQ9", "scale.phq9", 27.0, "raw"),
        ("GAD7", "scale.gad7", 21.0, "raw"),
        ("PSS4", "scale.pss4", 16.0, "raw"),
        ("WHO5", "scale.who5", 100.0, "percentage"),
    ]
    for col, (key, label_key, max_val, value_kind) in zip(s_cols, scale_meta):
        s = scoring.scales[key]  # type: ignore[index]
        if value_kind == "raw":
            value_text = f"{s.raw:.0f} / {int(max_val)}"
        else:
            pct = float(s.extra.get("percentage", 0.0))
            value_text = f"{pct:.0f} / 100"
        with col:
            st.metric(
                label=t(label_key),
                value=value_text,
                delta=_band_label(s.band),
                delta_color="off",
            )

    st.markdown("---")

    # Disclosure
    st.markdown(f"#### {t('results.disclosure_title')}")
    st.markdown(t("results.disclosure_body"))

    # Always-visible helpline footer
    st.markdown(
        f"""
        <div class="jr-wellness-card jr-helpline-footer">
            <strong>{t('crisis.helpline_kaanpeteroi')}</strong>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Action buttons
    act_l, act_m, act_r = st.columns(3)
    with act_l:
        csv_bytes = _build_results_csv(last["record"]).encode("utf-8")
        st.download_button(
            t("results.download"),
            data=csv_bytes,
            file_name=f"wellness_result_{last['record']['timestamp'].replace(':', '-')}.csv",
            mime="text/csv",
        )
    with act_r:
        if st.button(t("results.retake"), type="primary"):
            _reset_quiz_state()
            st.session_state[SS_STAGE] = "landing"
            st.session_state[SS_LAST_RESULT] = None
            st.rerun()

    # History panel (if ≥ 2 entries)
    history = st.session_state[SS_HISTORY]
    if len(history) >= 2:
        st.markdown("---")
        st.markdown(f"#### {t('history.title')}")
        history_df = pd.DataFrame(history)
        history_df["timestamp"] = pd.to_datetime(history_df["timestamp"])
        st.plotly_chart(
            history_line_chart(history_df, title=t("history.chart_title")),
            use_container_width=True,
        )
    elif len(history) == 1:
        st.info(t("history.empty"))

    # History download / upload
    if history:
        st.markdown("---")
        h_l, h_r = st.columns(2)
        with h_l:
            history_df = pd.DataFrame(history)
            st.download_button(
                t("history.download"),
                data=history_df.to_csv(index=False).encode("utf-8"),
                file_name="wellness_history.csv",
                mime="text/csv",
            )
        with h_r:
            uploaded = st.file_uploader(
                t("history.upload_label"),
                type=["csv"],
                key="wellness_history_uploader",
            )
            if uploaded is not None:
                try:
                    incoming = pd.read_csv(uploaded)
                    new_records = incoming.to_dict("records")
                    existing_ts = {r["timestamp"] for r in history}
                    merged = [r for r in new_records if r.get("timestamp") not in existing_ts]
                    st.session_state[SS_HISTORY].extend(merged)
                    st.success(t("history.upload_success", n=len(merged)))
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not parse CSV: {exc}")


def _build_results_csv(record: dict) -> str:
    """Single-row CSV containing the latest check-in record."""
    flat = {k: v for k, v in record.items() if k != "answers"}
    # Expand answers as columns Q1..Q18
    for k, v in record.get("answers", {}).items():
        flat[f"Q{k}"] = "" if v is None else v
    return pd.DataFrame([flat]).to_csv(index=False)


# ---------------------------------------------------------------------------
# Public entrypoint
# ---------------------------------------------------------------------------
def render(_df=None) -> None:
    """Entry point used by app/main.py.

    `_df` is accepted for signature compatibility with other pages but unused.
    Language toggle lives in the sidebar (handled by app/main.py); this page
    only consumes the active locale via `get_locale()`.
    """
    _init_state()

    st.markdown(f"### {t('landing.title')}")

    stage = st.session_state[SS_STAGE]
    if stage == "landing":
        _render_landing()
    elif stage == "quiz":
        _render_quiz()
    elif stage == "results":
        _render_results()
    else:
        st.session_state[SS_STAGE] = "landing"
        _render_landing()
