from gmail_auth import GmailAuthenticator
from database import SessionLocal
from models import Email

class ActionHandler:
    def __init__(self):
        self.auth = GmailAuthenticator()
        self.service = None
    
    def _get_service(self):
        if self.service is None:
            self.service = self.auth.get_service()
        return self.service
    
    def mark_as_read(self, email):
        service = self._get_service()
        db = SessionLocal()
        
        try:
            service.users().messages().modify(
                userId='me',
                id=email.gmail_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            
            db_email = db.query(Email).filter(Email.id == email.id).first()
            if db_email:
                db_email.is_read = True
                db.commit()
            return True
        except Exception as e:
            db.rollback()
            raise e
        finally:
            db.close()
    
    def mark_as_unread(self, email):
        service = self._get_service()
        db = SessionLocal()
        
        try:
            service.users().messages().modify(
                userId='me',
                id=email.gmail_id,
                body={'addLabelIds': ['UNREAD']}
            ).execute()
            
            db_email = db.query(Email).filter(Email.id == email.id).first()
            if db_email:
                db_email.is_read = False
                db.commit()
            return True
        except Exception as e:
            db.rollback()
            raise e
        finally:
            db.close()
    
    def move_message(self, email, target_mailbox):
        service = self._get_service()
        db = SessionLocal()
        
        try:
            label_map = {
                'inbox': 'INBOX',
                'sent': 'SENT',
                'trash': 'TRASH',
                'spam': 'SPAM',
                'draft': 'DRAFT'
            }
            
            target_label = label_map.get(target_mailbox.lower(), target_mailbox.upper())
            
            current_labels = service.users().messages().get(
                userId='me',
                id=email.gmail_id,
                format='metadata',
                metadataHeaders=['From']
            ).execute().get('labelIds', [])
            
            remove_labels = [l for l in current_labels if l in ['INBOX', 'SENT', 'TRASH', 'SPAM', 'DRAFT'] and l != target_label]
            add_labels = [target_label] if target_label not in current_labels else []
            
            if remove_labels or add_labels:
                service.users().messages().modify(
                    userId='me',
                    id=email.gmail_id,
                    body={
                        'removeLabelIds': remove_labels,
                        'addLabelIds': add_labels
                    }
                ).execute()
            
            db_email = db.query(Email).filter(Email.id == email.id).first()
            if db_email:
                db_email.mailbox = target_label
                db.commit()
            return True
        except Exception as e:
            db.rollback()
            raise e
        finally:
            db.close()
    
    def execute_action(self, email, action):
        action_type = action.get('type', '').lower()
        
        if action_type == 'mark as read':
            return self.mark_as_read(email)
        elif action_type == 'mark as unread':
            return self.mark_as_unread(email)
        elif action_type == 'move message':
            target_mailbox = action.get('value', 'INBOX')
            return self.move_message(email, target_mailbox)
        
        return False
    
    def execute_actions(self, email, actions):
        results = []
        for action in actions:
            try:
                result = self.execute_action(email, action)
                results.append({
                    'action': action.get('type'),
                    'success': result
                })
            except Exception as e:
                results.append({
                    'action': action.get('type'),
                    'success': False,
                    'error': str(e)
                })
        return results

