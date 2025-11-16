# Setting Up credentials.json and token.json

## credentials.json

**You DON'T manually create this file!** It's downloaded from Google Cloud Console.

### Step-by-Step Guide:

1. **Go to Google Cloud Console**
   - Visit: https://console.cloud.google.com/

2. **Create or Select a Project**
   - Click the project dropdown at the top
   - Click "New Project" or select existing one
   - Give it a name (e.g., "Gmail Rules API")

3. **Enable Gmail API**
   - Go to "APIs & Services" → "Library"
   - Search for "Gmail API"
   - Click on it and press "Enable"

4. **Create OAuth 2.0 Credentials**
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth client ID"
   - If prompted, configure OAuth consent screen:
     - User Type: External (or Internal if using Google Workspace)
     - Fill in required fields (App name, User support email, etc.)
     - Scopes: Add `https://www.googleapis.com/auth/gmail.modify`
     - Test users: Add your email address
     - Save and Continue

5. **Create OAuth Client ID**
   - Application type: **Desktop app**
   - Name: "Gmail Rules Client" (or any name)
   - Click "Create"

6. **Download credentials.json**
   - A popup will appear with your Client ID and Secret
   - Click "Download JSON"
   - Save the file as `credentials.json` in your project root directory

### Example credentials.json structure:
```json
{
  "installed": {
    "client_id": "YOUR_CLIENT_ID.apps.googleusercontent.com",
    "project_id": "your-project-id",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "client_secret": "YOUR_CLIENT_SECRET",
    "redirect_uris": ["http://localhost"]
  }
}
```

---

## token.json

**You DON'T manually create this file either!** It's automatically generated when you first run the application.

### How it's created:

1. **First Time Running the App**
   ```bash
   python main.py fetch
   ```

2. **OAuth Flow Starts**
   - A browser window will open automatically
   - You'll be asked to sign in with your Google account
   - You'll see a consent screen asking for permissions
   - Click "Allow"

3. **Token Auto-Generated**
   - After authorization, the app automatically:
     - Receives an access token and refresh token from Google
     - Saves them to `token.json` file
     - Uses this token for future API calls

4. **Subsequent Runs**
   - The app reads `token.json` automatically
   - If token is expired, it refreshes automatically
   - No need to authenticate again (unless token is revoked)

### Example token.json structure (auto-generated):
```json
{
  "token": "ya29.a0AfH6SMB...",
  "refresh_token": "1//0gX...",
  "token_uri": "https://oauth2.googleapis.com/token",
  "client_id": "YOUR_CLIENT_ID.apps.googleusercontent.com",
  "client_secret": "YOUR_CLIENT_SECRET",
  "scopes": ["https://www.googleapis.com/auth/gmail.modify"]
}
```


---

## Quick Setup Checklist

### Before First Run:
- [ ] Download `credentials.json` from Google Cloud Console
- [ ] Place `credentials.json` in project root directory
- [ ] Make sure Gmail API is enabled in your Google Cloud project

### First Run:
- [ ] Run `python main.py fetch`
- [ ] Browser opens → Sign in with Google
- [ ] Grant permissions
- [ ] `token.json` is created automatically ✅

### Files After Setup:
```
gmail-rules-processor/
├── credentials.json    ← Downloaded from Google Cloud Console
├── token.json          ← Auto-generated on first run
├── gmail_rules.db      ← Auto-created database
└── rules.json          ← Your email rules
```




