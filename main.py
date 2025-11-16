import sys
import argparse
from email_service import EmailService
from rule_processor import RuleProcessor
from database import init_db

def fetch_emails(max_results=50):
    print("Initializing database...")
    init_db()
    
    print("Authenticating with Gmail...")
    email_service = EmailService()
    
    print(f"Fetching up to {max_results} emails...")
    count = email_service.fetch_emails(max_results=max_results)
    print(f"Successfully fetched {count} emails")
    return count

def process_rules():
    print("Initializing database...")
    init_db()
    
    print("Loading rules...")
    rule_processor = RuleProcessor()
    
    print("Processing rules against stored emails...")
    result = rule_processor.process_rules()
    
    print(f"\nProcessing complete!")
    print(f"Emails processed: {result['processed']}")
    print(f"Emails matched: {result['matched']}")
    print(f"Actions executed: {result['actions_executed']}")
    
    for rule_result in result['results']:
        print(f"\nRule: {rule_result['rule_description']}")
        print(f"  Matched: {rule_result['matched_count']} emails")
        for email_result in rule_result['emails_processed']:
            print(f"    Email ID {email_result['email_id']}: {email_result['subject']}")
            for action in email_result['actions']:
                status = "✓" if action['success'] else "✗"
                print(f"      {status} {action['action']}")
                if 'error' in action:
                    print(f"        Error: {action['error']}")
    
    return result

def list_emails(limit=50):
    print("Loading emails from database...")
    email_service = EmailService()
    emails = email_service.get_all_emails(limit=limit)
    
    print(f"\nFound {len(emails)} emails:\n")
    for email in emails:
        read_status = "Read" if email.is_read else "Unread"
        print(f"ID: {email.id} | From: {email.from_address} | Subject: {email.subject}")
        print(f"  Received: {email.received_date} | Status: {read_status} | Mailbox: {email.mailbox}\n")

def main():
    parser = argparse.ArgumentParser(description='Gmail Rules Processor')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    fetch_parser = subparsers.add_parser('fetch', help='Fetch emails from Gmail')
    fetch_parser.add_argument('--max-results', type=int, default=50,
                             help='Maximum number of emails to fetch (default: 50)')
    
    process_parser = subparsers.add_parser('process', help='Process rules against stored emails')
    
    list_emails_parser = subparsers.add_parser('list-emails', help='List stored emails')
    list_emails_parser.add_argument('--limit', type=int, default=50,
                                   help='Maximum number of emails to list (default: 50)')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    try:
        if args.command == 'fetch':
            fetch_emails(args.max_results)
        elif args.command == 'process':
            process_rules()
        elif args.command == 'list-emails':
            list_emails(args.limit)
    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()

