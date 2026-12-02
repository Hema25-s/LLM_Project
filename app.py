
import streamlit as st
from dotenv import load_dotenv
from google import genai
import os

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Gemini AI Chatbot",
    page_icon="🤖",
    layout="centered"
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# App title
st.title("🤖 Gemini AI Chatbot")
st.write("Ask anything and get responses from Google Gemini AI.")

# Get API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("GEMINI_API_KEY is missing from the .env file.")
    st.stop()

# Initialize Gemini client
client = genai.Client(api_key=api_key)


# Generate response
def generate_response(question):

    try:
        models = client.models.list()

        model_names = [
            model.name.replace("models/", "")
            for model in models
        ]

        preferred_models = [
            "gemini-3.5-flash-lite",
            "gemini-3.5-flash"
        ]

        for model_name in preferred_models:

            if model_name not in model_names:
                continue

            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=question
                )

                if response.text:
                    return response.text

            except Exception as error:
                st.warning(f"{model_name} failed: {error}")

        return "Sorry, none of the preferred Gemini models generated a response."

    except Exception as error:
        return f"Gemini API Error: {error}"


# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input
user_question = st.chat_input("Ask me anything...")

if user_question:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):
        st.markdown(user_question)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("Gemini is thinking..."):

            ai_response = generate_response(user_question)

        st.markdown(ai_response)

    # Save AI response
    st.session_state.messages.append({
        "role": "assistant",
        "content": ai_response
    })


# Sidebar
with st.sidebar:

    st.title("⚙️ Settings")

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    st.write("Powered by Google Gemini AI 🚀")
