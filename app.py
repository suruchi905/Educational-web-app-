import streamlit as st
import random
import pandas as pd

st.set_page_config(page_title="AI-Powered Learning Agent", layout="wide")
st.title("AI-Powered Personalized Learning App")
st.write("Grades 1–5 | Adaptive Math & English Learning")

# -------------------
# Session State (VERY IMPORTANT — prevents reshuffle bug)
# -------------------
if "q_cache" not in st.session_state:
    st.session_state.q_cache = {}

if "results" not in st.session_state:
    st.session_state.results = []

# -------------------
# Student Info
# -------------------
name = st.text_input("Enter Student Name")
grade = st.selectbox("Select Grade", [1, 2, 3, 4, 5])
module = st.selectbox("Select Module", ["Assessment", "Practice", "Learning Plan", "Progress", "Import Questions"])

# -------------------
# Question Bank
# -------------------
questions = {
    "math": {
        1: [{"topic":"Addition","difficulty":1,"question":"5 + 3","answer":8,"hint":"Add the two numbers"}],
        2: [{"topic":"Subtraction","difficulty":2,"question":"12 - 5","answer":7,"hint":"Subtract the smaller from larger"}],
        3: [{"topic":"Multiplication","difficulty":3,"question":"7 × 6","answer":42,"hint":"Multiply normally"}],
        4: [
            {"topic":"HCF/LCM","difficulty":4,"question":"HCF of 84, 126, 210?","answer":42,"hint":"Find prime factors of each number, multiply common factors"},
            {"topic":"HCF/LCM","difficulty":4,"question":"Three bells ring every 12, 18, and 24 min. When will they ring together again?","answer":72,"hint":"Find LCM of the intervals"},
            {"topic":"HCF/LCM","difficulty":4,"question":"36 boys and 54 girls in rows. Maximum students per row?","answer":18,"hint":"Use HCF of 36 and 54"}
        ],
        5: [
            {"topic":"Decimals","difficulty":5,"question":"3.5 + 2.7","answer":6.2,"hint":"Add normally and align decimals"},
            {"topic":"HCF/LCM","difficulty":5,"question":"Ropes 84 cm and 126 cm. Max length of equal pieces?","answer":42,"hint":"Find HCF of 84 and 126"},
            {"topic":"HCF/LCM","difficulty":5,"question":"Factory produces items every 18, 24, 30 min. When together again?","answer":360,"hint":"Find LCM of 18, 24, 30"},
            {"topic":"HCF/LCM","difficulty":5,"question":"Friends run laps 12, 16, 20 min. Meet again after?","answer":240,"hint":"Use LCM of 12,16,20"}
        ]
    },
    "english": {
        1: [{"topic":"Grammar","difficulty":1,"question":"Plural of cat?","answer":"cats","hint":"Add 's'"}],
        2: [{"topic":"Grammar","difficulty":2,"question":"Opposite of big?","answer":"small","hint":"Think small"}],
        3: [{"topic":"Tenses","difficulty":3,"question":"He ___ playing. (is/are)","answer":"is","hint":"Singular form"}],
        4: [{"topic":"Synonyms","difficulty":4,"question":"Synonym of ancient?","answer":"old","hint":"Another word for old"}],
        5: [{"topic":"Comprehension","difficulty":5,"question":"Fill in: The author ___ a novel last year. (write/wrote)","answer":"wrote","hint":"Past tense"}]
    }
}

# -------------------
# Helper Functions
# -------------------
def get_random_questions(subject, grade, num=5):
    if subject not in questions or grade not in questions[subject]:
        return []
    q_list = questions[subject][grade]
    return random.sample(q_list, min(len(q_list), num))

def calculate_learning_gaps(results):
    topic_scores = {}
    for res in results:
        topic = res["topic"]
        if topic not in topic_scores:
            topic_scores[topic] = {"correct": 0, "total": 0}
        if res["correct"]:
            topic_scores[topic]["correct"] += 1
        topic_scores[topic]["total"] += 1

    weak_topics = [t for t, v in topic_scores.items() if v["correct"] / v["total"] < 0.6]
    return weak_topics

