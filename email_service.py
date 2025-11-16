from datetime import datetime
from email.utils import parsedate_to_datetime
from gmail_auth import GmailAuthenticator
from models import Email
from database import SessionLocal
import base64
import re

class EmailService:
    def __init__(self):
        self.auth = GmailAuthenticator()
        self.service = None
    
    def _get_service(self):
        if self.service is None:
            self.service = self.auth.get_service()
        return self.service
    
    def _decode_message_body(self, payload):
        body = ""
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body'].get('data', '')
                    if data:
                        body += base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
                elif part['mimeType'] == 'text/html' and not body:
                    data = part['body'].get('data', '')
                    if data:
                        html = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
                        body = re.sub('<[^<]+?>', '', html)
        else:
            if payload['mimeType'] == 'text/plain':
                data = payload['body'].get('data', '')
                if data:
                    body = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
        
        return body
    
    def _parse_email_address(self, header_value):
        if not header_value:
            return ""
        
        match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', header_value)
        return match.group(0) if match else header_value
    
    def _extract_headers(self, headers):
        headers_dict = {}
        for header in headers:
            headers_dict[header['name'].lower()] = header['value']
        return headers_dict
    
    def fetch_emails(self, max_results=50, label_ids=['INBOX']):
        service = self._get_service()
        try:
            results = service.users().messages().list(
                userId='me',
                maxResults=max_results,
                labelIds=label_ids
            ).execute()
            
            messages = results.get('messages', [])
            fetched_count = 0
            
            with SessionLocal() as db:
                try:
                    for msg in messages:
                        try:
                            message = service.users().messages().get(
                                userId='me',
                                id=msg['id'],
                                format='full'
                            ).execute()
                            
                            existing_email = db.query(Email).filter(Email.gmail_id == msg['id']).first()
                            if existing_email:
                                continue
                            
                            payload = message['payload']
                            headers = self._extract_headers(payload.get('headers', []))
                            
                            received_date_str = headers.get('date', '')
                            received_date = None
                            if received_date_str:
                                try:
                                    received_date = parsedate_to_datetime(received_date_str)
                                except:
                                    received_date = datetime.utcnow()
                            
                            message_body = self._decode_message_body(payload)
                            
                            email = Email(
                                gmail_id=msg['id'],
                                thread_id=message.get('threadId', ''),
                                from_address=self._parse_email_address(headers.get('from', '')),
                                to_address=self._parse_email_address(headers.get('to', '')),
                                subject=headers.get('subject', ''),
                                message_body=message_body,
                                received_date=received_date or datetime.utcnow(),
                                is_read='UNREAD' not in message.get('labelIds', []),
                                mailbox='INBOX'
                            )
                            
                            db.add(email)
                            fetched_count += 1
                            
                        except Exception as e:
                            print(f"Error processing email {msg['id']}: {str(e)}")
                            continue
                    db.commit()
                except Exception as e:
                    db.rollback()
                    raise e
            return fetched_count
        except Exception as e:
            raise e
    
    def get_all_emails(self, limit=None, offset=0):
        db = SessionLocal()
        try:
            query = db.query(Email).offset(offset)
            if limit is not None:
                query = query.limit(limit)
            emails = query.all()
            return emails
        finally:
            db.close()
    
    def get_email_by_id(self, email_id):
        db = SessionLocal()
        try:
            email = db.query(Email).filter(Email.id == email_id).first()
            return email
        finally:
            db.close()

