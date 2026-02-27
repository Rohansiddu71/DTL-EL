from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
import streamlit as st
import os
import json
import hashlib
from datetime import datetime
from dotenv import load_dotenv
import cv2
import numpy as np
from deepface import DeepFace
import threading
import time
from PIL import Image

load_dotenv()

# Configuration
DATA_DIR = "user_data"
USERS_FILE = os.path.join(DATA_DIR, "users.json")
CHATS_DIR = os.path.join(DATA_DIR, "chats")

# Create directories if they don't exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(CHATS_DIR, exist_ok=True)

# Global variable for detected emotion
current_emotion = {"emotion": "neutral", "confidence": 0.0, "timestamp": None}

# --- HELPER FUNCTIONS ---
def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    """Load users from JSON file"""
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_users(users):
    """Save users to JSON file"""
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)

def get_user_chat_file(username):
    """Get the chat history file path for a user"""
    return os.path.join(CHATS_DIR, f"{username}_chats.json")

def load_user_chats(username):
    """Load chat history for a specific user"""
    chat_file = get_user_chat_file(username)
    if os.path.exists(chat_file):
        with open(chat_file, 'r') as f:
            data = json.load(f)
            # Convert back to LangChain message objects
            messages = []
            for msg in data:
                if msg['type'] == 'system':
                    messages.append(SystemMessage(content=msg['content']))
                elif msg['type'] == 'human':
                    messages.append(HumanMessage(content=msg['content']))
                elif msg['type'] == 'ai':
                    messages.append(AIMessage(content=msg['content']))
            return messages
    return None

def save_user_chats(username, messages):
    """Save chat history for a specific user"""
    chat_file = get_user_chat_file(username)
    # Convert LangChain messages to serializable format
    data = []
    for msg in messages:
        if isinstance(msg, SystemMessage):
            data.append({'type': 'system', 'content': msg.content})
        elif isinstance(msg, HumanMessage):
            data.append({'type': 'human', 'content': msg.content})
        elif isinstance(msg, AIMessage):
            data.append({'type': 'ai', 'content': msg.content})
    
    with open(chat_file, 'w') as f:
        json.dump(data, f, indent=2)

def clear_user_chats(username):
    """Clear chat history for a user"""
    chat_file = get_user_chat_file(username)
    if os.path.exists(chat_file):
        os.remove(chat_file)

# --- EMOTION DETECTION FUNCTIONS ---
def detect_emotion_from_image(image):
    """
    Detect emotion from an image using DeepFace
    Returns: dict with emotion, confidence, and all emotions
    """
    try:
        # Analyze the face
        result = DeepFace.analyze(image, actions=['emotion'], enforce_detection=False)
        
        # DeepFace returns a list, get the first face
        if isinstance(result, list):
            result = result[0]
        
        dominant_emotion = result['dominant_emotion']
        emotions = result['emotion']
        confidence = emotions[dominant_emotion]
        
        return {
            'emotion': dominant_emotion,
            'confidence': confidence,
            'all_emotions': emotions
        }
    except Exception as e:
        return {
            'emotion': 'neutral',
            'confidence': 0.0,
            'all_emotions': {},
            'error': str(e)
        }

def get_emotion_emoji(emotion):
    """Return an emoji for the detected emotion"""
    emotion_emojis = {
        'happy': '😊',
        'sad': '😢',
        'angry': '😠',
        'fear': '😨',
        'surprise': '😲',
        'disgust': '🤢',
        'neutral': '😐'
    }
    return emotion_emojis.get(emotion.lower(), '😐')

def enhance_prompt_with_emotion(user_message, emotion_data):
    """
    Enhance the user's message with emotion context
    This helps the AI understand the user's emotional state
    """
    if emotion_data['emotion'] == 'neutral' or emotion_data['confidence'] < 30:
        # Don't add emotion context if uncertain
        return user_message
    
    emotion = emotion_data['emotion']
    confidence = emotion_data['confidence']
    
    # Create emotion context
    emotion_context = f"[User's detected facial emotion: {emotion} ({confidence:.1f}% confidence)] "
    
    return emotion_context + user_message

# --- AUTHENTICATION FUNCTIONS ---
def signup(username, password):
    """Register a new user"""
    users = load_users()
    if username in users:
        return False, "Username already exists"
    
    users[username] = {
        'password': hash_password(password),
        'created_at': datetime.now().isoformat()
    }
    save_users(users)
    return True, "Account created successfully!"

def login(username, password):
    """Authenticate a user"""
    users = load_users()
    if username not in users:
        return False, "Username not found"
    
    if users[username]['password'] == hash_password(password):
        return True, "Login successful!"
    return False, "Incorrect password"

# --- INITIALIZE LLM ---
model_id = os.getenv("HF_MODEL")
access_token = os.getenv("HF_TOKEN")

