# 🚀 SmartGuide - Quick Start Guide

## ⚡ Get Started in 5 Minutes!

### 1. 🐍 Check Python Installation
```bash
python --version
# Should show Python 3.8 or higher
```

### 2. 📦 Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. 🔥 Firebase Setup (One-time)
1. Go to [console.firebase.google.com](https://console.firebase.google.com)
2. Create a new project
3. Enable Firestore Database
4. Enable Authentication (Email/Password + Google)
5. Download service account key (JSON file)
6. Update Firebase config in `app.py` (lines 20-30)

### 4. 🚀 Run the Application
```bash
python app.py
```

### 5. 🌐 Access Your Application
- **Website**: http://localhost:5000
- **Login**: http://localhost:5000/login
- **Admin**: http://localhost:5000/admin

## 🎯 Test the Key Features

### 🤖 AI Chatbot with Chain of Thought
1. Go to http://localhost:5000/login
2. Create an account or login
3. Click "AI Chat" in the dashboard
4. Ask: "Help me plan a tech conference for 200 people"
5. Watch the AI use Chain of Thought reasoning!

### 🎪 Event Planning
1. Click "Create Event" in dashboard
2. Use "AI Generate Event" for instant planning
3. Test multi-event planning
4. Try event replanning features

### 🌍 Multilingual Support
- Ask questions in English, Hindi, or Marathi
- The AI responds in your preferred language
- All features work in all supported languages

## 🔧 Troubleshooting

### Common Issues & Solutions

#### ❌ "Firebase not initialized"
- Check your Firebase service account key
- Verify Firestore and Authentication are enabled

#### ❌ "Port 5000 already in use"
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Mac/Linux
lsof -ti:5000 | xargs kill -9
```

#### ❌ "Module not found"
```bash
pip install -r requirements.txt
```

#### ❌ "Permission denied"
- Run as administrator (Windows)
- Use `sudo` (Mac/Linux)

## 📱 Features to Test

### ✅ Core Functionality
- [ ] User registration and login
- [ ] AI chatbot conversations
- [ ] Chain of Thought reasoning
- [ ] Event creation and management
- [ ] Multi-event planning
- [ ] Event replanning

### ✅ Advanced Features
- [ ] Multilingual support (EN/HI/MR)
- [ ] Emotional intelligence
- [ ] Conflict detection
- [ ] Custom cursor animations
- [ ] Mobile responsiveness

### ✅ Admin Features
- [ ] Admin panel access
- [ ] User management
- [ ] System analytics
- [ ] Event oversight

## 🎨 Customization

### Change AI Personality
Edit `app.py` around line 2331 in `generate_contextual_response()` function

### Add New Languages
1. Add language code to `cot_templates` in `generate_chain_of_thought_response()`
2. Add responses to `responses` in `generate_contextual_response()`
3. Update UI elements in templates

### Modify Event Planning Logic
Edit functions in `app.py`:
- `generate_replanning_suggestions()` - Event improvement logic
- `apply_replanning_changes()` - Change implementation
- `notify_participants_of_changes()` - Notification system

## 🚀 Production Deployment

### Heroku (Recommended for beginners)
```bash
# Install Heroku CLI
heroku create your-app-name
git add .
git commit -m "Initial commit"
git push heroku main
```

### Railway
1. Connect your GitHub repository
2. Railway auto-deploys on push
3. Set environment variables in dashboard

### Vercel
1. Import from GitHub
2. Set Python version to 3.8+
3. Deploy automatically

## 📞 Need Help?

### Check These Files First
- `PROJECT_COMPLETE_SUMMARY.md` - Full project overview
- `README.md` - Basic setup instructions
- `SETUP.md` - Detailed configuration guide

### Common Questions

**Q: How do I change the AI's personality?**
A: Edit the response templates in `generate_contextual_response()` function

**Q: Can I add more languages?**
A: Yes! Add new language codes and translations to the response functions

**Q: How do I customize the event planning logic?**
A: Modify the helper functions in `app.py` (lines 2000+)

**Q: Can I deploy this to production?**
A: Absolutely! The app is production-ready with proper security measures

## 🎉 You're Ready!

Your SmartGuide application is now running with:
- ✅ AI-powered event planning
- ✅ Chain of Thought reasoning
- ✅ Multilingual support
- ✅ Comprehensive event management
- ✅ Modern, responsive UI
- ✅ Production-ready security

**Start planning amazing events!** 🎪✨

