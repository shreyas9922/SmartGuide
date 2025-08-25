# Google OAuth Setup for SmartGuide

## Prerequisites
- Firebase project already configured
- Firebase Admin SDK service account key

## Step 1: Enable Google Sign-In in Firebase

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Select your project
3. Go to **Authentication** → **Sign-in method**
4. Click on **Google** provider
5. Enable Google Sign-in
6. Add your authorized domain (e.g., `localhost` for development)
7. Save the changes

## Step 2: Get OAuth Client ID

1. In Firebase Console, go to **Project Settings** (gear icon)
2. Go to **General** tab
3. Scroll down to **Your apps** section
4. If you don't have a web app, click **Add app** → **Web**
5. Copy the **OAuth 2.0 Client ID** (not the service account key)

## Step 3: Update Configuration

1. Open `app.py`
2. Find the `GOOGLE_OAUTH_CONFIG` section
3. Update the `client_id` with your OAuth 2.0 Client ID:

```python
GOOGLE_OAUTH_CONFIG = {
    "client_id": "YOUR_OAUTH_2_0_CLIENT_ID_HERE",  # Replace this
    "client_secret": "",  # Leave empty for Firebase Auth
    "redirect_uri": "http://localhost:5000/auth/google/callback",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "userinfo_uri": "https://www.googleapis.com/oauth2/v2/userinfo"
}
```

## Step 4: Update Redirect URI for Production

When deploying to production, update the `redirect_uri` in `GOOGLE_OAUTH_CONFIG`:

```python
"redirect_uri": "https://yourdomain.com/auth/google/callback"
```

## Step 5: Test the Integration

1. Start your Flask application
2. Go to the login page
3. Click "Sign in with Google"
4. Complete the OAuth flow
5. You should be redirected back to your dashboard

## Troubleshooting

### Common Issues

1. **"redirect_uri_mismatch" error**
   - Make sure the redirect URI in your code matches exactly with what's configured in Firebase
   - Check for trailing slashes or protocol differences

2. **"invalid_client" error**
   - Verify you're using the OAuth 2.0 Client ID, not the service account key
   - Ensure the client ID is correct

3. **"access_denied" error**
   - Check if Google Sign-in is enabled in Firebase Authentication
   - Verify your domain is authorized

### Development vs Production

- **Development**: Use `http://localhost:5000` as redirect URI
- **Production**: Use your actual domain as redirect URI
- **Firebase**: Add both domains to authorized domains list

## Security Notes

- Never commit your OAuth client ID to public repositories
- Use environment variables for production deployments
- The `client_secret` is not needed for Firebase Auth (leave empty)
- Google OAuth tokens are short-lived and secure

## Additional Resources

- [Firebase Authentication Documentation](https://firebase.google.com/docs/auth)
- [Google OAuth 2.0 Documentation](https://developers.google.com/identity/protocols/oauth2)
- [Flask OAuth Documentation](https://flask-oauthlib.readthedocs.io/)
