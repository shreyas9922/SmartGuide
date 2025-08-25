# 🚀 Full-Stack Website Setup Guide

A complete setup guide for your modern professional website with Python Flask backend and Firebase integration.

## 📋 Prerequisites

- **Python 3.8+** installed on your system
- **Firebase Account** (free tier available)
- **Git** (optional, for version control)
- **Code Editor** (VS Code recommended)

## 🛠️ Installation Steps

### 1. Clone/Download Project
```bash
# If using Git
git clone <your-repository-url>
cd your-project-folder

# Or download and extract the ZIP file
```

### 2. Install Python Dependencies
```bash
# Install all required packages
pip install -r requirements.txt

# Or install individually:
pip install Flask Flask-CORS firebase-admin google-cloud-firestore
```

### 3. Firebase Setup

#### Step 1: Create Firebase Project
1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Click "Create a project" or "Add project"
3. Enter project name (e.g., "my-website-backend")
4. Choose whether to enable Google Analytics (optional)
5. Click "Create project"

#### Step 2: Enable Firestore Database
1. In your Firebase project, go to "Firestore Database"
2. Click "Create database"
3. Choose "Start in test mode" (for development)
4. Select a location close to your users
5. Click "Done"

#### Step 3: Get Service Account Key
1. Go to Project Settings (gear icon)
2. Click "Service accounts" tab
3. Click "Generate new private key"
4. Download the JSON file
5. Rename it to `firebase-key.json` and place it in your project root

#### Step 4: Update Firebase Configuration
1. Open `app.py`
2. Replace the `FIREBASE_CONFIG` with your actual configuration:

```python
# Option 1: Use service account file
import json
with open('firebase-key.json') as f:
    FIREBASE_CONFIG = json.load(f)

# Option 2: Use environment variables (recommended for production)
import os
FIREBASE_CONFIG = {
    "type": "service_account",
    "project_id": os.getenv('FIREBASE_PROJECT_ID'),
    "private_key_id": os.getenv('FIREBASE_PRIVATE_KEY_ID'),
    "private_key": os.getenv('FIREBASE_PRIVATE_KEY').replace('\\n', '\n'),
    "client_email": os.getenv('FIREBASE_CLIENT_EMAIL'),
    "client_id": os.getenv('FIREBASE_CLIENT_ID'),
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "client_x509_cert_url": os.getenv('FIREBASE_CLIENT_X509_CERT_URL')
}
```

### 4. Environment Variables (Optional but Recommended)
Create a `.env` file in your project root:

```env
# Flask Configuration
FLASK_SECRET_KEY=your-super-secret-key-here
FLASK_ENV=development

# Firebase Configuration
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_PRIVATE_KEY_ID=your-private-key-id
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\nYOUR_PRIVATE_KEY\n-----END PRIVATE KEY-----\n"
FIREBASE_CLIENT_EMAIL=firebase-adminsdk-xxxxx@your-project-id.iam.gserviceaccount.com
FIREBASE_CLIENT_ID=your-client-id
FIREBASE_CLIENT_X509_CERT_URL=https://www.googleapis.com/robot/v1/metadata/x509/firebase-adminsdk-xxxxx%40your-project-id.iam.gserviceaccount.com
```

### 5. Run the Application

#### Development Mode
```bash
# Run the Flask application
python app.py

# Or use Flask CLI
export FLASK_APP=app.py
export FLASK_ENV=development
flask run
```

#### Production Mode
```bash
# Using Gunicorn (install with: pip install gunicorn)
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Using Waitress (Windows)
pip install waitress
waitress-serve --host=0.0.0.0 --port=5000 app:app
```

## 🌐 Access Your Website

- **Main Website**: http://localhost:5000
- **Admin Panel**: http://localhost:5000/admin
- **API Endpoints**: http://localhost:5000/api/

## 📱 Features Available

### ✅ Frontend Features
- **Custom Cursor** with smooth animations
- **Responsive Design** for all devices
- **Contact Form** with Firebase storage
- **Newsletter Subscription**
- **Scroll Animations** and parallax effects
- **Mobile Navigation** with hamburger menu

### ✅ Backend Features
- **Flask REST API** with CORS support
- **Firebase Firestore** integration
- **Contact Form Processing**
- **Newsletter Management**
- **Analytics Tracking**
- **Admin Panel** for data management

