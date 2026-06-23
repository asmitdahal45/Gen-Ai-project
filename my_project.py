import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from pypdf import PdfReader

# -----------------------------
# ENV
# -----------------------------
load_dotenv()

groq_key = os.getenv("GROQ_API_KEY")

if not groq_key:
    st.error("Missing GROQ_API_KEY in .env")
    st.stop()

client = Groq(api_key=groq_key)


# -----------------------------
# GROQ FUNCTION
# -----------------------------
def ask_groq(messages):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages
    )
    return response.choices[0].message.content


# -----------------------------
# PDF LOADER
# -----------------------------
def extract_pdf(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


# -----------------------------
# STREAMLIT SETUP
# -----------------------------
st.set_page_config(page_title="AI Study Brain PRO", layout="wide")
st.title("🧠 AI STUDY BRAIN PRO (ChatGPT Style)")


# -----------------------------
# SESSION STATE
# -----------------------------
if "pdf_text" not in st.session_state:
    st.session_state.pdf_text = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# -----------------------------
# SIDEBAR UPLOAD
# -----------------------------
st.sidebar.header("📄 Upload PDF")
file = st.sidebar.file_uploader("Upload PDF", type=["pdf"])

if file:
    st.session_state.pdf_text = extract_pdf(file)
    st.sidebar.success("PDF Loaded 🧠")


# -----------------------------
# ACTION SELECTOR
# -----------------------------
mode = st.sidebar.selectbox(
    "Choose Mode",
    ["Chat", "Summary", "MCQs", "Flashcards", "Explain"]
)


# -----------------------------
# CHECK PDF
# -----------------------------
if not st.session_state.pdf_text:
    st.warning("Upload a PDF first 📄")
    st.stop()


pdf_context = st.session_state.pdf_text[:12000]


# -----------------------------
# CHAT MODE (WITH MEMORY)
# -----------------------------
if mode == "Chat":
    st.header("💬 Chat with PDF")

    user_input = st.chat_input("Ask anything from your PDF...")

    if user_input:

        st.session_state.chat_history.append(
            {"role": "user", "content": user_input}
        )

        messages = [
            {"role": "system", "content": "You are a helpful AI study assistant."},
            {"role": "system", "content": f"PDF CONTENT:\n{pdf_context}"}
        ] + st.session_state.chat_history

        response = ask_groq(messages)

        st.session_state.chat_history.append(
            {"role": "assistant", "content": response}
        )

    # display chat
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])


# -----------------------------
# SUMMARY MODE
# -----------------------------
elif mode == "Summary":
    st.header("✍️ Smart Summary")

    if st.button("Generate Summary"):
        prompt = [
            {"role": "system", "content": "Summarize clearly and simply."},
            {"role": "user", "content": pdf_context}
        ]

        st.write(ask_groq(prompt))


# -----------------------------
# MCQ MODE
# -----------------------------
elif mode == "MCQs":
    st.header("🎯 MCQ Generator")

    if st.button("Generate MCQs"):
        prompt = [
            {"role": "system", "content": "Create MCQs with answers."},
            {"role": "user", "content": pdf_context}
        ]

        st.write(ask_groq(prompt))


# -----------------------------
# FLASHCARDS
# -----------------------------
elif mode == "Flashcards":
    st.header("🧾 Flashcards")

    if st.button("Generate Flashcards"):
        prompt = [
            {"role": "system", "content": "Create flashcards Q&A format."},
            {"role": "user", "content": pdf_context}
        ]

        st.write(ask_groq(prompt))


# -----------------------------
# EXPLAIN MODE
# -----------------------------
elif mode == "Explain":
    st.header("🧠 Explain Anything")

    topic = st.text_input("Enter topic")

    if topic and st.button("Explain"):
        prompt = [
            {"role": "system", "content": "Explain in very simple terms."},
            {"role": "user", "content": f"{topic}\n\nPDF:\n{pdf_context}"}
        ]

        st.write(ask_groq(prompt))