def generate_learning_plan(weak_topics):
    plan = {}
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    for i, topic in enumerate(weak_topics):
        day = days[i % len(days)]
        plan[day] = f"Practice {topic} for 15–20 mins"
    return plan

# -------------------
# ASSESSMENT MODULE
# -------------------
if module == "Assessment":

    st.subheader("Adaptive Assessment")
    st.session_state.results = []

    for subject in ["math", "english"]:

        st.write(f"### {subject.capitalize()} Questions")

        cache_key = f"{subject}_{grade}"

        if cache_key not in st.session_state.q_cache:
            st.session_state.q_cache[cache_key] = get_random_questions(subject, grade, 5)

        q_list = st.session_state.q_cache[cache_key]

        for i, q in enumerate(q_list):

            unique_key = f"{subject}_{grade}_{i}_{q['question']}"

            if subject == "math":
                ans = st.number_input(q["question"], step=0.1, format="%.2f", key=unique_key)
            else:
                ans = st.text_input(q["question"], key=unique_key)

            if st.button(f"Hint", key=f"hint_{unique_key}"):
                st.info(f"Hint: {q['hint']}")

            correct = False

            if subject == "math":
                try:
                    if float(ans) == float(q["answer"]):
                        correct = True
                except:
                    correct = False
            else:
                if str(ans).strip().lower() == str(q["answer"]).strip().lower():
                    correct = True

            st.session_state.results.append({
                "topic": q["topic"],
                "correct": correct
            })

    weak_topics = calculate_learning_gaps(st.session_state.results)

    st.success(f"Weak Topics: {', '.join(weak_topics) if weak_topics else 'None'}")

    plan = generate_learning_plan(weak_topics)
    st.subheader("Suggested Weekly Plan")

    for day, activity in plan.items():
        st.write(f"**{day}**: {activity}")

# -------------------
# PRACTICE MODULE
# -------------------
elif module == "Practice":

    st.subheader("Practice Module")
    subject = st.selectbox("Select Subject", ["math", "english"])

    cache_key = f"practice_{subject}_{grade}"

    if cache_key not in st.session_state.q_cache:
        st.session_state.q_cache[cache_key] = get_random_questions(subject, grade, 5)

    q_list = st.session_state.q_cache[cache_key]

    for i, q in enumerate(q_list):

        unique_key = f"practice_{subject}_{grade}_{i}_{q['question']}"

        if subject == "math":
            ans = st.number_input(q["question"], step=0.1, format="%.2f", key=unique_key)
        else:
            ans = st.text_input(q["question"], key=unique_key)

        if st.button(f"Hint", key=f"hint_{unique_key}"):
            st.info(f"Hint: {q['hint']}")

# -------------------
# PROGRESS MODULE
# -------------------
elif module == "Progress":
    st.subheader("Progress Module")
    st.info("Future update: Database + Graphs to show progress over time.")

# -------------------
# IMPORT QUESTIONS
# -------------------
elif module == "Import Questions":

    st.subheader("Import Your Questions")
    uploaded_file = st.file_uploader("Upload CSV/Excel", type=["csv","xlsx"])

    if uploaded_file:
        try:
            if uploaded_file.name.endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            st.success("File uploaded successfully!")
            st.dataframe(df.head())

            required_cols = ["subject","grade","topic","difficulty","question","answer","hint"]

            if all(col in df.columns for col in required_cols):

                if st.button("Add to Question Pool"):
                    for idx, row in df.iterrows():

                        subj = row["subject"].lower()
                        gr = int(row["grade"])

                        q_data = {
                            "topic": row["topic"],
                            "difficulty": int(row["difficulty"]),
                            "question": row["question"],
                            "answer": row["answer"],
                            "hint": row["hint"]
                        }

                        if subj in questions:
                            if gr in questions[subj]:
                                questions[subj][gr].append(q_data)
                            else:
                                questions[subj][gr] = [q_data]
                        else:
                            questions[subj] = {gr: [q_data]}

                    st.success("Custom questions added successfully!")

            else:
                st.error(f"CSV must contain columns: {required_cols}")

        except Exception as e:
            st.error(f"Error reading file: {e}")