### ✅ Admin Panel Features
- **Contact Message Management**
- **Subscriber Statistics**
- **Message Status Tracking** (new/read/replied)
- **Delete and Update Operations**
- **Real-time Data Updates**

## 🔧 Configuration Options

### Customizing Colors
Edit `static/styles.css`:
```css
:root {
    --primary-color: #5C6BC0;    /* Your brand color */
    --secondary-color: #FF7043;  /* Accent color */
    --background-color: #F8F9FA; /* Background color */
}
```

### Adding New API Endpoints
In `app.py`, add new routes:
```python
@app.route('/api/your-endpoint', methods=['GET', 'POST'])
def your_endpoint():
    # Your logic here
    return jsonify({'message': 'Success'})
```

### Customizing Content
- **Text Content**: Edit `templates/index.html`
- **Styling**: Modify `static/styles.css`
- **Functionality**: Update `static/script.js`

## 🚀 Deployment Options

### 1. Heroku Deployment
```bash
# Install Heroku CLI
# Create Procfile
echo "web: gunicorn app:app" > Procfile

# Deploy
heroku create your-app-name
git add .
git commit -m "Initial deployment"
git push heroku main
```

### 2. Railway Deployment
1. Connect your GitHub repository
2. Railway will auto-detect Flask app
3. Add environment variables in Railway dashboard
4. Deploy automatically

### 3. Vercel Deployment
1. Install Vercel CLI: `npm i -g vercel`
2. Create `vercel.json`:
```json
{
  "version": 2,
  "builds": [
    {
      "src": "app.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "app.py"
    }
  ]
}
```
3. Deploy: `vercel`

### 4. DigitalOcean App Platform
1. Connect your repository
2. Select Python environment
3. Configure environment variables
4. Deploy

## 🔒 Security Considerations

### Production Checklist
- [ ] Change Flask secret key
- [ ] Use environment variables for sensitive data
- [ ] Enable Firebase security rules
- [ ] Set up proper CORS configuration
- [ ] Use HTTPS in production
- [ ] Implement rate limiting
- [ ] Add input validation

### Firebase Security Rules
```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // Allow read/write for authenticated users only
    match /{document=**} {
      allow read, write: if request.auth != null;
    }
    
    // Or allow public read, authenticated write
    match /contacts/{contactId} {
      allow read: if true;
      allow write: if request.auth != null;
    }
  }
}
```

## 📊 Monitoring and Analytics

### Built-in Analytics
The website automatically tracks:
- Page views
- Button clicks
- Form submissions
- User interactions

### View Analytics Data
1. Go to Firebase Console
2. Navigate to Firestore Database
3. Check the `analytics` collection

## 🐛 Troubleshooting

### Common Issues

#### 1. Firebase Connection Error
```
Error: Firebase initialization error
```
**Solution**: Check your Firebase configuration and service account key

#### 2. Port Already in Use
```
Error: Address already in use
```
**Solution**: 
```bash
# Kill process using port 5000
lsof -ti:5000 | xargs kill -9
# Or use different port
python app.py --port 8000
```

#### 3. Module Not Found
```
Error: No module named 'firebase_admin'
```
**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

#### 4. CORS Issues
```
Error: CORS policy blocked request
```
**Solution**: Check CORS configuration in `app.py`

### Debug Mode
Enable debug mode for detailed error messages:
```python
app.run(debug=True, host='0.0.0.0', port=5000)
```

## 📞 Support

### Getting Help
1. Check the troubleshooting section above
2. Review Firebase documentation
3. Check Flask documentation
4. Look at the console for error messages

### Useful Commands
```bash
# Check Python version
python --version

# Check installed packages
pip list

# Test Firebase connection
python -c "import firebase_admin; print('Firebase OK')"

# Run with debug info
FLASK_DEBUG=1 python app.py
```

## 🎉 Congratulations!

Your full-stack website is now ready! You have:

✅ **Modern Frontend** with custom cursor and animations  
✅ **Python Flask Backend** with REST API  
✅ **Firebase Integration** for data storage  
✅ **Admin Panel** for content management  
✅ **Contact Forms** and newsletter subscription  
✅ **Analytics Tracking** and monitoring  
✅ **Responsive Design** for all devices  

**Next Steps:**
1. Customize the content and branding
2. Set up your domain name
3. Configure email notifications
4. Add more features as needed
5. Set up monitoring and backups

---

**Happy Coding! 🚀**
