from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from models import Email

class RuleEngine:
    def __init__(self):
        pass
    
    def _evaluate_string_condition(self, email_value, predicate, rule_value):
        email_str = str(email_value or "").lower()
        rule_str = str(rule_value or "").lower()
        
        if predicate == 'contains':
            return rule_str in email_str
        elif predicate == 'does not contain':
            return rule_str not in email_str
        elif predicate == 'equals':
            return email_str == rule_str
        elif predicate == 'does not equal':
            return email_str != rule_str
        return False
    
    def _evaluate_date_condition(self, email_date, predicate, rule_value, unit='days'):
        if not email_date or not isinstance(email_date, datetime):
            return False
        
        try:
            rule_value = int(rule_value)
        except (ValueError, TypeError):
            return False
        
        if unit == 'days':
            threshold = datetime.utcnow() - timedelta(days=rule_value)
        elif unit == 'months':
            threshold = datetime.utcnow() - relativedelta(months=rule_value)
        else:
            threshold = datetime.utcnow() - timedelta(days=rule_value)
        
        if predicate == 'is less than':
            return email_date > threshold
        elif predicate == 'is greater than':
            return email_date < threshold
        
        return False
    
    def _get_email_field_value(self, email, field_name):
        field_map = {
            'from': email.from_address,
            'subject': email.subject,
            'message': email.message_body,
            'received date/time': email.received_date,
            'received date': email.received_date,
            'date received': email.received_date
        }
        
        field_lower = field_name.lower()
        return field_map.get(field_lower, None)
    
    def _evaluate_single_condition(self, email, condition):
        field_name = condition.get('field', '')
        predicate = condition.get('predicate', '')
        value = condition.get('value', '')
        unit = condition.get('unit', 'days')
        
        email_value = self._get_email_field_value(email, field_name)
        
        field_lower = field_name.lower()
        if 'date' in field_lower or 'received' in field_lower:
            return self._evaluate_date_condition(email_value, predicate, value, unit)
        else:
            return self._evaluate_string_condition(email_value, predicate, value)
    
    def evaluate_rule(self, email, rule):
        conditions = rule.get('conditions', [])
        overall_predicate = rule.get('predicate', 'all').lower()
        
        if not conditions:
            return False
        
        results = []
        for condition in conditions:
            result = self._evaluate_single_condition(email, condition)
            results.append(result)
        
        if overall_predicate == 'any':
            return any(results)
        else:
            return all(results)
    
    def find_matching_emails(self, emails, rule):
        matching = []
        for email in emails:
            if self.evaluate_rule(email, rule):
                matching.append(email)
        return matching

