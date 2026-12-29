import streamlit as st
import requests
import uuid
import re




def parse_quiz(quiz_text):

    if isinstance(quiz_text, dict):
        quiz_text = quiz_text.get(
            "quiz",
            quiz_text.get("study_plan", "")
        )

    if not isinstance(quiz_text, str):
        return []

    pattern = re.compile(
        r"Question\s+\d+\s*:\s*"
        r"(.*?)\s+"
        r"A\)\s*(.*?)\s+"
        r"B\)\s*(.*?)\s+"
        r"C\)\s*(.*?)\s+"
        r"D\)\s*(.*?)\s+"
        r"Correct Answer:\s*([A-D])"
        r"(?:\s+Explanation:\s*(.*?))?"
        r"(?=\s*Question\s+\d+\s*:|\s*$)",
        re.DOTALL
    )

    parsed_questions = []

    for match in pattern.finditer(quiz_text):

        parsed_questions.append({
            "question": match.group(1).strip(),
            "options": [
                ("A", match.group(2).strip()),
                ("B", match.group(3).strip()),
                ("C", match.group(4).strip()),
                ("D", match.group(5).strip())
            ],
            "correct_answer": match.group(6),
            "explanation": (
                match.group(7).strip()
                if match.group(7) else ""
            )
        })

    return parsed_questions

def navigate_to(page):
    st.session_state.selected_page = page



st.set_page_config(
    page_title="AI Study Assistant",
    page_icon="📚",
    layout="wide"
)


st.markdown("""
<style>

/* ==============================
   MAIN APPLICATION - PURE BLACK
============================== */

.stApp {
    background-color: #000000;
    color: #E5E5E5;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

/* ==============================
   HEADINGS AND TEXT
============================== */

h1, h2, h3, h4 {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

p, label, .stMarkdown {
    color: #D4D4D4;
}

/* ==============================
   SIDEBAR
============================== */

[data-testid="stSidebar"] {
    background-color: #0A0A0A;
    border-right: 1px solid #292929;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #FFFFFF !important;
}

/* ==============================
   BUTTONS
============================== */

.stButton > button {
    background-color: #2563EB;
    color: #FFFFFF;
    border: 1px solid #3B82F6;
    border-radius: 9px;
    padding: 0.55rem 1.2rem;
    font-weight: 600;
    transition: 0.2s ease;
}

.stButton > button:hover {
    background-color: #1D4ED8;
    color: #FFFFFF;
    border: 1px solid #60A5FA;
}

/* ==============================
   INPUT FIELDS
============================== */

.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    background-color: #1A1A1A;
    color: #FFFFFF;
    border: 1px solid #383838;
    border-radius: 8px;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #3B82F6;
}

/* ==============================
   CARDS AND CONTAINERS
============================== */

[data-testid="stMetric"],
[data-testid="stExpander"] {
    background-color: #141414;
    border: 1px solid #292929;
    border-radius: 12px;
    padding: 12px;
}

/* ==============================
   TABS
============================== */

.stTabs [data-baseweb="tab"] {
    color: #D4D4D4;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    color: #60A5FA !important;
}

/* ==============================
   CHAT MESSAGES
============================== */

[data-testid="stChatMessage"] {
    background-color: #141414;
    border: 1px solid #292929;
    border-radius: 12px;
    padding: 14px;
    margin-bottom: 12px;
}

/* ==============================
   FILE UPLOADER
============================== */

[data-testid="stFileUploader"] {
    background-color: #141414;
    border: 1px dashed #3B82F6;
    border-radius: 12px;
    padding: 15px;
}

/* ==============================
   DIVIDERS
============================== */

hr {
    border-color: #292929;
}

/* ==============================
   SELECT BOXES
============================== */

[data-baseweb="select"] > div {
    background-color: #1A1A1A;
    border-color: #383838;
    color: #FFFFFF;
}

/* ==============================
   RADIO BUTTONS
============================== */

[data-testid="stRadio"] label {
    color: #D4D4D4;
}

/* ==============================
   METRIC TEXT
============================== */

[data-testid="stMetricValue"] {
    color: #FFFFFF;
}

[data-testid="stMetricLabel"] {
    color: #A3A3A3;
}

</style>
""", unsafe_allow_html=True)


