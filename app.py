import random
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd
import streamlit as st

from study_buddy.buddy import StudyBuddy

QUOTES = [
    '"Success is not final, failure is not fatal: it is the courage to continue that counts." — Winston Churchill',
    '"The capacity to learn is a gift; the ability to learn is a skill; the willingness to learn is a choice." — Brian Herbert',
    '"Education is the most powerful weapon which you can use to change the world." — Nelson Mandela',
    '"Learning never exhausts the mind." — Leonardo da Vinci',
    '"The expert in anything was once a beginner." — Helen Hayes',
]

EMOJI_MAP = {
    "positive": "🎉",
    "neutral": "🙂",
    "negative": "😔",
}

STYLE = """
<style>
    * {
        margin: 0;
        padding: 0;
    }
    body {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
    }
    [data-testid="stSidebar"] {
        background: rgba(255, 255, 255, 0.95);
    }
    .main-container {
        background: white;
        border-radius: 20px;
        padding: 30px;
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
    }
    .sidebar-section {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 16px;
        border-radius: 12px;
        margin-bottom: 20px;
    }
    .achievement-badge {
        background: white;
        border-radius: 12px;
        padding: 16px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
    }
    .achievement-icon {
        font-size: 32px;
        margin-bottom: 8px;
    }
    .achievement-label {
        font-size: 12px;
        color: #333;
        font-weight: 500;
    }
    .chat-bubble-user {
        background: #4f9fff;
        color: white;
        padding: 12px 16px;
        border-radius: 18px;
        margin: 8px 0;
        text-align: right;
        margin-left: auto;
        max-width: 70%;
    }
    .chat-bubble-bot {
        background: #f0f0f0;
        color: #333;
        padding: 12px 16px;
        border-radius: 18px;
        margin: 8px 0;
        margin-right: auto;
        max-width: 70%;
    }
    .sentiment-badge {
        font-size: 11px;
        color: #666;
        margin-top: 4px;
        font-style: italic;
    }
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
    }
    .quote-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 12px;
        font-style: italic;
        line-height: 1.6;
    }
    .progress-bar-container {
        background: #e0e0e0;
        border-radius: 8px;
        overflow: hidden;
        height: 12px;
        margin: 8px 0;
    }
    .progress-bar-fill {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        height: 100%;
    }
    .streak-flame {
        font-size: 24px;
        margin-right: 8px;
    }
    .send-button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 12px 30px;
        border-radius: 25px;
        cursor: pointer;
        font-weight: 600;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    .send-button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(102, 126, 234, 0.6);
    }
    .chat-container {
        background: white;
        border-radius: 16px;
        padding: 20px;
        max-height: 500px;
        overflow-y: auto;
        margin-bottom: 20px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
    }
    .input-area {
        display: flex;
        gap: 10px;
    }
    .robot-emoji {
        font-size: 80px;
        text-align: right;
    }
    .header-container {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 30px;
    }
    .header-title h1 {
        font-size: 42px;
        color: white;
        margin: 0;
    }
    .header-title p {
        color: rgba(255, 255, 255, 0.9);
        margin: 0;
    }
</style>
"""


def initialize_session_state() -> None:
    if "history" not in st.session_state:
        st.session_state.history = []
    if "topic" not in st.session_state:
        st.session_state.topic = "calculus"
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False
    if "message_input" not in st.session_state:
        st.session_state.message_input = ""
    if "clear_message" not in st.session_state:
        st.session_state.clear_message = False
    if "quote" not in st.session_state:
        st.session_state.quote = random.choice(QUOTES)
    if "study_streak" not in st.session_state:
        st.session_state.study_streak = 5
    if "session_start" not in st.session_state:
        st.session_state.session_start = datetime.now()
    if "study_modes" not in st.session_state:
        st.session_state.study_modes = {
            "Practice": True,
            "Quiz": False,
            "Revision": True,
        }
    if "achievements" not in st.session_state:
        st.session_state.achievements = {
            "Resilient Learner": True,
            "Curious Explorer": True,
            "3-Day Streak": True,
        }


def get_emoji(sentiment_label: str) -> str:
    return EMOJI_MAP.get(sentiment_label, "🧠")


def render_chat_message(message: str, speaker: str, sentiment: Optional[dict] = None) -> None:
    if speaker == "You":
        st.markdown(
            f'<div class="chat-bubble-user">{message}</div>',
            unsafe_allow_html=True,
        )
    else:
        emoji = get_emoji(sentiment["label"]) if sentiment else "🤖"
        st.markdown(
            f'<div class="chat-bubble-bot">{emoji} <strong>{message}</strong></div>',
            unsafe_allow_html=True,
        )
        if sentiment:
            st.markdown(
                f'<div class="sentiment-badge">Detected: {sentiment["label"].title()} ({int(sentiment["score"]*100)}%)</div>',
                unsafe_allow_html=True,
            )


