"""
Writing assistant module.
"""
from typing import Optional, List, Dict


class WritingAssistant:
    def __init__(self, llm_client):
        self.llm = llm_client
    
    def continue_writing(self, text: str, length: int = 200) -> str:
        from ...ai.prompts.templates import WRITING_PROMPTS
        
        prompt = WRITING_PROMPTS['continue'].format(
            text=text,
            length=length
        )
        
        return self.llm.complete(prompt)
    
    def rewrite(self, text: str, style: str = "正式") -> str:
        from ...ai.prompts.templates import WRITING_PROMPTS
        
        prompt = WRITING_PROMPTS['rewrite'].format(
            text=text,
            style=style
        )
        
        return self.llm.complete(prompt)
    
    def polish(self, text: str) -> str:
        from ...ai.prompts.templates import WRITING_PROMPTS
        
        prompt = WRITING_PROMPTS['polish'].format(text=text)
        
        return self.llm.complete(prompt)
    
    def expand(self, text: str, ratio: float = 2.0) -> str:
        from ...ai.prompts.templates import WRITING_PROMPTS
        
        prompt = WRITING_PROMPTS['expand'].format(
            text=text,
            ratio=ratio
        )
        
        return self.llm.complete(prompt)
    
    def summarize(self, text: str, length: int = 100) -> str:
        from ...ai.prompts.templates import WRITING_PROMPTS
        
        prompt = WRITING_PROMPTS['summarize'].format(
            text=text,
            length=length
        )
        
        return self.llm.complete(prompt)
    
    def generate_outline(
        self,
        topic: str,
        requirements: Optional[str] = None,
        sections: int = 5
    ) -> Dict:
        from ...ai.prompts.templates import SYSTEM_PROMPTS
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPTS['outline_generator']},
            {"role": "user", "content": f"主题：{topic}\n\n要求：{requirements or '标准大纲'}\n\n章节数：{sections}"}
        ]
        
        outline_text = self.llm.chat(messages)
        
        return {
            'topic': topic,
            'outline': outline_text
        }
    
    def check_grammar(self, text: str) -> Dict:
        from ...ai.prompts.templates import SYSTEM_PROMPTS
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPTS['grammar_checker']},
            {"role": "user", "content": text}
        ]
        
        result = self.llm.chat(messages)
        
        return {
            'original': text,
            'issues': result
        }
    
    def suggest_improvements(self, text: str) -> List[Dict]:
        from ...ai.prompts.templates import SYSTEM_PROMPTS
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPTS['writing_assistant']},
            {"role": "user", "content": f"请分析以下文本并提供改进建议：\n\n{text}"}
        ]
        
        suggestions_text = self.llm.chat(messages)
        
        return [{
            'suggestions': suggestions_text
        }]
