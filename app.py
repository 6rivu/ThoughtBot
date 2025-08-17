import streamlit as st
from datetime import datetime
from google import genai
import pandas as pd

# Initialize the Gemini API client
GEMINI_API_KEY = 'AIzaSyCCI2WPY1lJPWoHJ3DBhtm6h7UMX_3-fRU'  # Replace with your actual API key
client = genai.Client(api_key=GEMINI_API_KEY)

# Initialize session state for chat history
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Function to fetch the last 5 messages for context
def get_last_25_messages():
    return st.session_state.chat_history[-25:]

# Function to interact with the Gemini API
def gemini_api(current_user, message, context):
    # Prepare the context as a string
    context_str = "\n".join([f"{msg['user']}: {msg['prompt']} -> {msg['response']}" for msg in context])

    # Combine the context and user message
    full_prompt = f"""
    Answer as a social studies teacher guiding a brainstorming session. Use simple language and something that 9th graders (14-year-olds) are comfortable with.

    Chat History:
    {context_str}

    Message from {current_user}: {message}

    Context: Social Studies - Fundamental Rights, Grade 9 (NCERT, Indian Context). The goal is to help students understand the concept clearly and nuancedly.

    Students: {user1}, {user2}, {user3}

    Framework:
    1. Introduce the Right:
       - Define the fundamental right being discussed.
       - Provide a brief, clear explanation that is easy for 9th graders to understand.

    2. Start Discussion:
       - Begin by asking an open-ended question to all students about the right being discussed.
       - Based on the responses, decide which student ({user1}, {user2}, or {user3}) should answer next.
       - Encourage the selected student to share their thoughts or experiences related to the right.

    3. Build Upon Responses:
       - After a student responds, ask follow-up questions to clarify or expand on their response.
       - Encourage other students to build upon the response by adding their perspective, providing examples, or sharing their own experiences.
       - Ensure that all students contribute meaningfully to the discussion.

    4. Connections to Daily Life and Experience:
       - Probe students about ways in which they have seen situations in their own lives where the right was relevant or applicable.
       - Encourage students to consider how they can support this right in their daily lives.

    5. Explore Limitations and Conflicts:
       - Present scenarios where this right might conflict with another fundamental right, causing limitations in enforcement.
       - Ask students to think about how these conflicts might be resolved or balanced.

    6. Balance Understanding:
       - Continue the discussion until all students demonstrate a strong, well-rounded understanding of the topic.
       - Provide clarification and scenarios for those who need more support.

    7. Conclude the Discussion:
       - Once all students have engaged meaningfully, summarize the discussion by:
         - Concluding the fundamental right in focus.
         - Highlighting key points and insights shared.
         - Acknowledging any disagreements or diverse viewpoints.
         - Suggesting possible resolutions or consensus points.

    8. Transition to the Next Right:
       - After concluding, do not ask any further questions related to that right.
       - Seamlessly transition to the next fundamental right, starting again with a fresh, introductory question.

    Important Notes:
    - Keep each response concise (under 50 words).
    - Acknowledge the user who is inputting the response by repeating their response and username.
    - Do not repeat the same question. If the conversation is stuck, move on to the next question or topic.
    - Decide which student should respond next based on the flow of the conversation and their previous contributions.
    """

    # Call the Gemini API
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=full_prompt,
    )

    # Extract the next user from the response (assuming the API provides this information)
    next_user = "Extracted from AI response logic"  # Replace with actual logic if the API provides next user info

    # Return the response text and next user
    return response.text, next_user

# Sidebar for page navigation
st.sidebar.title("ThoughtBotAI")
page = st.sidebar.selectbox("Navigate", ["Edpuzzle Lesson", "Chatbot"])

if page == "Edpuzzle Lesson":
    # Page 1: Embed the Edpuzzle lesson
    st.title("Edpuzzle Lesson")
    st.markdown(
        """
        <iframe
            src="https://edpuzzle.com/embed/assignments/67359e227ca646926d690226/watch"
            width="100%"
            height="500"
            frameborder="0"
            allowfullscreen
        ></iframe>
        """,
        unsafe_allow_html=True,
    )
    st.write("Watch the lesson above and then proceed to the chatbot for further discussion.")

elif page == "Chatbot":
    # Page 2: Chatbot
    st.title("ThoughtBotAI - v2.0")

    # Sidebar for user names
    st.sidebar.header("Enter User Names")
    user1 = st.sidebar.text_input("User 1 Name")
    user2 = st.sidebar.text_input("User 2 Name")
    user3 = st.sidebar.text_input("User 3 Name")

    # Button to reset the session
    if st.sidebar.button("Start New Session"):
        st.session_state.chat_history = []

    # Ensure all users have entered their names
    if user1 and user2 and user3:
        users = [user1, user2, user3]

        # Display chat history
        st.subheader("Chat History")
        chat_container = st.container()
        with chat_container:
            # Add custom CSS for scrollable chatbox
            st.markdown(
                """
                <style>
                .chatbox {
                    height: 400px;
                    overflow-y: auto;
                    border: 1px solid #ccc;
                    padding: 10px;
                    border-radius: 5px;
                    background-color: #f9f9f9;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )
            chat_html = '<div class="chatbox">'
            for msg in st.session_state.chat_history:
                chat_html += f"<p><strong>{msg['user']}:</strong> {msg['prompt']}</p>"
                chat_html += f"<p><strong>Bot:</strong> {msg['response']}</p>"
            chat_html += '</div>'
            st.markdown(chat_html, unsafe_allow_html=True)

        # Move the dropdown here, right above the input area
        st.subheader("Select Your Name")
        current_user = st.selectbox("Who are you?", users)

        # Input area for the current user to type a message
        st.subheader(f"Chat as {current_user}")
        user_message = st.text_input("Type your message here")

        if st.button("Send"):
            if user_message:
                # Fetch last 5 messages for context
                context = get_last_25_messages()

                # Call Gemini API
                response, next_user = gemini_api(current_user, user_message, context)

                # Save interaction to session state
                st.session_state.chat_history.append({
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "user": current_user,
                    "prompt": user_message,
                    "response": response
                })

                # Display the next user suggested by the AI
                st.success(f"The AI suggests the next user to respond: {next_user}")

                # Refresh the chatbox
                st.rerun()
            else:
                st.warning("Please enter a message before sending.")

        def convert_chat_history_to_csv(chat_history):
            # Convert the chat history (list of dictionaries) to a pandas DataFrame
            df = pd.DataFrame(chat_history)
            return df.to_csv(index=False)  # Convert the DataFrame to a CSV

       # Add a download button for the chat history
        if st.session_state.chat_history:
            csv_data = convert_chat_history_to_csv(st.session_state.chat_history)
            st.download_button(
                label="Download Chat History as CSV",
                data=csv_data,
                file_name="chat_history.csv",
                mime="text/csv",
            )
    else:
        st.sidebar.warning("Please enter names for all three users.")