def add_history(message: str, response: dict, sentiment: dict) -> None:
    st.session_state.history.append(
        {
            "timestamp": datetime.now(),
            "user_message": message,
            "response_text": response["formatted"],
            "sentiment": sentiment,
        }
    )


def build_trends_dataframe() -> pd.DataFrame:
    history = st.session_state.history
    if not history:
        return pd.DataFrame()

    rows = []
    for entry in history:
        record = {
            "Positive": entry["sentiment"]["positive"],
            "Neutral": entry["sentiment"]["neutral"],
            "Negative": entry["sentiment"]["negative"],
        }
        rows.append(record)
    return pd.DataFrame(rows)


def process_message() -> None:
    message = st.session_state.message_input.strip()
    if not message:
        return
    
    buddy = StudyBuddy()
    session = buddy.respond(message, topic=st.session_state.topic)
    sentiment = {
        "label": session.sentiment.label.value,
        "score": abs(session.sentiment.compound_score),
        "positive": session.sentiment.positive,
        "neutral": session.sentiment.neutral,
        "negative": session.sentiment.negative,
    }
    response = {
        "formatted": session.response.guidance,
    }
    add_history(message, response, sentiment)
    st.session_state.clear_message = True


def main() -> None:
    st.set_page_config(
        page_title="Sentiment Aware Study Buddy",
        page_icon="🧠",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    initialize_session_state()
    st.markdown(STYLE, unsafe_allow_html=True)

    if st.session_state.clear_message:
        st.session_state.message_input = ""
        st.session_state.clear_message = False

    with st.sidebar:
        st.markdown("---")
        
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown("### 📚 Study Mode")
        for mode, checked in st.session_state.study_modes.items():
            st.session_state.study_modes[mode] = st.checkbox(mode, value=checked)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown("### 📊 Emotion Trends")
        df = build_trends_dataframe()
        if not df.empty:
            st.line_chart(df)
        else:
            st.info("No trends yet. Start studying!")
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown("### 🏆 Achievements")
        col1, col2, col3 = st.columns(3)
        badges = [
            ("🛡️", "Resilient\nLearner"),
            ("🔬", "Curious\nExplorer"),
            ("🔥", "3-Day\nStreak"),
        ]
        for idx, (icon, label) in enumerate(badges):
            with [col1, col2, col3][idx]:
                st.markdown(
                    f'<div class="achievement-badge"><div class="achievement-icon">{icon}</div><div class="achievement-label">{label}</div></div>',
                    unsafe_allow_html=True,
                )
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown("### ⚙️ Settings")
        st.session_state.dark_mode = st.toggle("Dark Mode", value=st.session_state.dark_mode)
        st.markdown("</div>", unsafe_allow_html=True)

    col1, col2 = st.columns([3, 1])

    with col1:
        st.markdown('<div class="header-container">', unsafe_allow_html=True)
        st.markdown(
            '<div class="header-title"><h1>Sentiment Aware Study Buddy</h1><p>Learn smarter, with empathy</p></div>',
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="robot-emoji">🤖</div>', unsafe_allow_html=True)

    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.markdown('<div class="chat-container">', unsafe_allow_html=True)
        buddy = StudyBuddy()

        if st.session_state.history:
            for entry in st.session_state.history[::-1]:
                render_chat_message(entry["user_message"], "You")
                render_chat_message(
                    entry["response_text"],
                    "Study Buddy",
                    entry["sentiment"],
                )
        else:
            st.info("💭 Start a conversation to receive personalized guidance!")

        st.markdown("</div>", unsafe_allow_html=True)

        col_input, col_button = st.columns([5, 1])
        with col_input:
            st.text_input(
                "Type your thoughts...",
                value=st.session_state.message_input,
                key="message_input",
                placeholder="I'm frustrated with this math problem!",
            )
        with col_button:
            st.button(
                "Send",
                on_click=process_message,
                use_container_width=True,
            )

    with col_right:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown("### 🔥 Study Streak")
        st.markdown(f"<h2 style='color: #ff6b35; margin: 0;'>{st.session_state.study_streak}-Day Streak</h2>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown("### ⏱️ Session Progress")
        elapsed_minutes = int((datetime.now() - st.session_state.session_start).total_seconds() / 60)
        progress_pct = min(elapsed_minutes / 30, 100)
        st.markdown(
            f'<div class="progress-bar-container"><div class="progress-bar-fill" style="width: {progress_pct}%"></div></div>',
            unsafe_allow_html=True,
        )
        st.markdown(f"<p style='font-size: 12px; color: #666;'>{elapsed_minutes} / 30 min</p>", unsafe_allow_html=True)
        st.button("Start Quick Quiz!", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown('<div class="quote-card">', unsafe_allow_html=True)
        st.markdown(f"**Motivational Quote:**\n\n{st.session_state.quote}")
        st.markdown("</div>", unsafe_allow_html=True)
        if st.button("Refresh Quote", use_container_width=True):
            st.session_state.quote = random.choice(QUOTES)
        st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()










