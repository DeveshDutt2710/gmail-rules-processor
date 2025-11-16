import os

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///gmail_rules.db')
GMAIL_CREDENTIALS_FILE = 'credentials.json'
GMAIL_TOKEN_FILE = 'token.json'
RULES_FILE = 'rules.json'
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']



