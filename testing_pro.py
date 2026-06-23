import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from pypdf import PdfReader

# -----------------------------
# LOAD ENV
# -----------------------------
load_dotenv()

groq_key = os.getenv("GROQ_API_KEY")

if not groq_key:
    st.error("❌ GROQ_API_KEY missing in .env file")
    st.stop()

client = Groq(api_key=groq_key)


# -----------------------------
# GROQ FUNCTION (WITH SYSTEM CONTEXT)
# -----------------------------
def ask_groq_chat(messages):
    """
    Passes the entire message history to Groq for a true 
    conversational experience, just like ChatGPT.
    """
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.7,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error communicating with Groq: {e}"


def ask_groq_single(prompt):
    """Helper for one-off tasks like summary, MCQs, etc."""
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a smart AI study assistant."},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error communicating with Groq: {e}"


# -----------------------------
# PDF TEXT EXTRACTION
# -----------------------------
def extract_pdf_text(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


# -----------------------------
# STREAMLIT UI & CONFIG
# -----------------------------
st.set_page_config(page_title="AI Study Brain", layout="wide")
st.title("🧠 AI STUDY BRAIN (Groq Powered)")

# Initialize persistent session states
if "pdf_text" not in st.session_state:
    st.session_state.pdf_text = None
if "current_action" not in st.session_state:
    st.session_state.current_action = "chat"  # Default to Chat mode
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []  # Stores full list of message dicts


# -----------------------------
# SIDEBAR - UPLOAD PDF
# -----------------------------
uploaded_file = st.sidebar.file_uploader("Upload PDF", type=["pdf"])

if uploaded_file:
    st.sidebar.success("Uploaded!")
    if st.session_state.pdf_text is None:
        st.session_state.pdf_text = extract_pdf_text(uploaded_file)

# Safeguard if PDF is not uploaded
if not uploaded_file:
    st.session_state.pdf_text = None
    st.session_state.chat_history = []
    st.warning("📄 Please upload a PDF first to begin.")
    st.stop()


# -----------------------------
# NAVIGATION BUTTONS (CHOOSE ACTION)
# -----------------------------
st.subheader("Choose Action")
col1, col2, col3, col4, col5 = st.columns(5)

if col1.button("💬 Chat", use_container_width=True):
    st.session_state.current_action = "chat"
if col2.button("✍️ Summary", use_container_width=True):
    st.session_state.current_action = "summary"
if col3.button("🎯 MCQs", use_container_width=True):
    st.session_state.current_action = "mcqs"
if col4.button("🧾 Flashcards", use_container_width=True):
    st.session_state.current_action = "flashcards"
if col5.button("🧠 Explain", use_container_width=True):
    st.session_state.current_action = "explain"

st.markdown("---")


# -----------------------------
# DYNAMIC ROUTING
# -----------------------------

# --- 1. CHATGPT MODE ---
if st.session_state.current_action == "chat":
    st.header("💬 Chat with PDF")
    
    # Render existing conversation history (ChatGPT look)
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.write(message["content"])
            
    # Floating chat input box at the bottom
    if user_query := st.chat_input("Ask a question about your PDF..."):
        
        # Display user message instantly
        with st.chat_message("user"):
            st.write(user_query)
            
        # Append to session state history
        st.session_state.chat_history.append({"role": "user", "content": user_query})
        
        # Construct the context-aware payload for ChatGPT behavior
        # We supply the PDF context as a system rule alongside previous dialogue
        pdf_context = f"You are a helpful AI assistant. Use this document context to answer questions: {st.session_state.pdf_text[:12000]}"
        
        api_messages = [{"role": "system", "content": pdf_context}] + st.session_state.chat_history
        
        # Display assistant bubble with thinking spinner
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                ai_response = ask_groq_chat(api_messages)
                st.write(ai_response)
                
        # Append AI response to session history
        st.session_state.chat_history.append({"role": "assistant", "content": ai_response})


# --- 2. SUMMARY MODE ---
elif st.session_state.current_action == "summary":
    st.header("✍️ Summary")
    with st.spinner("Generating summary..."):
        prompt = f"Summarize this PDF:\n\n{st.session_state.pdf_text[:12000]}"
        st.write(ask_groq_single(prompt))


# --- 3. MCQs MODE ---
elif st.session_state.current_action == "mcqs":
    st.header("🎯 MCQs")
    with st.spinner("Generating MCQs..."):
        prompt = f"Create 10 MCQs with answers:\n\n{st.session_state.pdf_text[:12000]}"
        st.write(ask_groq_single(prompt))


# --- 4. FLASHCARDS MODE ---
elif st.session_state.current_action == "flashcards":
    st.header("🧾 Flashcards")
    with st.spinner("Generating flashcards..."):
        prompt = f"Create flashcards (Q&A format):\n\n{st.session_state.pdf_text[:12000]}"
        st.write(ask_groq_single(prompt))


# --- 5. EXPLAIN MODE ---
elif st.session_state.current_action == "explain":
    st.header("🧠 Simple Explanation")
    topic = st.text_input("Enter the topic from the PDF you want simplified:")
    if topic:
        with st.spinner("Simplifying..."):
            prompt = f"Explain in very simple terms:\n\nTopic: {topic}\n\nContext:\n{st.session_state.pdf_text[:12000]}"
            st.write(ask_groq_single(prompt))