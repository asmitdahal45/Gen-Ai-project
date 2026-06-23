import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

# -----------------------------
# LOAD API KEY
# -----------------------------
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("Missing GROQ_API_KEY in .env file")
    st.stop()

client = Groq(api_key=api_key)


# -----------------------------
# GROQ FUNCTION
# -----------------------------
def ask_ai(prompt):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are a helpful career guidance counselor."},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content


# -----------------------------
# UI SETUP
# -----------------------------
st.set_page_config(page_title="AI Career Bot", layout="centered")

st.title("🎯 AI Career Guidance Bot")
st.write("Get personalized career advice powered by AI")


# -----------------------------
# INPUT FORM
# -----------------------------
name = st.text_input("👤 Your Name")
interest = st.text_input("💡 Your Interests (e.g. AI, medicine, business, design)")
subject = st.text_input("📚 Your Favorite Subjects")
goal = st.text_input("🏆 What do you want to become?")


# -----------------------------
# BUTTON
# -----------------------------
if st.button("Get Career Plan 🚀"):

    if not interest:
        st.warning("Please enter your interests")
    else:
        prompt = f"""
        Student Details:
        Name: {name}
        Interests: {interest}
        Favorite Subjects: {subject}
        Goal: {goal}

        Give:
        1. Best career options
        2. Skills needed
        3. Roadmap (step by step)
        4. Beginner advice
        5. Motivation message
        """

        result = ask_ai(prompt)

        st.success("🎯 Your Career Plan")
        st.write(result)


# -----------------------------
# EXTRA SECTION
# -----------------------------
st.markdown("---")
st.info("💡 Tip: Try different interests like AI, doctor, designer, business etc.")