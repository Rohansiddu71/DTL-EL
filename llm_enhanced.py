from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
import streamlit as st
import os
import json
import hashlib
from datetime import datetime
from dotenv import load_dotenv
import cv2
from PIL import Image
import numpy as np
from streamlit_webrtc import webrtc_streamer, VideoProcessorBase, RTCConfiguration
import threading

load_dotenv()

# Configuration
DATA_DIR = "user_data"
USERS_FILE = os.path.join(DATA_DIR, "users.json")
CHATS_DIR = os.path.join(DATA_DIR, "chats")

# Create directories if they don't exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(CHATS_DIR, exist_ok=True)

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

# --- FACIAL EMOTION DETECTION (Optional) ---
class EmotionDetector(VideoProcessorBase):
    """Real-time emotion detection using OpenCV"""
    def __init__(self):
        self.emotion = "neutral"
        self.lock = threading.Lock()
        
    def recv(self, frame):
        img = frame.to_ndarray(format="bgr24")
        
        # Load Haar Cascade for face detection
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        for (x, y, w, h) in faces:
            cv2.rectangle(img, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(img, "Face Detected", (x, y-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
        
        return av.VideoFrame.from_ndarray(img, format="bgr24")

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
if 'show_emotion_detection' not in st.session_state:
    st.session_state.show_emotion_detection = False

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
        </style>
    """, unsafe_allow_html=True)
    
    if not st.session_state.logged_in:
        # Login/Signup Page
        st.markdown('<h1 class="main-title">🧠 Mind Ease</h1>', unsafe_allow_html=True)
        st.markdown('<p class="subtitle">Your Mental Health Companion</p>', unsafe_allow_html=True)
        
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
            st.header("Options")
            
            # Emotion Detection Toggle
            enable_emotion = st.checkbox("Enable Facial Emotion Detection (Experimental)", 
                                        value=st.session_state.show_emotion_detection)
            st.session_state.show_emotion_detection = enable_emotion
            
            st.divider()
            
            # Clear Chat History
            if st.button("Clear Chat History", type="secondary"):
                if st.session_state.get('messages'):
                    clear_user_chats(st.session_state.username)
                    # Reinitialize with system message only
                    st.session_state.messages = [
                        SystemMessage(content=(
                            "You are a gentle, empathetic emotional support assistant. "
                            "Your sole focus is providing comfort to those in need of mental health and sooth. "
                            "RESTRICTION: You must respond in soothing sentences. and it must be limited to all the domains of mental health ONLY "
                            "Always use a calm and supportive tone."
                        ))
                    ]
                    st.success("Chat history cleared!")
                    st.rerun()
            
            st.divider()
            st.caption(f"Account: {st.session_state.username}")
            st.caption(f"Session started: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        
        # Emotion Detection Panel (if enabled)
        if st.session_state.show_emotion_detection:
            st.info("📷 Facial emotion detection is experimental and requires webcam access")
            try:
                import av
                webrtc_ctx = webrtc_streamer(
                    key="emotion-detection",
                    video_processor_factory=EmotionDetector,
                    rtc_configuration=RTCConfiguration({"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}),
                    media_stream_constraints={"video": True, "audio": False},
                )
            except ImportError:
                st.warning("Emotion detection requires additional packages. Install with: pip install streamlit-webrtc av")
        
        # Initialize or load messages
        if "messages" not in st.session_state:
            # Try to load existing chat history
            existing_chats = load_user_chats(st.session_state.username)
            if existing_chats:
                st.session_state.messages = existing_chats
                st.info("Previous conversation loaded!")
            else:
                # Initialize with system message
                st.session_state.messages = [
                    SystemMessage(content=(
                        "You are a gentle, empathetic emotional support assistant. "
                        "Your sole focus is providing comfort to those in need of mental health and sooth. "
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
        if prompt := st.chat_input("How are you feeling today?"):
            # Add user message
            st.session_state.messages.append(HumanMessage(content=prompt))
            with st.chat_message("user"):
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
