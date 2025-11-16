import json
from email_service import EmailService
from rule_engine import RuleEngine
from action_handler import ActionHandler
from config import RULES_FILE

class RuleProcessor:
    def __init__(self):
        self.email_service = EmailService()
        self.rule_engine = RuleEngine()
        self.action_handler = ActionHandler()
    
    def process_rules(self, rules=None):
        if rules is None:
            file_path = RULES_FILE
            try:
                with open(file_path, 'r') as f:
                    rules = json.load(f)
            except FileNotFoundError:
                rules = []
            except json.JSONDecodeError:
                rules = []
        
        if not rules:
            return {
                'processed': 0,
                'matched': 0,
                'actions_executed': 0,
                'results': []
            }
        
        all_emails = self.email_service.get_all_emails()
        total_processed = 0
        total_matched = 0
        total_actions = 0
        results = []
        
        for rule in rules:
            matching_emails = self.rule_engine.find_matching_emails(all_emails, rule)
            
            rule_results = {
                'rule_description': rule.get('description', 'Unnamed Rule'),
                'matched_count': len(matching_emails),
                'emails_processed': []
            }
            
            for email in matching_emails:
                actions = rule.get('actions', [])
                action_results = self.action_handler.execute_actions(email, actions)
                
                rule_results['emails_processed'].append({
                    'email_id': email.id,
                    'subject': email.subject,
                    'actions': action_results
                })
                
                total_actions += len([r for r in action_results if r.get('success', False)])
                total_matched += 1
                total_processed += 1
            
            results.append(rule_results)
        
        return {
            'processed': total_processed,
            'matched': total_matched,
            'actions_executed': total_actions,
            'results': results
        }

