import hashlib
import os
import tempfile

import streamlit as st
from google import genai


TASKS = [
    "Explain Topic",
    "Summarize Notes",
    "Generate Quiz",
    "Generate Flashcards",
    "Make Study Plan",
]
LANGUAGES = ["English", "Arabic"]
LEVELS = ["Beginner", "Intermediate", "Advanced"]
MODEL_NAME = "gemini-3.5-flash"
SPEED_MODES = {
    "Fast": {
        "max_output_tokens": 900,
        "instruction": "Keep the answer short, direct, and focused. Start with the useful answer immediately.",
    },
    "Balanced": {
        "max_output_tokens": 1500,
        "instruction": "Give a clear answer with enough detail, but avoid unnecessary repetition.",
    },
    "Detailed": {
        "max_output_tokens": 2800,
        "instruction": "Give a deeper study-focused answer with examples and revision notes.",
    },
}


st.set_page_config(
    page_title="Study Assistant",
    page_icon="👻",
    layout="wide",
    initial_sidebar_state="expanded",
)


def init_session_state():
    defaults = {
        "input_reset_key": 0,
        "sidebar_reset_key": 0,
        "messages": [],
        "uploaded_file_cache": {},
    }

    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def reset_input_area(reset_sidebar=False):
    st.session_state.input_reset_key += 1

    if reset_sidebar:
        st.session_state.sidebar_reset_key += 1


def inject_styles():
    st.markdown(
        """
        <style>
            .block-container {
                max-width: 980px;
                padding-top: 2rem;
                padding-bottom: 7.5rem;
            }

            [data-testid="stSidebar"] {
                border-left: 1px solid rgba(15, 23, 42, 0.08);
            }

            .app-subtitle {
                color: #475569;
                font-size: 1.02rem;
                line-height: 1.7;
                margin-bottom: 1rem;
            }

            .app-title {
                align-items: center;
                color: #f8fafc;
                display: flex;
                font-size: clamp(2.7rem, 6vw, 4.8rem);
                font-weight: 800;
                gap: 0.75rem;
                letter-spacing: 0;
                line-height: 1.05;
                margin: 0 0 1rem;
            }

            .app-title-icon {
                font-size: 0.78em;
                line-height: 1;
            }

            .guide-box {
                background: #ffffff;
                border: 1.5px dashed #64748b;
                border-radius: 8px;
                box-shadow: 0 12px 36px rgba(15, 23, 42, 0.07);
                margin: 2rem auto 1.7rem;
                max-width: 860px;
                padding: 1.45rem 1.6rem;
            }

            .guide-box h3 {
                color: #0f172a;
                font-size: 1.2rem;
                margin: 0 0 0.75rem;
            }

            .guide-grid {
                display: grid;
                gap: 1.5rem;
                grid-template-columns: 1fr 1fr;
            }

            .guide-panel {
                min-width: 0;
            }

            .guide-panel-ar {
                border-left: 1px solid #e2e8f0;
                padding-left: 1.5rem;
                text-align: right;
            }

            .guide-panel-en {
                text-align: left;
            }

            .guide-box ol {
                color: #334155;
                line-height: 1.9;
                margin: 0;
                padding-inline-start: 1.25rem;
            }

            .guide-box li {
                margin-bottom: 0.25rem;
            }

            .result-meta {
                color: #64748b;
                font-size: 0.9rem;
                margin-bottom: 0.65rem;
            }

            div[data-testid="stChatInput"] {
                max-width: 900px;
                margin: 0 auto;
            }

            @media (max-width: 760px) {
                .guide-grid {
                    grid-template-columns: 1fr;
                }

                .guide-panel-ar {
                    border-left: 0;
                    border-top: 1px solid #e2e8f0;
                    padding-left: 0;
                    padding-top: 1.25rem;
                }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


init_session_state()
inject_styles()


@st.cache_resource
def get_gemini_client(api_key):
    return genai.Client(api_key=api_key)


api_key = st.secrets.get("GEMINI_API_KEY", "")
client = get_gemini_client(api_key) if api_key else None


st.markdown(
    """
    <h1 class="app-title">
        <span class="app-title-icon">🎓</span>
        <span>Study Assistant</span>
    </h1>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    """
    <p class="app-subtitle">
        I'm here to "شعبولي" the topics as you say 😂<br>
        and to save you from "زنقة ليالي الامتحان"
    </p>
    """,
    unsafe_allow_html=True,
)


