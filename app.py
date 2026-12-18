import streamlit as st
import time
import os

from google import genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv(override=True)

API_KEY = os.getenv("GEMINI_API_KEY")

# Streamlit page configuration
st.set_page_config(
    page_title="Gemini AI Chatbot",
    page_icon="🤖",
    layout="centered"
)

# Application title
st.title("🤖 Gemini AI Chatbot")

st.caption("Your personal AI assistant powered by Google Gemini")

# Check API key
if not API_KEY:
    st.error("Gemini API key not found. Please check your .env file.")
    st.stop()

# Initialize Gemini client
client = genai.Client(api_key=API_KEY)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar
with st.sidebar:
    st.title("⚙️ Settings")

    st.write("Gemini AI Assistant")

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")

    st.write("Features:")
    st.write("✅ AI-powered responses")
    st.write("✅ Conversation history")
    st.write("✅ Automatic error handling")
    st.write("✅ Gemini AI integration")

    st.markdown("---")

    st.caption("Powered by Google Gemini")

# Display previous conversations
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Function to generate Gemini response
def generate_response(conversation):

    for attempt in range(3):

        try:

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=conversation
            )

            return response.text

        except Exception as e:

            error_message = str(e)

            # Handle temporary server errors
            if "503" in error_message or "UNAVAILABLE" in error_message:

                if attempt < 2:
                    time.sleep(3)
                    continue

                return "⚠️ Gemini servers are currently busy. Please try again in a few minutes."

            # Handle API rate limits
            elif "429" in error_message:

                return "⚠️ API request limit reached. Please try again later."

            # Handle invalid API key
            elif "401" in error_message or "403" in error_message:

                return "❌ API key is invalid or access is denied. Please check your API key."

            # Handle other errors
            else:

                return f"❌ Something went wrong: {error_message}"

    return "⚠️ Unable to generate a response. Please try again."


# Chat input
user_input = st.chat_input("Ask me anything...")

if user_input:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Prepare conversation history for Gemini
    conversation = []

    for msg in st.session_state.messages:

        role = "user" if msg["role"] == "user" else "model"

        conversation.append({
            "role": role,
            "parts": [
                {"text": msg["content"]}
            ]
        })

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("🤔 Gemini is thinking..."):

            answer = generate_response(conversation)

            st.markdown(answer)

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })


# Footer
st.markdown("---")

st.markdown(
    "<center>Made with ❤️ using Python, Streamlit & Google Gemini</center>",
    unsafe_allow_html=True
)