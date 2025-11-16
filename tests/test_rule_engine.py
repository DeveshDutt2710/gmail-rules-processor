import pytest
from datetime import datetime, timedelta
from rule_engine import RuleEngine
from models import Email

class TestRuleEngine:
    def setup_method(self):
        self.engine = RuleEngine()
        self.test_email = Email(
            id=1,
            gmail_id='test123',
            from_address='test@tenmiles.com',
            to_address='user@example.com',
            subject='Interview Scheduled',
            message_body='This is a test message about interview',
            received_date=datetime.utcnow() - timedelta(days=1),
            is_read=False,
            mailbox='INBOX'
        )
    
    def test_string_contains_match(self):
        condition = {
            'field': 'From',
            'predicate': 'contains',
            'value': 'tenmiles.com'
        }
        result = self.engine._evaluate_single_condition(self.test_email, condition)
        assert result == True
    
    def test_string_contains_no_match(self):
        condition = {
            'field': 'From',
            'predicate': 'contains',
            'value': 'google.com'
        }
        result = self.engine._evaluate_single_condition(self.test_email, condition)
        assert result == False
    
    def test_string_equals_match(self):
        condition = {
            'field': 'Subject',
            'predicate': 'equals',
            'value': 'Interview Scheduled'
        }
        result = self.engine._evaluate_single_condition(self.test_email, condition)
        assert result == True
    
    def test_string_does_not_contain_match(self):
        condition = {
            'field': 'Subject',
            'predicate': 'does not contain',
            'value': 'Rejected'
        }
        result = self.engine._evaluate_single_condition(self.test_email, condition)
        assert result == True
    
    def test_date_less_than_match(self):
        condition = {
            'field': 'Date received',
            'predicate': 'is less than',
            'value': '2',
            'unit': 'days'
        }
        result = self.engine._evaluate_single_condition(self.test_email, condition)
        assert result == True
    
    def test_date_greater_than_no_match(self):
        condition = {
            'field': 'Date received',
            'predicate': 'is greater than',
            'value': '2',
            'unit': 'days'
        }
        result = self.engine._evaluate_single_condition(self.test_email, condition)
        assert result == False
    
    def test_rule_all_predicate_match(self):
        rule = {
            'predicate': 'all',
            'conditions': [
                {
                    'field': 'From',
                    'predicate': 'contains',
                    'value': 'tenmiles.com'
                },
                {
                    'field': 'Subject',
                    'predicate': 'contains',
                    'value': 'Interview'
                }
            ]
        }
        result = self.engine.evaluate_rule(self.test_email, rule)
        assert result == True
    
    def test_rule_all_predicate_no_match(self):
        rule = {
            'predicate': 'all',
            'conditions': [
                {
                    'field': 'From',
                    'predicate': 'contains',
                    'value': 'tenmiles.com'
                },
                {
                    'field': 'Subject',
                    'predicate': 'contains',
                    'value': 'Rejected'
                }
            ]
        }
        result = self.engine.evaluate_rule(self.test_email, rule)
        assert result == False
    
    def test_rule_any_predicate_match(self):
        rule = {
            'predicate': 'any',
            'conditions': [
                {
                    'field': 'From',
                    'predicate': 'contains',
                    'value': 'tenmiles.com'
                },
                {
                    'field': 'Subject',
                    'predicate': 'contains',
                    'value': 'Rejected'
                }
            ]
        }
        result = self.engine.evaluate_rule(self.test_email, rule)
        assert result == True
    
    def test_rule_any_predicate_no_match(self):
        rule = {
            'predicate': 'any',
            'conditions': [
                {
                    'field': 'From',
                    'predicate': 'contains',
                    'value': 'google.com'
                },
                {
                    'field': 'Subject',
                    'predicate': 'contains',
                    'value': 'Rejected'
                }
            ]
        }
        result = self.engine.evaluate_rule(self.test_email, rule)
        assert result == False
    
    def test_find_matching_emails(self):
        emails = [
            self.test_email,
            Email(
                id=2,
                gmail_id='test456',
                from_address='other@example.com',
                subject='Different Subject',
                message_body='Test',
                received_date=datetime.utcnow()
            )
        ]
        rule = {
            'predicate': 'all',
            'conditions': [
                {
                    'field': 'From',
                    'predicate': 'contains',
                    'value': 'tenmiles.com'
                }
            ]
        }
        matching = self.engine.find_matching_emails(emails, rule)
        assert len(matching) == 1
        assert matching[0].id == 1



