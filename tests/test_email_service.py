import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from email_service import EmailService
from models import Email
from database import SessionLocal

class TestEmailService:
    def setup_method(self):
        self.service = EmailService()
    
    def test_parse_email_address(self):
        full_address = 'John Doe <john@example.com>'
        result = self.service._parse_email_address(full_address)
        assert result == 'john@example.com'
        
        simple_address = 'user@test.com'
        result = self.service._parse_email_address(simple_address)
        assert result == 'user@test.com'
    
    def test_extract_headers(self):
        headers = [
            {'name': 'From', 'value': 'test@example.com'},
            {'name': 'Subject', 'value': 'Test Subject'},
            {'name': 'Date', 'value': 'Mon, 1 Jan 2024 12:00:00 +0000'}
        ]
        result = self.service._extract_headers(headers)
        assert result['from'] == 'test@example.com'
        assert result['subject'] == 'Test Subject'
        assert result['date'] == 'Mon, 1 Jan 2024 12:00:00 +0000'
    
    def test_decode_message_body_plain_text(self):
        payload = {
            'mimeType': 'text/plain',
            'body': {
                'data': 'VGVzdCBtZXNzYWdl'
            }
        }
        result = self.service._decode_message_body(payload)
        assert result == 'Test message'
    
    def test_decode_message_body_with_parts(self):
        payload = {
            'parts': [
                {
                    'mimeType': 'text/plain',
                    'body': {
                        'data': 'SGVsbG8gV29ybGQ='
                    }
                }
            ]
        }
        result = self.service._decode_message_body(payload)
        assert result == 'Hello World'
    
    @patch('email_service.GmailAuthenticator')
    def test_fetch_emails_skip_existing(self, mock_auth):
        mock_service = MagicMock()
        mock_auth_instance = Mock()
        mock_auth_instance.get_service.return_value = mock_service
        
        mock_response = {
            'messages': [
                {'id': 'msg1'},
                {'id': 'msg2'}
            ]
        }
        mock_service.users.return_value.messages.return_value.list.return_value.execute.return_value = mock_response
        
        mock_message1 = {
            'id': 'msg1',
            'threadId': 'thread1',
            'labelIds': ['UNREAD'],
            'payload': {
                'headers': [
                    {'name': 'From', 'value': 'test@example.com'},
                    {'name': 'Subject', 'value': 'Test'},
                    {'name': 'Date', 'value': 'Mon, 1 Jan 2024 12:00:00 +0000'}
                ],
                'mimeType': 'text/plain',
                'body': {'data': 'VGVzdA=='}
            }
        }
        
        mock_service.users.return_value.messages.return_value.get.return_value.execute.side_effect = [mock_message1, mock_message1]
        
        self.service.auth = mock_auth_instance
        self.service.service = mock_service
        
        with patch('email_service.SessionLocal') as mock_db_session:
            mock_db = Mock()
            mock_db_session.return_value.__enter__.return_value = mock_db
            mock_db_session.return_value.__exit__.return_value = None
            
            mock_db.query.return_value.filter.return_value.first.return_value = None
            mock_db.add = Mock()
            mock_db.commit = Mock()
            
            result = self.service.fetch_emails(max_results=2)
            assert result == 2



