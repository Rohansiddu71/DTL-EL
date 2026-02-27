# Emotion-Aware Mental Health Chatbot Setup Guide

## 🎭 How Emotion Detection Works as Input

This version uses **DeepFace** to detect your facial emotions and automatically adds that context to your messages. The AI becomes aware of your emotional state!

### How It Works:

```
1. You enable emotion detection in the sidebar
2. You capture your face with the camera
3. AI detects your emotion (happy, sad, angry, fear, surprise, disgust, neutral)
4. When you type a message, your emotion is added as context
5. The AI responds with appropriate empathy based on your emotion
```

### Example Flow:

**You type:** "I had a rough day at work"

**Camera detects:** Sad (85% confidence)

**What the AI receives:** 
```
[User's detected facial emotion: sad (85.0% confidence)] I had a rough day at work
```

**AI responds with:** More empathetic, gentle response acknowledging your sadness

---

## 🚀 Installation & Setup

### Step 1: Install Dependencies

```bash
pip install -r requirements_emotion.txt
```

**Note:** This will install DeepFace and TensorFlow, which may take a few minutes.

### Step 2: Set Up Environment Variables

Create a `.env` file:

```env
HF_TOKEN=your_huggingface_token
HF_MODEL=openai/gpt-oss-120b
```

### Step 3: Run the Application

```bash
streamlit run llm_emotion_aware.py
```

---

## 📖 Usage Guide

### 1. **Login/Signup**
   - Create an account or login
   - Your emotions and chats are saved per user

### 2. **Enable Emotion Detection**
   - Toggle "Enable Emotion Detection" in the sidebar
   - You'll see a camera interface appear

### 3. **Capture Your Emotion**
   - Click the camera button
   - Position your face in frame
   - Capture the photo
   - AI analyzes your facial expression in 1-2 seconds

### 4. **See Your Emotion**
   - Detected emotion appears with emoji and confidence score
   - View detailed breakdown of all emotions detected

### 5. **Chat with Context**
   - Type your message normally
   - Your emotion is automatically added as context
   - AI responds with appropriate empathy
   - You can recapture emotions anytime

---

## 🎯 Emotion Detection Features

### Supported Emotions:
- 😊 **Happy** - Joy, contentment
- 😢 **Sad** - Sorrow, melancholy
- 😠 **Angry** - Frustration, irritation
- 😨 **Fear** - Anxiety, worry
- 😲 **Surprise** - Shock, amazement
- 🤢 **Disgust** - Aversion, displeasure
- 😐 **Neutral** - Calm, balanced

### How Context is Added:

**If confidence > 30%:**
```
[User's detected facial emotion: sad (75.0% confidence)] Your message here
```

**If confidence < 30%:**
```
Your message here (no emotion context added)
```

---

## 💡 Tips for Best Results

### Camera Setup:
- ✅ Face the camera directly
- ✅ Ensure good lighting (natural light is best)
- ✅ Keep face centered in frame
- ✅ Remove glasses if possible (can affect detection)
- ✅ Neutral background helps

### When to Recapture:
- Your mood changes during conversation
- You want more accurate emotion context
- First capture wasn't clear
- Lighting changes

### Privacy:
- 🔒 Images are **NOT stored** anywhere
- 🔒 Only emotion data (text) is kept
- 🔒 All processing happens locally
- 🔒 You can disable anytime

---

## 🔧 Advanced Configuration

### Adjusting Emotion Sensitivity

In the code, you can adjust when emotion context is added:

```python
# Current: Only add if confidence > 30%
if emotion_data['confidence'] < 30:
    return user_message

# More sensitive: Add if confidence > 20%
if emotion_data['confidence'] < 20:
    return user_message

# Less sensitive: Only add if very confident (> 50%)
if emotion_data['confidence'] < 50:
    return user_message
```

### Customizing System Prompt

The AI is instructed to respond to emotions in the system message:

