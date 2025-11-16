import pytest
import json
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
from rule_processor import RuleProcessor
from models import Email

class TestRuleProcessor:
    def setup_method(self):
        self.processor = RuleProcessor()
    
    # load_rules tests removed; rules are read internally by process_rules
    
    @patch('rule_processor.EmailService')
    @patch('rule_processor.RuleEngine')
    @patch('rule_processor.ActionHandler')
    def test_process_rules_matching_emails(self, mock_action, mock_engine, mock_email):
        test_emails = [
            Email(
                id=1,
                gmail_id='test1',
                from_address='test@tenmiles.com',
                subject='Interview',
                message_body='Test',
                received_date=datetime.utcnow() - timedelta(days=1)
            )
        ]
        
        mock_email_service = Mock()
        mock_email_service.get_all_emails.return_value = test_emails
        
        mock_rule_engine = Mock()
        mock_rule_engine.find_matching_emails.return_value = test_emails
        
        mock_action_handler = Mock()
        mock_action_handler.execute_actions.return_value = [
            {'action': 'Mark as Read', 'success': True}
        ]
        
        self.processor.email_service = mock_email_service
        self.processor.rule_engine = mock_rule_engine
        self.processor.action_handler = mock_action_handler
        
        rules = [
            {
                'description': 'Test Rule',
                'predicate': 'all',
                'conditions': [],
                'actions': [{'type': 'Mark as Read'}]
            }
        ]
        
        result = self.processor.process_rules(rules)
        
        assert result['processed'] == 1
        assert result['matched'] == 1
        assert result['actions_executed'] == 1
    
    @patch('rule_processor.EmailService')
    @patch('rule_processor.RuleEngine')
    def test_process_rules_no_matches(self, mock_engine, mock_email):
        test_emails = [
            Email(
                id=1,
                gmail_id='test1',
                from_address='other@example.com',
                subject='Other',
                message_body='Test',
                received_date=datetime.utcnow()
            )
        ]
        
        mock_email_service = Mock()
        mock_email_service.get_all_emails.return_value = test_emails
        
        mock_rule_engine = Mock()
        mock_rule_engine.find_matching_emails.return_value = []
        
        self.processor.email_service = mock_email_service
        self.processor.rule_engine = mock_rule_engine
        
        rules = [
            {
                'description': 'Test Rule',
                'predicate': 'all',
                'conditions': [],
                'actions': []
            }
        ]
        
        result = self.processor.process_rules(rules)
        
        assert result['processed'] == 0
        assert result['matched'] == 0
        assert result['actions_executed'] == 0


