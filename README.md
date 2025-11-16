# Gmail Rules Processor

A standalone Python script that integrates with Gmail API to fetch, store, and process emails based on configurable rules. The system allows you to define rules with conditions and actions that can automatically organize and manage your emails.

## Features

- **Gmail OAuth Integration**: Authenticate with Gmail using OAuth 2.0
- **Email Fetching**: Fetch emails from Gmail inbox and store them in a database
- **Rule-Based Processing**: Define complex rules with multiple conditions and predicates
- **Email Actions**: Mark emails as read/unread, move emails to different mailboxes
- **Database Storage**: SQLite database for email storage and retrieval

## Requirements

- Python 3.8 or higher
- Google Cloud Platform account
- Gmail account with API access enabled

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd happyfox-assignment
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

On Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up Google OAuth Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Gmail API for your project
4. Go to "Credentials" and create OAuth 2.0 Client ID
5. Choose "Desktop app" as the application type
6. Download the credentials JSON file
7. Rename it to `credentials.json` and place it in the project root directory

### 5. Initialize the database

The database will be automatically created when you first run the application. It uses SQLite by default (stored as `gmail_rules.db` in the project directory).

## Running the Application

### First-time authentication

The first time you run any command, a browser window will open for Google OAuth authentication. Authorize the application to access your Gmail, and a `token.json` file will be created (this is automatically reused for future requests).

### Available Commands

**Fetch emails from Gmail:**
```bash
python main.py fetch --max-results 50
```

**Process rules against stored emails:**
```bash
python main.py process
```

**List stored emails:**
```bash
python main.py list-emails --limit 50
```


### Complete Workflow

1. Fetch emails from Gmail:
   ```bash
   python main.py fetch --max-results 100
   ```

2. Process rules against stored emails:
   ```bash
   python main.py process
   ```

3. List emails to verify actions:
   ```bash
   python main.py list-emails
   ```

## Rule Configuration

Rules are stored in `rules.json` file. Each rule has the following structure:

```json
{
  "description": "Rule Name",
  "predicate": "all",
  "conditions": [
    {
      "field": "From",
      "predicate": "contains",
      "value": "example.com"
    }
  ],
  "actions": [
    {
      "type": "Mark as Read"
    },
    {
      "type": "Move Message",
      "value": "Inbox"
    }
  ]
}
```

### Supported Fields

- `From`: Email sender address
- `Subject`: Email subject line
- `Message`: Email message body
- `Date received` / `Received Date/Time`: Email received timestamp

### Supported Predicates for String Fields

- `contains`: Check if field contains the value
- `does not contain`: Check if field does not contain the value
- `equals`: Check if field exactly matches the value
- `does not equal`: Check if field does not match the value

### Supported Predicates for Date Fields

- `is less than`: Check if date is less than X days/months ago
- `is greater than`: Check if date is greater than X days/months ago

### Overall Predicate

- `all`: All conditions must match
- `any`: At least one condition must match

### Supported Actions

- `Mark as Read`: Mark email as read
- `Mark as Unread`: Mark email as unread
- `Move Message`: Move email to specified mailbox
  - Value should be one of: `Inbox`, `Sent`, `Trash`, `Spam`, `Draft`

### Example Rule

```json
{
  "description": "Rule 1",
  "predicate": "all",
  "conditions": [
    {
      "field": "From",
      "predicate": "contains",
      "value": "tenmiles.com"
    },
    {
      "field": "Subject",
      "predicate": "contains",
      "value": "Interview"
    },
    {
      "field": "Date received",
      "predicate": "is less than",
      "value": "2",
      "unit": "days"
    }
  ],
  "actions": [
    {
      "type": "Move Message",
      "value": "Inbox"
    },
    {
      "type": "Mark as Read"
    }
  ]
}
```


## Running Tests

```bash
pytest tests/
```

## Project Structure

```
gmail-rules-processor/
├── main.py                # Main entry point script
├── config.py              # Configuration settings
├── database.py            # Database setup and session management
├── models.py              # SQLAlchemy models
├── gmail_auth.py          # Gmail OAuth authentication
├── email_service.py       # Email fetching and storage service
├── rule_engine.py         # Rule evaluation engine
├── action_handler.py      # Action execution handlers
├── rule_processor.py      # Rule processing orchestrator
├── rules.json             # Rule configuration file
├── requirements.txt       # Python dependencies
├── tests/                 # Test files
│   ├── test_rule_engine.py
│   ├── test_email_service.py
│   └── test_rule_processor.py
└── README.md              # This file
```


## Notes

- The application uses SQLite by default for simplicity. You can switch to PostgreSQL or MySQL by updating the `DATABASE_URL` in `config.py`
- `credentials.json` and `token.json` are automatically ignored by git (see `.gitignore`)
- The database file `gmail_rules.db` is created automatically on first run
- Rules are stored in JSON format for easy editing and version control