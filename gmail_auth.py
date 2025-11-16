import os
import pickle
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from config import SCOPES, GMAIL_CREDENTIALS_FILE, GMAIL_TOKEN_FILE

class GmailAuthenticator:
    def __init__(self):
        self.credentials = None
        self.service = None
    
    def authenticate(self):
        if os.path.exists(GMAIL_TOKEN_FILE):
            with open(GMAIL_TOKEN_FILE, 'rb') as token:
                self.credentials = pickle.load(token)
        
        if not self.credentials or not self.credentials.valid:
            if self.credentials and self.credentials.expired and self.credentials.refresh_token:
                self.credentials.refresh(Request())
            else:
                if not os.path.exists(GMAIL_CREDENTIALS_FILE):
                    raise FileNotFoundError(f"{GMAIL_CREDENTIALS_FILE} not found. Please download OAuth credentials from Google Cloud Console.")
                
                flow = InstalledAppFlow.from_client_secrets_file(GMAIL_CREDENTIALS_FILE, SCOPES)
                self.credentials = flow.run_local_server(port=0)
            
            with open(GMAIL_TOKEN_FILE, 'wb') as token:
                pickle.dump(self.credentials, token)
        
        self.service = build('gmail', 'v1', credentials=self.credentials)
        return self.service
    
    def get_service(self):
        if self.service is None:
            return self.authenticate()
        return self.service