```python
SystemMessage(content=(
    "You are a gentle, empathetic emotional support assistant. "
    "When you receive emotion context (e.g., '[User's detected facial emotion: sad]'), "
    "acknowledge their emotional state naturally and respond with appropriate empathy."
))
```

You can customize this to change how the AI interprets emotions.

---

## 🐛 Troubleshooting

### Error: "No module named 'deepface'"
```bash
pip install deepface tensorflow
```

### Error: "Could not detect face"
**Solutions:**
- Improve lighting
- Get closer to camera
- Remove obstructions (hands, glasses)
- Try again with neutral expression

### Camera not working
**Solutions:**
- Check browser permissions (allow camera access)
- Try different browser (Chrome/Firefox recommended)
- Ensure no other app is using camera
- Run on `localhost` or `HTTPS`

### Slow emotion detection
**Normal:** First run downloads AI model (~100MB)
**After:** Should take 1-2 seconds per detection

### Wrong emotion detected
- Try capturing again with clearer expression
- Ensure good lighting
- The system shows confidence % - low confidence means uncertain
- You can still chat normally, emotion context is optional

---

## 📊 Understanding the Results

### Emotion Confidence Scores:

- **80-100%**: Very confident detection
- **60-80%**: Good detection
- **40-60%**: Moderate detection
- **20-40%**: Low confidence (context may not be added)
- **0-20%**: Very uncertain (no context added)

### Detailed Breakdown:

When you expand "See detailed emotion breakdown", you see all 7 emotions scored:

```
Happy: 85.2%      ← Dominant emotion
Neutral: 10.3%
Surprise: 2.1%
Sad: 1.5%
Fear: 0.5%
Angry: 0.3%
Disgust: 0.1%
```

---

## 🔐 Security & Privacy

### What's Stored:
- ✅ Your username (hashed password)
- ✅ Chat messages with emotion context (text only)
- ✅ Detected emotion labels and confidence scores

### What's NOT Stored:
- ❌ Your photos/images
- ❌ Webcam video
- ❌ Facial features or biometric data
- ❌ Any image files

### Data Location:
```
user_data/
├── users.json              # User accounts
└── chats/
    └── username_chats.json # Chat history (text only)
```

---

## 🆚 Comparison: With vs Without Emotion Detection

### Without Emotion Detection:
```
You: "I'm feeling overwhelmed"
AI: "I understand feeling overwhelmed can be difficult. What's on your mind?"
```

### With Emotion Detection (Sad detected):
```
You: "I'm feeling overwhelmed"
[Detected: Sad - 78%]
AI: "I can sense you're feeling sad and overwhelmed right now. That must be really hard. 
     I'm here to listen. Would you like to talk about what's weighing on you?"
```

The AI provides more targeted, empathetic responses!

---

## 🚀 Next Steps

1. **Run the app:** `streamlit run llm_emotion_aware.py`
2. **Create account:** Sign up with username/password
3. **Enable detection:** Toggle in sidebar
4. **Capture emotion:** Use camera to detect your mood
5. **Start chatting:** Your emotions guide the conversation

---

## 📞 Support

### Common Questions:

**Q: Does this replace therapy?**
A: No, this is a support tool, not professional therapy.

**Q: Is my data private?**
A: Yes, everything runs locally. No data sent to external servers except LLM API calls.

**Q: Can I use without camera?**
A: Yes! Toggle off emotion detection and use normally.

**Q: How accurate is emotion detection?**
A: DeepFace is ~65-70% accurate. Use confidence scores as a guide.

**Q: Can multiple people use this?**
A: Yes! Each user has separate account, chats, and emotion data.

---

## 🎓 Technical Details

### Libraries Used:
- **DeepFace**: Facial emotion recognition
- **TensorFlow**: Deep learning backend
- **OpenCV**: Image processing
- **Streamlit**: Web interface
- **LangChain**: LLM integration

### Emotion Detection Model:
- Pre-trained on facial expression datasets
- Detects 7 basic emotions
- Real-time processing (1-2 seconds)
- No training needed

---

**Made with 💙 for emotion-aware mental health support**
