"""
Grammar and style checker.
"""
from typing import List, Dict
import re


class GrammarChecker:
    def __init__(self, llm_client=None):
        self.llm = llm_client
    
    def check(self, text: str) -> Dict:
        issues = []
        
        issues.extend(self._check_punctuation(text))
        issues.extend(self._check_spacing(text))
        issues.extend(self._check_common_errors(text))
        
        if self.llm:
            llm_issues = self._check_with_llm(text)
            issues.extend(llm_issues)
        
        return {
            'text': text,
            'issues': issues,
            'score': self._calculate_score(len(issues), len(text))
        }
    
    def _check_punctuation(self, text: str) -> List[Dict]:
        issues = []
        
        patterns = [
            (r'([。，！？])\1+', '重复标点符号'),
            (r'[^。！？\n]{100,}[。！？]', '长句，建议拆分'),
            (r'[\u4e00-\u9fa5][,.;:!?]', '中英文标点混用'),
        ]
        
        for pattern, message in patterns:
            matches = list(re.finditer(pattern, text))
            for match in matches:
                issues.append({
                    'type': 'punctuation',
                    'message': message,
                    'position': match.start(),
                    'text': match.group()
                })
        
        return issues
    
    def _check_spacing(self, text: str) -> List[Dict]:
        issues = []
        
        patterns = [
            (r'[\u4e00-\u9fa5][a-zA-Z0-9]', '中文与数字/英文之间缺少空格'),
            (r'[a-zA-Z0-9][\u4e00-\u9fa5]', '数字/英文与中文之间缺少空格'),
        ]
        
        for pattern, message in patterns:
            matches = list(re.finditer(pattern, text))
            for match in matches:
                issues.append({
                    'type': 'spacing',
                    'message': message,
                    'position': match.start(),
                    'text': match.group()
                })
        
        return issues
    
    def _check_common_errors(self, text: str) -> List[Dict]:
        issues = []
        
        common_errors = {
            '的地得': {
                'pattern': r'([^\u4e00-\u9fa5]|\A)(\w+)(的|地|得)(\w+)',
                'check': self._check_de_di_de
            }
        }
        
        for error_type, config in common_errors.items():
            matches = list(re.finditer(config['pattern'], text))
            for match in matches:
                issue = config['check'](match, text)
                if issue:
                    issues.append(issue)
        
        return issues
    
    def _check_de_di_de(self, match, text: str) -> Dict:
        word_before = match.group(2)
        particle = match.group(3)
        word_after = match.group(4)
        
        return None
    
    def _check_with_llm(self, text: str) -> List[Dict]:
        from ...ai.prompts.templates import SYSTEM_PROMPTS
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPTS['grammar_checker']},
            {"role": "user", "content": text}
        ]
        
        result = self.llm.chat(messages)
        
        return [{
            'type': 'llm_analysis',
            'message': result,
            'position': 0,
            'text': ''
        }]
    
    def _calculate_score(self, issue_count: int, text_length: int) -> float:
        if text_length == 0:
            return 100.0
        
        error_rate = issue_count / (text_length / 100)
        score = max(0, 100 - error_rate * 5)
        
        return round(score, 1)
