
import streamlit as st
import sqlite3
from datetime import datetime, timedelta
import pandas as pd

# ------------------ CONFIG ------------------
st.set_page_config(page_title="🇳🇱 Lazy Dutch 30-Day Plan", layout="centered")
DB_FILE = "lazy_dutch_progress.db"

# ------------------ DATABASE SETUP ------------------
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS progress (
                    week TEXT,
                    day INTEGER,
                    task TEXT,
                    completed INTEGER DEFAULT 0
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS metadata (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )''')
    conn.commit()
    conn.close()

def save_task(week, day, task, completed):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''INSERT OR REPLACE INTO progress (week, day, task, completed)
                 VALUES (?, ?, ?, ?)''', (week, day, task, int(completed)))
    conn.commit()
    conn.close()

def load_progress():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT week, day, task, completed FROM progress")
    rows = c.fetchall()
    conn.close()
    data = {}
    for week, day, task, completed in rows:
        if week not in data:
            data[week] = {}
        data[week][day] = bool(completed)
    return data

def reset_progress():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM progress")
    c.execute("DELETE FROM metadata")
    conn.commit()
    conn.close()

def save_metadata(key, value):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO metadata (key, value) VALUES (?, ?)", (key, value))
    conn.commit()
    conn.close()

def load_metadata(key):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT value FROM metadata WHERE key=?", (key,))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

# ------------------ DATA ------------------
weeks = {
    "Week 1 – Sounds & Phrases": [
        "Listen to a slow Dutch podcast (5 min) + Learn 3 greetings",
        "Repeat core phrases aloud + Record yourself",
        "Listen again + Read a cognates list",
        "Watch 1 short Dutch video w/ subtitles",
        "Self-talk: say who you are, where you live",
        "Listen to music in Dutch while doing chores",
        "Review all phrases; relax with Dutch audio"
    ],
    "Week 2 – Vocabulary & Listening": [
        "Start Anki deck (10 words) + Listen to Slow Dutch",
        "Read NOS Jeugdjournaal short article",
        "Review 10 old words + Learn 10 new",
        "Self-talk: ‘Ik werk… Ik houd van…’",
        "Listen to Echt Gebeurd while cooking",
        "Read same text again – notice what you now understand",
        "Quick recap quiz: test 50 words"
    ],
    "Week 3 – Grammar & Speaking": [
        "Watch 1 Bart de Pau video (Ik ben/heb)",
        "Shadow 5 sentences from video",
        "Chat 5 min in Dutch (AI or HelloTalk)",
        "Note patterns: ik ben / jij bent / hij is",
        "Listen + speak: describe morning routine",
        "Repeat podcast phrases out loud",
        "10-min conversation practice (AI/tutor)"
    ],
    "Week 4 – Real Input & Integration": [
        "Change one app/phone setting to Dutch",
        "Watch 10 min of Undercover w/ Dutch subs",
        "Learn/review 10 Anki words",
        "Speak 5 min about your day (‘Ik ga naar de winkel…’)",
        "Journal 5 sentences in Dutch",
        "Chat with tutor or native for 15 min",
        "Watch children’s news (Jeugdjournaal)",
        "Review vocab + listen to 1 favorite Dutch song",
        "Reflect: record yourself talking for 1 min"
    ]
}

# ------------------ INIT ------------------
init_db()
progress = load_progress()
start_date = load_metadata("start_date")
last_study = load_metadata("last_study")
streak = int(load_metadata("streak") or 0)

if not start_date:
    start_date = datetime.now().date()
    save_metadata("start_date", str(start_date))

# ------------------ STREAK ------------------
today = datetime.now().date()
if last_study:
    last_study_date = datetime.strptime(last_study, "%Y-%m-%d").date()
    if today - last_study_date == timedelta(days=1):
        streak += 1
    elif today - last_study_date > timedelta(days=1):
        streak = 1
else:
    streak = 1

save_metadata("last_study", str(today))
save_metadata("streak", str(streak))

# ------------------ TABS ------------------
tab1, tab2 = st.tabs(["📋 Study Plan", "📊 Progress Dashboard"])

# ------------------ TAB 1: Study Plan ------------------
with tab1:
    st.title("🇳🇱 Lazy Dutch 30-Day Starter Plan")
    st.markdown("**Goal:** Understand & speak basic Dutch with minimal daily effort (10–25 min/day).")

    total_tasks = sum(len(v) for v in weeks.values())
    completed_tasks = sum(sum(1 for d in range(len(v)) if progress.get(week, {}).get(d, False)) for week, v in weeks.items())
    percent = int((completed_tasks / total_tasks) * 100)

    st.progress(percent / 100)
    st.write(f"**Progress:** {completed_tasks}/{total_tasks} tasks ({percent}%)")
    st.write(f"🔥 **Streak:** {streak} days  •  📆 Started on {start_date}")

    if st.button("🔄 Reset Progress"):
        reset_progress()
        st.session_state.clear()
        st.success("Progress reset! Refresh to start again.")
        st.stop()

    for week, tasks in weeks.items():
        st.subheader(week)
        for i, task in enumerate(tasks):
            checked = progress.get(week, {}).get(i, False)
            new_val = st.checkbox(f"Day {i+1}: {task}", value=checked, key=f"{week}_{i}")
            if new_val != checked:
                save_task(week, i, task, new_val)
        st.markdown("---")

    if percent == 100:
        st.balloons()
        st.success("🎉 Gefeliciteerd! You’ve completed the Lazy Dutch 30-Day Plan! 🎉")

# ------------------ TAB 2: Dashboard ------------------
with tab2:
    st.header("📊 Progress Dashboard")

    # Convert progress to dataframe
    df_data = []
    for week, tasks in weeks.items():
        completed = sum(1 for i in range(len(tasks)) if progress.get(week, {}).get(i, False))
        df_data.append({"Week": week, "Completed": completed, "Total": len(tasks)})

    df = pd.DataFrame(df_data)
    df["Percent"] = (df["Completed"] / df["Total"]) * 100

    col1, col2 = st.columns(2)
    col1.metric("Overall Progress", f"{percent}%")
    col2.metric("Current Streak", f"{streak} days")

    st.bar_chart(df.set_index("Week")["Percent"], color="#FECB52")
    st.caption("Each bar shows how much of each week’s tasks you’ve completed.")

    st.divider()
    st.subheader("🧰 Study Resources")
    st.markdown("""
    - 🎧 **Podcasts:** [Slow Dutch](https://www.bnr.nl/podcast/slow-dutch), [Echt Gebeurd](https://www.echtgebeurd.net)  
    - 🎬 **YouTube:** [Learn Dutch with Bart de Pau](https://www.youtube.com/@Learndutchorg), [DutchPod101](https://www.youtube.com/@DutchPod101)  
    - 📚 **Reading:** [NOS Jeugdjournaal](https://jeugdjournaal.nl), [Duolingo Stories](https://stories.duolingo.com)  
    - 🗣️ **Speaking:** [HelloTalk](https://www.hellotalk.com), [iTalki](https://www.italki.com)  
    - 🧠 **Vocab:** “1000 Most Common Dutch Words” (Anki deck)
    """)

st.markdown("---")
st.caption("Made for lazy polyglots who still want to sound impressive 🇳🇱✨")