sidebar_key = st.session_state.sidebar_reset_key
task = st.sidebar.selectbox(
    "Choose a task:",
    TASKS,
    key=f"task_{sidebar_key}",
)

language = st.sidebar.selectbox(
    "Response language:",
    LANGUAGES,
    key=f"language_{sidebar_key}",
)

level = st.sidebar.selectbox(
    "Student level:",
    LEVELS,
    key=f"level_{sidebar_key}",
)

response_speed = st.sidebar.selectbox(
    "Response speed:",
    list(SPEED_MODES.keys()),
    key=f"speed_{sidebar_key}",
)


st.markdown(
    """
    <div class="guide-box">
        <div class="guide-grid">
            <div class="guide-panel guide-panel-en" dir="ltr">
                <h3>Best way to use it</h3>
                <ol>
                    <li>Choose the task, response language, level, and speed from the sidebar.</li>
                    <li>Tell me your name, year, and subject first, then write your question or attach your file.</li>
                </ol>
            </div>
            <div class="guide-panel guide-panel-ar" dir="rtl">
                <h3>أفضل طريقة تستخدمه بيها</h3>
                <ol>
                    <li>اختار نوع المساعدة، لغة الرد، مستواك، وسرعة الإجابة من الشريط الجانبي.</li>
                    <li>ابدأ عرّفني باسمك، فرقتك، والمادة اللي محتاج فيها مساعدة، وبعدها اكتب السؤال أو ارفق الملف.</li>
                </ol>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


def build_prompt(selected_task, selected_language, selected_level, selected_speed, user_text):
    speed_instruction = SPEED_MODES[selected_speed]["instruction"]

    base_prompt = f"""
You are an AI Study Assistant for engineering students.

Student level: {selected_level}
Response language: {selected_language}
Response speed mode: {selected_speed}

Rules:
- Be clear and organized.
- Use headings and bullet points.
- Make the answer useful for studying.
- If the uploaded file/image is unclear, explain what is missing.
- Provide examples and explanations that are easy to understand.
- {speed_instruction}
"""

    if selected_task == "Explain Topic":
        task_prompt = """
Explain the topic or uploaded material in a simple educational way.
Use examples and divide the explanation into clear sections.
Start with the explanation, then examples, then a summary, then check the student's understanding.
"""

    elif selected_task == "Summarize Notes":
        task_prompt = """
Summarize the study material in a very short way and include practical examples.
Extract:
- Key points
- Important definitions
- Final revision notes
- Current trends related to the topic
"""

    elif selected_task == "Generate Quiz":
        task_prompt = """
Create 10 multiple-choice questions from the study material.
Each question must include:
- 4 options
- The correct answer
- An explanation
"""

    elif selected_task == "Generate Flashcards":
        task_prompt = """
Create 10 flashcards from the study material.
Use this format:

Flashcard 1
Question:
Answer:
"""

    elif selected_task == "Make Study Plan":
        task_prompt = """
Create a practical study plan based on the topic or uploaded material.
Divide it into days or study sessions.
"""

    else:
        task_prompt = "Analyze the material and help the student understand it."

    return f"""
{base_prompt}

Task:
{task_prompt}

Student text:
{user_text}
"""


def get_gemini_file_type(mime_type):
    if mime_type == "application/pdf":
        return "document"

    if mime_type.startswith("image/"):
        return "image"

    return None


def upload_file_to_gemini(uploaded_file):
    mime_type = uploaded_file.type

    if get_gemini_file_type(mime_type) is None:
        return None

    file_bytes = uploaded_file.getvalue()
    file_hash = hashlib.sha256(file_bytes).hexdigest()
    cache_key = f"{uploaded_file.name}:{mime_type}:{file_hash}"

    if cache_key in st.session_state.uploaded_file_cache:
        return st.session_state.uploaded_file_cache[cache_key]

    file_extension = uploaded_file.name.split(".")[-1]

    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file_extension}") as temp_file:
        temp_file.write(file_bytes)
        temp_file_path = temp_file.name

    try:
        gemini_file = client.files.upload(file=temp_file_path)
        st.session_state.uploaded_file_cache[cache_key] = gemini_file
        return gemini_file
    finally:
        os.remove(temp_file_path)


def normalize_chat_value(chat_value):
    if isinstance(chat_value, str):
        return chat_value.strip(), []

    text = (chat_value.text or "").strip()
    files = list(chat_value.files or [])
    return text, files


def render_user_message(content, file_names=None):
    with st.chat_message("user", avatar="🎓"):
        if content:
            st.markdown(content)
        if file_names:
            st.caption(f'Attached files: {", ".join(file_names)}')


def render_assistant_message(content):
    with st.chat_message("assistant", avatar="👻"):
        st.markdown(content)


def render_chat_history():
    for message in st.session_state.messages:
        if message["role"] == "user":
            render_user_message(message.get("content", ""), message.get("files", []))
        else:
            render_assistant_message(message.get("content", ""))


def generate_response(user_text, uploaded_files):
    prompt = build_prompt(task, language, level, response_speed, user_text)
    contents = [prompt]
    generation_config = {
        "max_output_tokens": SPEED_MODES[response_speed]["max_output_tokens"],
        "temperature": 0.35,
        "top_p": 0.85,
    }

    if uploaded_files:
        for uploaded_file in uploaded_files:
            gemini_file = upload_file_to_gemini(uploaded_file)

            if gemini_file:
                contents.append(gemini_file)
            else:
                st.warning(f"Unsupported file type: {uploaded_file.name}")

    result_placeholder = st.empty()
    full_response = ""

    for chunk in client.models.generate_content_stream(
        model=MODEL_NAME,
        contents=contents,
        config=generation_config,
    ):
        chunk_text = getattr(chunk, "text", None) or ""
        if not chunk_text:
            continue

        full_response += chunk_text
        result_placeholder.markdown(full_response)

    return full_response


result_area = st.container()

chat_value = st.chat_input(
    "اكتب سؤالك هنا أو ارفق PDF / صورة...",
    key=f"study_chat_{st.session_state.input_reset_key}",
    accept_file="multiple",
    file_type=["pdf", "png", "jpg", "jpeg", "webp"],
    max_upload_size=20,
)


if chat_value:
    user_text, uploaded_files = normalize_chat_value(chat_value)
    uploaded_file_names = [uploaded_file.name for uploaded_file in uploaded_files]

    if not user_text and not uploaded_files:
        st.warning("Please type a topic or upload a file first.")
    elif client is None:
        st.error("Gemini API key is missing. Add GEMINI_API_KEY to .streamlit/secrets.toml.")
    else:
        with result_area:
            render_chat_history()
            render_user_message(user_text, uploaded_file_names)

            try:
                with st.chat_message("assistant", avatar="👻"):
                    with st.spinner("Generating your study material..."):
                        result = generate_response(user_text, uploaded_files)

                st.session_state.messages.append(
                    {
                        "role": "user",
                        "content": user_text,
                        "files": uploaded_file_names,
                    }
                )
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": result,
                    }
                )

                reset_input_area(reset_sidebar=bool(uploaded_files))
                st.rerun()

            except Exception as e:
                st.error("Something went wrong.")
                st.write(e)
else:
    with result_area:
        render_chat_history()
