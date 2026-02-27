# Mind Ease - Mental Health Support Chatbot

An empathetic mental health support chatbot with user authentication and conversation history.

## ✨ New Features

### 1. **User Authentication**
- Secure login/signup system
- Password hashing for security
- Individual user accounts

### 2. **Chat History Persistence**
- Conversations automatically saved per user
- Resume previous conversations when logging back in
- Clear chat history option

### 3. **Session Management**
- Secure logout functionality
- Chat statistics in sidebar
- User-specific data storage

### 4. **Optional Facial Emotion Detection** (Advanced Version Only)
- Real-time webcam emotion detection
- Toggleable feature
- Experimental (requires additional setup)

## 📁 Files Included

1. **llm_simple.py** - Recommended version without facial detection
2. **llm_enhanced.py** - Full version with facial emotion detection (experimental)
3. **requirements_simple.txt** - Dependencies for simple version
4. **requirements.txt** - All dependencies including webcam features

## 🚀 Quick Start

### Option 1: Simple Version (Recommended)

```bash
# Install dependencies
pip install -r requirements_simple.txt

# Create .env file with your credentials
echo "HF_TOKEN=your_token_here" > .env
echo "HF_MODEL=openai/gpt-oss-120b" >> .env

# Run the app
streamlit run llm_simple.py
```

### Option 2: Enhanced Version (With Facial Detection)

```bash
# Install all dependencies
pip install -r requirements.txt

# Create .env file
echo "HF_TOKEN=your_token_here" > .env
echo "HF_MODEL=openai/gpt-oss-120b" >> .env

# Run the enhanced app
streamlit run llm_enhanced.py
```

## 🔧 Configuration

Create a `.env` file in the project directory:

```env
HF_TOKEN=your_huggingface_token_here
HF_MODEL=openai/gpt-oss-120b
```

## 📊 Data Storage

The app creates a `user_data` directory with:
- `users.json` - User credentials (hashed passwords)
- `chats/` - Individual chat histories per user

**Security Note**: Passwords are hashed using SHA-256. For production, consider using stronger hashing like bcrypt.

## 🎯 Features Breakdown

### Authentication System
- Signup with username/password
- Login validation
- Secure password hashing
- Session state management

### Chat Persistence
- Automatic save after each message
- Load previous conversations on login
- Clear chat history option
- User-specific storage

### User Interface
- Clean, modern design
- Sidebar with statistics and controls
- Responsive layout
- Helpful tooltips and info sections

### Mental Health Focus
- Empathetic, supportive tone
- Focus on mental health topics
- Soothing conversation style
- Professional boundaries

## 🔐 Security Considerations

Current implementation:
- ✅ Password hashing (SHA-256)
- ✅ User isolation
- ✅ Session management

For production deployment, consider:
- Use bcrypt or Argon2 for password hashing
- Add rate limiting
- Implement HTTPS
- Add CSRF protection
- Consider database instead of JSON files
- Add password reset functionality
- Implement 2FA

## 📱 Facial Emotion Detection (Optional)

The enhanced version includes experimental facial emotion detection:

**Requirements:**
- Webcam access
- Additional packages: `streamlit-webrtc`, `av`, `opencv-python-headless`

**Note:** This feature is experimental and may not work in all environments.

## 🛠️ Troubleshooting

### Issue: "Module not found"
```bash
pip install -r requirements_simple.txt
```

### Issue: Can't access webcam (Enhanced version)
- Use the simple version instead, OR
- Check browser permissions for webcam access
- Ensure you're using HTTPS or localhost

### Issue: Chat history not saving
- Check if `user_data/chats/` directory exists
- Verify write permissions

## 📝 Usage Tips

1. **First Time**: Create an account via the "Sign Up" tab
2. **Returning User**: Login with your credentials
3. **Privacy**: Each user's conversations are completely separate
4. **Fresh Start**: Use "Clear Chat History" in sidebar to reset
5. **Safety**: This is a support tool, not a replacement for professional help

## 🚀 Future Enhancements

Potential improvements:
- Database integration (PostgreSQL/MongoDB)
- Export chat history
- Mood tracking over time
- Crisis resources integration
- Multi-language support
- Voice input/output
- Mobile app version

## 📄 License

This is an educational project. Please ensure compliance with relevant healthcare and data privacy regulations if deploying in production.

## 🤝 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the code comments
3. Ensure all dependencies are installed

## ⚠️ Disclaimer

This chatbot is designed for emotional support and general mental health discussions. It is **NOT** a substitute for professional mental health care. If you're experiencing a mental health crisis, please contact:

- **Emergency Services**: 911 (US) or your local emergency number
- **Suicide Prevention Lifeline**: 988 (US)
- **Crisis Text Line**: Text HOME to 741741

---

Made with 💙 for mental health support