st.title("📚 AI Study Assistant")
st.caption("Your personal AI-powered learning companion")

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if st.sidebar.button("➕ New Chat"):
    st.session_state.thread_id = str(uuid.uuid4())
    st.session_state.messages = []
    st.rerun()

st.sidebar.title("Navigation")

if "selected_page" not in st.session_state:
    st.session_state.selected_page = "Dashboard"

page = st.sidebar.radio(
    "Go to",
    [
        "Dashboard",
        "Document Library",
        "Chat",
        "Quiz",
        "Flashcards",
        "Study Plan",
        "Concept & Answer Help",
        "Learning History"
    ],
    key="selected_page"
)


if page == "Dashboard":

    st.markdown("""
        <div style="
            background: linear-gradient(120deg, #101C35, #142B50);
            padding: 32px;
            border-radius: 16px;
            border: 1px solid #244779;
            margin-bottom: 25px;
        ">
            <h1 style="color: white; margin-bottom: 8px;">
                Welcome to AI Study Assistant 👋
            </h1>
            <p style="color: #B8C9E5; font-size: 17px; margin-bottom: 0;">
                Your intelligent workspace for learning, revision and academic growth.
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.subheader("Your Learning Workspace")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("📚 Study Materials", "PDF Library")

    with col2:
        st.metric("🤖 AI Tools", "6", "Available")

    with col3:
        st.metric("🎯 Learning Modules", "5", "Ready to explore")

    st.divider()

    st.subheader("Explore Your AI Tools")
    st.caption("Choose a tool to get started with your learning.")

    # First row
    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.markdown("### 📖 Ask Questions")
            st.caption("Get answers grounded in your uploaded study materials.")
            st.button(
                "Open Chat",
                key="dashboard_chat",
                use_container_width=True,
                on_click=navigate_to,
                args=("Chat",)
            )

    with col2:
        with st.container(border=True):
            st.markdown("### 📝 Generate Quizzes")
            st.caption("Test your knowledge with AI-generated questions.")
            st.button(
                "Create Quiz",
                key="dashboard_quiz",
                use_container_width=True,
                on_click=navigate_to,
                args=("Quiz",)
            )

    with col3:
        with st.container(border=True):
            st.markdown("### 🗂️ Create Flashcards")
            st.caption("Revise important concepts using interactive flashcards.")
            st.button(
                "Open Flashcards",
                key="dashboard_flashcards",
                use_container_width=True,
                on_click=navigate_to,
                args=("Flashcards",)
            )

    # Second row
    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.markdown("### 📅 Study Plans")
            st.caption("Build structured schedules for your learning goals.")
            st.button(
                "Create Study Plan",
                key="dashboard_study_plan",
                use_container_width=True,
                on_click=navigate_to,
                args=("Study Plan",)
            )

    with col2:
        with st.container(border=True):
            st.markdown("### 💡 Concept & Answer Help")
            st.caption("Understand difficult concepts and analyze mistakes.")
            st.button(
                "Explore Help",
                key="dashboard_concept",
                use_container_width=True,
                on_click=navigate_to,
                args=("Concept & Answer Help",)
            )

    with col3:
        with st.container(border=True):
            st.markdown("### 📊 Learning History")
            st.caption("Review your previous learning conversations.")
            st.button(
                "View History",
                key="dashboard_history",
                use_container_width=True,
                on_click=navigate_to,
                args=("Learning History",)
            )


elif page == "Chat":

    st.markdown("""
        <div style="
            background: linear-gradient(120deg, #101C35, #142B50);
            padding: 25px;
            border-radius: 16px;
            border: 1px solid #244779;
            margin-bottom: 20px;
        ">
            <h1 style="color: white; margin-bottom: 8px;">
                💬 AI Study Assistant
            </h1>
            <p style="color: #B8C9E5; font-size: 16px; margin-bottom: 0;">
                Ask questions, explore concepts and learn directly
                from your uploaded study materials.
            </p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([4, 1])

    with col1:
        st.caption("Your personal AI-powered learning conversation")

    with col2:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.thread_id = str(uuid.uuid4())
            st.rerun()

    st.divider()

    if not st.session_state.messages:

        st.markdown("""
            <div style="
                text-align: center;
                padding: 35px 15px;
                background: #101C35;
                border-radius: 14px;
                border: 1px solid #244779;
            ">
                <h2 style="color: white;">How can I help you learn today?</h2>
                <p style="color: #B8C9E5;">
                    Ask about your PDFs, request explanations or explore
                    difficult academic concepts.
                </p>
            </div>
        """, unsafe_allow_html=True)

    # Display previous messages
    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message.get("sources"):

                with st.expander("📚 View Source Documents"):

                    for source in message["sources"]:

                        st.markdown(
                            f"📄 **{source['source']}**  \n"
                            f"<span style='color:#60A5FA;'>"
                            f"Page {source['page_number']}</span>",
                            unsafe_allow_html=True
                        )

    st.divider()

    # Accept user input
    user_input = st.chat_input(
        "Ask anything about your study materials..."
    )

    if user_input:

        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):

            with st.spinner("Analyzing your study materials..."):

                try:

                    response = requests.post(
                        "http://127.0.0.1:8000/chat",
                        json={
                            "message": user_input,
                            "thread_id": st.session_state.thread_id
                        },
                        timeout=120
                    )

                    response.raise_for_status()

                    result = response.json()

                    answer = result["answer"]
                    sources = result.get("sources", [])

                    st.markdown(answer)

                    if sources:

                        with st.expander("📚 View Source Documents"):

                            for source in sources:

                                st.markdown(
                                    f"📄 **{source['source']}**  \n"
                                    f"<span style='color:#60A5FA;'>"
                                    f"Page {source['page_number']}</span>",
                                    unsafe_allow_html=True
                                )

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })

                except requests.exceptions.RequestException as e:

                    st.error(
                        f"Could not connect to the AI backend: {e}"
                    )