llm_endpoint = HuggingFaceEndpoint(
    repo_id=model_id,
    huggingfacehub_api_token=access_token
)

llmhg = ChatHuggingFace(llm=llm_endpoint)

# --- SESSION STATE INITIALIZATION ---
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = None
if 'current_emotion' not in st.session_state:
    st.session_state.current_emotion = {'emotion': 'neutral', 'confidence': 0.0}
if 'emotion_detection_enabled' not in st.session_state:
    st.session_state.emotion_detection_enabled = False

# --- MAIN APP ---
def main():
    st.set_page_config(page_title="Mind Ease", page_icon="🧠", layout="wide")
    
    # Custom CSS
    st.markdown("""
        <style>
        .main-title {
            font-size: 3rem;
            color: #4A90E2;
            text-align: center;
            margin-bottom: 1rem;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 2rem;
        }
        .emotion-badge {
            padding: 10px 20px;
            border-radius: 20px;
            font-size: 1.2rem;
            text-align: center;
            margin: 10px 0;
        }
        .stButton>button {
            width: 100%;
        }
        </style>
    """, unsafe_allow_html=True)
    
    if not st.session_state.logged_in:
        # Login/Signup Page
        st.markdown('<h1 class="main-title">🧠 Mind Ease</h1>', unsafe_allow_html=True)
        st.markdown('<p class="subtitle">Your Emotion-Aware Mental Health Companion</p>', unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["Login", "Sign Up"])
        
        with tab1:
            st.subheader("Welcome Back!")
            login_username = st.text_input("Username", key="login_user")
            login_password = st.text_input("Password", type="password", key="login_pass")
            
            if st.button("Login", type="primary"):
                if login_username and login_password:
                    success, message = login(login_username, login_password)
                    if success:
                        st.session_state.logged_in = True
                        st.session_state.username = login_username
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
                else:
                    st.warning("Please enter username and password")
        
        with tab2:
            st.subheader("Create New Account")
            signup_username = st.text_input("Choose Username", key="signup_user")
            signup_password = st.text_input("Choose Password", type="password", key="signup_pass")
            signup_confirm = st.text_input("Confirm Password", type="password", key="signup_confirm")
            
            if st.button("Sign Up", type="primary"):
                if signup_username and signup_password and signup_confirm:
                    if signup_password != signup_confirm:
                        st.error("Passwords don't match!")
                    elif len(signup_password) < 6:
                        st.error("Password must be at least 6 characters")
                    else:
                        success, message = signup(signup_username, signup_password)
                        if success:
                            st.success(message)
                            st.info("You can now login with your credentials")
                        else:
                            st.error(message)
                else:
                    st.warning("Please fill all fields")
    
    else:
        # Chat Interface (User is logged in)
        col1, col2 = st.columns([3, 1])
        with col1:
            st.title(f"🧠 Mind Ease - Welcome, {st.session_state.username}!")
        with col2:
            if st.button("Logout", type="secondary"):
                # Save current chat before logout
                if 'messages' in st.session_state:
                    save_user_chats(st.session_state.username, st.session_state.messages)
                st.session_state.logged_in = False
                st.session_state.username = None
                if 'messages' in st.session_state:
                    del st.session_state.messages
                st.rerun()
        
        # Sidebar options
        with st.sidebar:
            st.header("💭 Chat Options")
            
            # Emotion Detection Toggle
            emotion_enabled = st.toggle(
                "🎭 Enable Emotion Detection",
                value=st.session_state.emotion_detection_enabled,
                help="Use your webcam to detect emotions and provide context to the AI"
            )
            st.session_state.emotion_detection_enabled = emotion_enabled
            
            if emotion_enabled:
                st.info("📸 Emotion detection is active. The AI can sense your emotional state!")
            
            st.divider()
            
            # Current Emotion Display
            if st.session_state.current_emotion['confidence'] > 0:
                emotion = st.session_state.current_emotion['emotion']
                confidence = st.session_state.current_emotion['confidence']
                emoji = get_emotion_emoji(emotion)
                
                st.markdown(f"### Current Emotion")
                st.markdown(f"<div class='emotion-badge'>{emoji} {emotion.capitalize()} ({confidence:.1f}%)</div>", 
                           unsafe_allow_html=True)
            
            st.divider()
            
            # Chat statistics
            if 'messages' in st.session_state:
                message_count = len([m for m in st.session_state.messages if isinstance(m, HumanMessage)])
                st.metric("Messages Sent", message_count)
            
            st.divider()
            
            # Clear Chat History
            if st.button("🗑️ Clear Chat History", type="secondary"):
                if st.session_state.get('messages'):
                    clear_user_chats(st.session_state.username)
                    # Reinitialize with system message only
                    st.session_state.messages = [
                        SystemMessage(content=(
                            "You are a gentle, empathetic emotional support assistant. "
                            "Your sole focus is providing comfort to those in need of mental health and sooth. "
                            "When you receive emotion context (e.g., '[User's detected facial emotion: sad]'), "
                            "acknowledge their emotional state naturally and respond with appropriate empathy. "
                            "RESTRICTION: You must respond in soothing sentences. and it must be limited to all the domains of mental health ONLY "
                            "Always use a calm and supportive tone."
                        ))
                    ]
                    st.success("Chat history cleared!")
                    st.rerun()
            
            st.divider()
            
            # User info
            st.caption(f"👤 Account: {st.session_state.username}")
            st.caption(f"🕐 Session: {datetime.now().strftime('%H:%M')}")
            
            st.divider()
            
            # Help section
            with st.expander("ℹ️ How Emotion Detection Works"):
                st.write("""
                **Emotion-Aware Support:**
                
                1. Enable emotion detection above
                2. Capture your face using the camera
                3. The AI detects: happy, sad, angry, fear, surprise, disgust, neutral
                4. Your emotion is added as context to your messages
                5. The AI responds with appropriate empathy
                
                *Your images are NOT stored - only emotion data is used.*
                """)
        
        # Emotion Detection Panel (if enabled)
        if st.session_state.emotion_detection_enabled:
            st.markdown("---")
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.subheader("📷 Emotion Detection")
                
                # Camera input
                camera_photo = st.camera_input("Capture your current emotion", key="emotion_camera")
                
                if camera_photo is not None:
                    # Convert to image
                    image = Image.open(camera_photo)
                    img_array = np.array(image)
                    
                    # Detect emotion
                    with st.spinner("Analyzing your emotion..."):
                        emotion_result = detect_emotion_from_image(img_array)
                        
                        if 'error' not in emotion_result:
                            st.session_state.current_emotion = emotion_result
                            
                            # Display results
                            st.success(f"Detected: {get_emotion_emoji(emotion_result['emotion'])} **{emotion_result['emotion'].capitalize()}** ({emotion_result['confidence']:.1f}% confidence)")
                            
                            # Show all emotions
                            with st.expander("See detailed emotion breakdown"):
                                for emotion, score in sorted(emotion_result['all_emotions'].items(), key=lambda x: x[1], reverse=True):
                                    st.progress(score/100, text=f"{emotion.capitalize()}: {score:.1f}%")
                        else:
                            st.warning("Could not detect face clearly. Please try again with better lighting.")
            
            with col2:
                st.subheader("💡 Tips")
                st.info("""
                - Look directly at camera
                - Good lighting helps
                - Neutral expression if unsure
                - Recapture anytime
                """)
            
            st.markdown("---")
        
        # Initialize or load messages
        if "messages" not in st.session_state:
            # Try to load existing chat history
            existing_chats = load_user_chats(st.session_state.username)
            if existing_chats:
                st.session_state.messages = existing_chats
                st.info("✨ Previous conversation loaded!")
            else:
                # Initialize with system message
                st.session_state.messages = [
                    SystemMessage(content=(
                        "You are a gentle, empathetic emotional support assistant. "
                        "Your sole focus is providing comfort to those in need of mental health and sooth. "
                        "When you receive emotion context (e.g., '[User's detected facial emotion: sad]'), "
                        "acknowledge their emotional state naturally and respond with appropriate empathy. "
                        "RESTRICTION: You must respond in soothing sentences. and it must be limited to all the domains of mental health ONLY "
                        "Always use a calm and supportive tone."
                    ))
                ]
        
        # Display chat messages
        for msg in st.session_state.messages:
            if isinstance(msg, SystemMessage):
                continue
            role = "user" if isinstance(msg, HumanMessage) else "assistant"
            with st.chat_message(role):
                st.markdown(msg.content)
        
        # Chat input
        if prompt := st.chat_input("💬 How are you feeling today?"):
            # Enhance prompt with emotion if detection is enabled and emotion is detected
            final_prompt = prompt
            if st.session_state.emotion_detection_enabled and st.session_state.current_emotion['confidence'] > 0:
                final_prompt = enhance_prompt_with_emotion(prompt, st.session_state.current_emotion)
                
                # Show user what emotion context was added
                if final_prompt != prompt:
                    emotion = st.session_state.current_emotion['emotion']
                    st.caption(f"🎭 Emotion context added: {get_emotion_emoji(emotion)} {emotion}")
            
            # Add user message (store the enhanced version)
            st.session_state.messages.append(HumanMessage(content=final_prompt))
            with st.chat_message("user"):
                # Display original message to user
                st.markdown(prompt)
            
            # Get AI response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    res = llmhg.invoke(st.session_state.messages)
                    st.markdown(res.content)
            
            # Add AI response to history
            st.session_state.messages.append(AIMessage(content=res.content))
            
            # Save chat history after each exchange
            save_user_chats(st.session_state.username, st.session_state.messages)

if __name__ == "__main__":
    main()