elif page == "Quiz":

    st.markdown("""
        <div style="
            background: linear-gradient(120deg, #101C35, #142B50);
            padding: 28px;
            border-radius: 16px;
            border: 1px solid #244779;
            margin-bottom: 25px;
        ">
            <h1 style="color: white; margin-bottom: 8px;">
                📝 AI Quiz Generator
            </h1>
            <p style="color: #B8C9E5; font-size: 16px; margin-bottom: 0;">
                Test your understanding with quizzes generated from
                your study materials.
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.subheader("Create Your Quiz")

    with st.container(border=True):

        topic = st.text_input(
            "What topic do you want to practice?",
            placeholder="e.g. Supervised Learning",
            key="quiz_topic"
        )

        if st.button(
            "✨ Generate Quiz",
            type="primary",
            use_container_width=True
        ):

            if not topic.strip():

                st.warning("Please enter a topic.")

            else:

                with st.spinner("Creating your personalized quiz..."):

                    try:

                        response = requests.post(
                            "http://127.0.0.1:8000/quiz",
                            json={"topic": topic},
                            timeout=120
                        )

                        response.raise_for_status()

                        result = response.json()

                        st.session_state.quiz_result = result
                        st.session_state.quiz_attempt_id = str(uuid.uuid4())
                        st.session_state.quiz_answers = {}
                        st.session_state.quiz_submitted = False

                        st.rerun()

                    except requests.exceptions.RequestException as e:

                        st.error(f"Quiz generation failed: {e}")

    if "quiz_result" in st.session_state:

        quiz_data = st.session_state.quiz_result["quiz"]

        questions = parse_quiz(quiz_data)

        if not questions:

            st.error("Could not parse the generated quiz.")

        else:

            if "quiz_attempt_id" not in st.session_state:
                st.session_state.quiz_attempt_id = str(uuid.uuid4())

            if "quiz_submitted" not in st.session_state:
                st.session_state.quiz_submitted = False

            if "quiz_answers" not in st.session_state:
                st.session_state.quiz_answers = {}

            st.divider()

            st.subheader("Your Assessment")

            col1, col2 = st.columns(2)

            with col1:
                st.metric("Total Questions", len(questions))

            with col2:
                answered = len(st.session_state.quiz_answers)
                st.metric("Questions Answered", answered)

            st.progress(answered / len(questions))

            st.caption(
                "Select one answer for each question. "
                "You can submit when you're ready."
            )

            for i, question in enumerate(questions):

                with st.container(border=True):

                    st.markdown(f"### Question {i + 1}")

                    st.write(question["question"])

                    options = [
                        f"{letter}) {text}"
                        for letter, text in question["options"]
                    ]

                    selected = st.radio(
                        "Choose your answer:",
                        options,
                        key=(
                            f"quiz_{st.session_state.quiz_attempt_id}_{i}"
                        ),
                        index=None,
                        disabled=st.session_state.quiz_submitted
                    )

                    if selected:
                        st.session_state.quiz_answers[i] = selected[0]

                    if st.session_state.quiz_submitted:

                        user_answer = st.session_state.quiz_answers.get(i)
                        correct_answer = question["correct_answer"]

                        if user_answer == correct_answer:

                            st.success("✓ Correct answer!")

                        elif user_answer is None:

                            st.warning(
                                f"Not answered. Correct answer: "
                                f"{correct_answer}"
                            )

                        else:

                            st.error(
                                f"Incorrect. Correct answer: "
                                f"{correct_answer}"
                            )

                        st.markdown("**Explanation**")
                        st.write(question["explanation"])

            st.divider()

            if not st.session_state.quiz_submitted:

                if st.button(
                    "Submit Quiz",
                    type="primary",
                    use_container_width=True
                ):

                    st.session_state.quiz_submitted = True
                    st.rerun()

            else:

                score = sum(
                    1
                    for i, question in enumerate(questions)
                    if st.session_state.quiz_answers.get(i)
                    == question["correct_answer"]
                )

                percentage = (score / len(questions)) * 100

                st.markdown("## 🏆 Quiz Results")

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("Score", f"{score}/{len(questions)}")

                with col2:
                    st.metric("Accuracy", f"{percentage:.1f}%")

                with col3:
                    st.metric(
                        "Unanswered",
                        len(questions) - answered
                    )

                st.progress(percentage / 100)

                if percentage == 100:

                    st.success(
                        "Excellent! You answered every question correctly."
                    )

                elif percentage >= 70:

                    st.success(
                        "Good work! You have a strong understanding of this topic."
                    )

                elif percentage >= 40:

                    st.warning(
                        "You're making progress. Review the explanations "
                        "to strengthen your understanding."
                    )

                else:

                    st.error(
                        "This topic needs more practice. Review your "
                        "study materials and try again."
                    )

                
                if st.button(
                    "🔄 Generate Another Quiz",
                    use_container_width=True
                ):

                    with st.spinner("Generating another quiz..."):

                        try:

                            response = requests.post(
                                "http://127.0.0.1:8000/quiz",
                                json={"topic": st.session_state.quiz_topic},
                                timeout=120
                            )

                            response.raise_for_status()

                            result = response.json()

                            st.session_state.quiz_result = result
                            st.session_state.quiz_attempt_id = str(uuid.uuid4())
                            st.session_state.quiz_answers = {}
                            st.session_state.quiz_submitted = False

                            st.rerun()

                        except requests.exceptions.RequestException as e:

                            st.error(f"Quiz generation failed: {e}")


# ---------------- FLASHCARDS ----------------

elif page == "Flashcards":

    st.markdown("""
        <div style="
            background: linear-gradient(120deg, #101D38, #1D4ED8);
            padding: 28px;
            border-radius: 14px;
            margin-bottom: 25px;
        ">
            <h1 style="color: white; margin-bottom: 8px;">
                🗂️ Flashcard Generator
            </h1>
            <p style="color: #DBEAFE; margin-bottom: 0;">
                Turn your study materials into interactive revision cards.
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("### Create Your Flashcards")
    st.caption("Enter a topic to generate question-and-answer cards from your study materials.")

    topic = st.text_input(
        "What topic do you want to study?",
        placeholder="e.g. Supervised Learning",
        key="flashcard_topic"
    )

    if st.button("✨ Generate Flashcards", use_container_width=True):

        if not topic.strip():

            st.warning("Please enter a topic.")

        else:

            with st.spinner("Creating your flashcards..."):

                try:
                    response = requests.post(
                        "http://127.0.0.1:8000/flashcards",
                        json={"topic": topic},
                        timeout=120
                    )

                    response.raise_for_status()

                    result = response.json()

                    st.session_state.flashcard_result = result

                except requests.exceptions.RequestException as e:

                    st.error(f"Flashcard generation failed: {e}")

    if "flashcard_result" in st.session_state:

        st.divider()

        st.markdown("### Your Flashcards")

        flashcard_text = st.session_state.flashcard_result["flashcards"]

        pattern = re.compile(
            r"Card\s+\d+\s*:\s*"
            r"Question:\s*(.*?)\s*"
            r"Answer:\s*(.*?)(?=\s*Card\s+\d+\s*:|\s*$)",
            re.DOTALL
        )

        cards = pattern.findall(flashcard_text)

        if not cards:

            st.error("Could not parse the generated flashcards.")

        else:

            col1, col2 = st.columns(2)

            with col1:
                st.metric("Total Flashcards", len(cards))

            with col2:
                st.metric("Study Topic", topic if topic else "Generated")

            st.info("Select a flashcard to reveal its answer.")

            for i, (question, answer) in enumerate(cards):

                with st.container(border=True):

                    st.markdown(f"**CARD {i + 1}**")

                    st.markdown(
                        f"<div style='font-size:18px; font-weight:600; "
                        f"padding:12px 0;'>{question.strip()}</div>",
                        unsafe_allow_html=True
                    )

                    with st.expander("Reveal Answer"):

                        st.markdown("**Answer**")
                        st.write(answer.strip())


# ---------------- STUDY PLAN ----------------

elif page == "Study Plan":

    st.markdown("""
        <div style="
            background: linear-gradient(120deg, #101D38, #1D4ED8);
            padding: 28px;
            border-radius: 14px;
            margin-bottom: 25px;
        ">
            <h1 style="color: white; margin-bottom: 8px;">
                📅 Study Plan Generator
            </h1>
            <p style="color: #DBEAFE; margin-bottom: 0;">
                Build a structured learning roadmap powered by AI.
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("### Customize Your Learning Plan")
    st.caption("Choose a topic and duration to create your personalized study schedule.")

    col1, col2 = st.columns([2, 1])

    with col1:

        topic = st.text_input(
            "What do you want to learn?",
            placeholder="e.g. Machine Learning",
            key="study_plan_topic"
        )

    with col2:

        days = st.number_input(
            "Study duration (days)",
            min_value=1,
            max_value=30,
            value=7,
            step=1
        )

    if st.button("✨ Generate Study Plan", use_container_width=True):

        if not topic.strip():

            st.warning("Please enter a topic.")

        else:

            with st.spinner("Building your study roadmap..."):

                try:
                    response = requests.post(
                        "http://127.0.0.1:8000/study-plan",
                        json={
                            "topic": topic,
                            "days": int(days)
                        },
                        timeout=120
                    )

                    response.raise_for_status()

                    result = response.json()

                    st.session_state.study_plan_result = result
                    st.session_state.study_plan_topic_generated = topic
                    st.session_state.study_plan_days_generated = int(days)

                except requests.exceptions.RequestException as e:

                    st.error(f"Study plan generation failed: {e}")

    if "study_plan_result" in st.session_state:

        st.divider()

        st.markdown("### Your Learning Roadmap")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Learning Topic",
                st.session_state.study_plan_topic_generated
            )

        with col2:
            st.metric(
                "Total Duration",
                f"{st.session_state.study_plan_days_generated} Days"
            )

        study_plan_result = st.session_state.study_plan_result

        study_plan = study_plan_result["study_plan"]
        source_mode = study_plan_result.get(
            "source_mode",
            "Source not identified"
        )

        with st.container(border=True):

            if source_mode == "PDF + General Knowledge":

                st.success("📚 Source: Uploaded PDFs + General Knowledge")

            elif source_mode == "General Knowledge":

                st.info("🌐 Source: General Knowledge")

            else:

                st.caption(f"Study plan source: {source_mode}")

            st.markdown(study_plan)


# ---------------- CONCEPT & ANSWER HELP ----------------


elif page == "Concept & Answer Help":

    st.markdown("""
        <div style="
            background: linear-gradient(120deg, #101D38, #1D4ED8);
            padding: 28px;
            border-radius: 14px;
            margin-bottom: 25px;
        ">
            <h1 style="color: white; margin-bottom: 8px;">
                💡 Concept & Answer Help
            </h1>
            <p style="color: #DBEAFE; margin-bottom: 0;">
                Understand difficult concepts and learn from your mistakes.
            </p>
        </div>
    """, unsafe_allow_html=True)

    tab1, tab2 = st.tabs([
        "📖 Explain a Concept",
        "🎯 Explain My Mistake"
    ])

    # -------- EXPLAIN CONCEPT --------

    with tab1:

        st.markdown("### Understand Difficult Concepts")

        st.caption(
            "Get clear, structured explanations of topics you're struggling with."
        )

        with st.container(border=True):

            topic = st.text_input(
                "What concept do you want to understand?",
                placeholder="e.g. Supervised Learning",
                key="explain_topic"
            )

            if st.button(
                "✨ Explain Concept",
                use_container_width=True,
                key="explain_concept_button"
            ):

                if not topic.strip():

                    st.warning("Please enter a concept.")

                else:

                    with st.spinner("Preparing your explanation..."):

                        try:
                            response = requests.post(
                                "http://127.0.0.1:8000/explain",
                                json={"topic": topic},
                                timeout=120
                            )

                            response.raise_for_status()

                            result = response.json()

                            st.session_state.explanation_result = result

                        except requests.exceptions.RequestException as e:

                            st.error(f"Explanation failed: {e}")

        if "explanation_result" in st.session_state:

            st.markdown("### Your Explanation")

            with st.container(border=True):

                st.markdown(
                    st.session_state.explanation_result["explanation"]
                )

    # -------- EXPLAIN MISTAKE --------

    with tab2:

        st.markdown("### Learn From Your Mistakes")

        st.caption(
            "Understand why your answer was incorrect and how to improve it."
        )

        with st.container(border=True):

            question = st.text_area(
                "Original Question",
                placeholder="Write the original question here...",
                key="mistake_question"
            )

            student_answer = st.text_area(
                "Your Answer",
                placeholder="Write the answer you submitted...",
                key="mistake_student_answer"
            )

            if st.button(
                "🔍 Analyse My Answer",
                use_container_width=True,
                key="explain_mistake_button"
            ):

                if not question.strip() or not student_answer.strip():

                    st.warning(
                        "Please enter both the question and your answer."
                    )

                else:

                    with st.spinner("Analysing your answer..."):

                        try:
                            response = requests.post(
                                "http://127.0.0.1:8000/mistake",
                                json={
                                    "question": question,
                                    "student_answer": student_answer
                                },
                                timeout=120
                            )

                            response.raise_for_status()

                            result = response.json()

                            st.session_state.mistake_result = result

                        except requests.exceptions.RequestException as e:

                            st.error(f"Error analysing your answer: {e}")

        if "mistake_result" in st.session_state:

            st.markdown("### Your Feedback")

            with st.container(border=True):

                st.markdown(
                    st.session_state.mistake_result["explanation"]
                )



elif page == "Learning History":

    st.markdown("""
        <div style="
            background: linear-gradient(120deg, #101D38, #1D4ED8);
            padding: 28px;
            border-radius: 14px;
            margin-bottom: 25px;
        ">
            <h1 style="color: white; margin-bottom: 8px;">
                📚 Learning History
            </h1>
            <p style="color: #DBEAFE; margin-bottom: 0;">
                Revisit your previous conversations and continue learning.
            </p>
        </div>
    """, unsafe_allow_html=True)

    try:

        response = requests.get(
            "http://127.0.0.1:8000/conversations",
            timeout=60
        )

        response.raise_for_status()

        conversations = response.json().get("conversations", [])

        if conversations:

            st.markdown("### Your Conversations")

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Total Conversations",
                    len(conversations)
                )

            with col2:
                st.metric(
                    "Most Recent Activity",
                    conversations[0]["updated_at"][:10]
                )

            conversation_options = {}

            for index, conversation in enumerate(conversations, start=1):

                thread_id = conversation["thread_id"]
                updated_at = conversation["updated_at"]

                label = (
                    f"Conversation {index}  |  "
                    f"{updated_at[:19].replace('T', ' ')}"
                )

                conversation_options[label] = thread_id

            with st.container(border=True):

                st.markdown("#### Select a Conversation")

                selected_conversation = st.selectbox(
                    "Choose a conversation to view",
                    list(conversation_options.keys()),
                    key="history_conversation_selector"
                )

                selected_thread_id = conversation_options[
                    selected_conversation
                ]

            with st.spinner("Loading conversation history..."):

                history_response = requests.get(
                    f"http://127.0.0.1:8000/history/{selected_thread_id}",
                    timeout=60
                )

                history_response.raise_for_status()

                history = history_response.json().get("history", [])

            st.divider()

            st.markdown("### Conversation Messages")

            if history:

                st.caption(
                    f"Displaying {len(history)} messages from this conversation."
                )

                for message in history:

                    role = message["role"]

                    with st.chat_message(role):

                        if role == "user":
                            st.markdown("**You**")

                        else:
                            st.markdown("**AI Study Assistant**")

                        st.markdown(message["content"])

            else:

                st.info("This conversation has no messages.")

        else:

            with st.container(border=True):

                st.markdown("### No Learning History Yet")

                st.write(
                    "Your conversations will appear here "
                    "once you start interacting with the AI Study Assistant."
                )

                st.info("Start a new conversation from the Chat page.")

    except requests.exceptions.RequestException as e:

        st.error(f"Unable to retrieve learning history: {e}")



# ---------------- DOCUMENT LIBRARY ----------------



elif page == "Document Library":

    st.markdown("""
        <div style="
            background: linear-gradient(120deg, #101C35, #142B50);
            padding: 28px;
            border-radius: 16px;
            border: 1px solid #244779;
            margin-bottom: 25px;
        ">
            <h1 style="color: white; margin-bottom: 8px;">
                📂 Document Library
            </h1>
            <p style="color: #B8C9E5; font-size: 16px; margin-bottom: 0;">
                Manage your study materials and build your personal
                AI-powered knowledge base.
            </p>
        </div>
    """, unsafe_allow_html=True)

    # Fetch registered documents
    try:
        response = requests.get(
            "http://127.0.0.1:8000/documents",
            timeout=10
        )

        response.raise_for_status()

        document_data = response.json()

    except requests.exceptions.RequestException as e:
        st.error(f"Could not load document inventory: {e}")

        document_data = {
            "total_documents": 0,
            "documents": []
        }

    # Display document inventory
    st.divider()

    st.subheader("📚 Your Uploaded Documents")

    documents = document_data["documents"]

    st.metric(
        "Total Registered Documents",
        document_data["total_documents"]
    )

    if documents:

        for document in documents:

            with st.container(border=True):

                col1, col2, col3 = st.columns([3, 1, 1])

                with col1:
                    st.markdown(
                        f"📄 **{document['filename']}**"
                    )

                    st.caption(
                        f"Uploaded: {document['uploaded_at'][:10]}"
                    )

                    file_size_mb = (
                        document["file_size"] / (1024 * 1024)
                    )

                    st.caption(
                        f"File size: {file_size_mb:.2f} MB"
                    )

                with col2:
                    st.metric(
                        "Chunks",
                        document["chunks_added"]
                    )

                with col3:

                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_{document['document_id']}"
                    ):

                        try:

                            response = requests.delete(
                                f"http://127.0.0.1:8000/documents/{document['document_id']}",
                                timeout=30
                            )

                            response.raise_for_status()

                            st.success(
                                f"{document['filename']} deleted successfully."
                            )

                            st.rerun()

                        except requests.exceptions.RequestException as e:

                            st.error(
                                f"Document deletion failed: {e}"
                            )

    else:
        st.info("No documents have been uploaded yet.")

    # Upload section
    st.divider()

    st.subheader("Upload Study Materials")

    st.write(
        "Add PDF documents to make their content searchable "
        "by your AI Study Assistant."
    )

    with st.container(border=True):

        st.markdown("### 📄 Select PDF Documents")

        st.caption(
            "Supported format: PDF · Maximum size: 20 MB per file · "
            "Multiple files supported"
        )

        uploaded_files = st.file_uploader(
            "Choose your study materials",
            type=["pdf"],
            accept_multiple_files=True,
            key="document_uploader",
            max_upload_size=20
        )

        if uploaded_files:

            st.divider()

            st.markdown(
                f"**Selected Documents ({len(uploaded_files)})**"
            )

            total_size = sum(
                file.size for file in uploaded_files
            ) / (1024 * 1024)

            col1, col2 = st.columns(2)

            with col1:
                st.metric("Selected Files", len(uploaded_files))

            with col2:
                st.metric("Total Size", f"{total_size:.2f} MB")

            for file in uploaded_files:

                file_size = file.size / (1024 * 1024)

                st.markdown(
                    f"📄 **{file.name}** "
                    f"<span style='color:#9CA3AF;'>"
                    f"({file_size:.2f} MB)</span>",
                    unsafe_allow_html=True
                )

            st.divider()

            if st.button(
                "⬆️ Upload and Process Documents",
                use_container_width=True,
                type="primary"
            ):

                files_payload = []
                oversized_files = []

                for file in uploaded_files:

                    if file.size > 20 * 1024 * 1024:
                        oversized_files.append(file.name)
                        continue

                    files_payload.append(
                        (
                            "files",
                            (
                                file.name,
                                file.getvalue(),
                                "application/pdf"
                            )
                        )
                    )

                for filename in oversized_files:

                    st.error(
                        f"{filename}: File exceeds the 20 MB limit."
                    )

                if files_payload:

                    with st.spinner(
                        "Uploading documents and building your knowledge base..."
                    ):

                        try:

                            response = requests.post(
                                "http://127.0.0.1:8000/upload",
                                files=files_payload,
                                timeout=300
                            )

                            response.raise_for_status()

                            result = response.json()

                            st.divider()
                            st.subheader("Processing Results")

                            if result["total_uploaded"] > 0:
                                st.success(
                                    "Document processing completed!"
                                )

                            if result["total_failed"] > 0:
                                st.warning(
                                    "Some documents could not be processed."
                                )

                            col1, col2 = st.columns(2)

                            with col1:
                                st.metric(
                                    "Successfully Processed",
                                    result["total_uploaded"]
                                )

                            with col2:
                                st.metric(
                                    "Failed Documents",
                                    result["total_failed"]
                                )

                            if result["uploaded"]:

                                st.markdown(
                                    "### <span style='color:#60A5FA;'>"
                                    "✓ Successful Documents</span>",
                                    unsafe_allow_html=True
                                )

                                for document in result["uploaded"]:

                                    with st.container(border=True):

                                        st.markdown(
                                            f"📄 **{document['filename']}**"
                                        )

                                        st.caption(
                                            f"{document['chunks_added']} "
                                            f"document chunks added to the "
                                            f"knowledge base."
                                        )

                            if result["failed"]:

                                st.markdown("### Failed Documents")

                                for document in result["failed"]:

                                    st.error(
                                        f"{document['filename']}: "
                                        f"{document['error']}"
                                    )

                        except requests.exceptions.RequestException as e:

                            st.error(
                                f"Document upload failed: {e}"
                            )

                        except ValueError:

                            st.error(
                                "The server returned an invalid response."
                            )

        else:

            st.info(
                "No documents selected yet. Choose one or more PDF files "
                "to get started."
            )
