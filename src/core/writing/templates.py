"""
Writing templates management.
"""
from typing import List, Optional, Dict
import json
from pathlib import Path


class TemplateManager:
    def __init__(self, db, file_manager):
        self.db = db
        self.file_manager = file_manager
    
    def create_template(
        self,
        name: str,
        category: str,
        content: str,
        variables: List[str] = None
    ) -> Dict:
        cursor = self.db.execute(
            """INSERT INTO templates (name, category, content, variables)
               VALUES (?, ?, ?, ?)""",
            (name, category, content, json.dumps(variables or []))
        )
        
        template_id = cursor.lastrowid
        
        self._save_template_file(name, category, content)
        
        return {
            'id': template_id,
            'name': name,
            'category': category,
            'content': content,
            'variables': variables or []
        }
    
    def get_template(self, template_id: int) -> Optional[Dict]:
        template = self.db.fetchone(
            "SELECT * FROM templates WHERE id = ?",
            (template_id,)
        )
        
        if template and template.get('variables'):
            template['variables'] = json.loads(template['variables'])
        
        return template
    
    def list_templates(self, category: Optional[str] = None) -> List[Dict]:
        if category:
            templates = self.db.fetchall(
                "SELECT * FROM templates WHERE category = ? ORDER BY name",
                (category,)
            )
        else:
            templates = self.db.fetchall(
                "SELECT * FROM templates ORDER BY category, name"
            )
        
        for template in templates:
            if template.get('variables'):
                template['variables'] = json.loads(template['variables'])
        
        return templates
    
    def update_template(
        self,
        template_id: int,
        name: Optional[str] = None,
        category: Optional[str] = None,
        content: Optional[str] = None,
        variables: Optional[List[str]] = None
    ) -> bool:
        template = self.get_template(template_id)
        if not template:
            return False
        
        updates = []
        params = []
        
        if name is not None:
            updates.append("name = ?")
            params.append(name)
        if category is not None:
            updates.append("category = ?")
            params.append(category)
        if content is not None:
            updates.append("content = ?")
            params.append(content)
        if variables is not None:
            updates.append("variables = ?")
            params.append(json.dumps(variables))
        
        if not updates:
            return False
        
        params.append(template_id)
        
        self.db.execute(
            f"UPDATE templates SET {', '.join(updates)} WHERE id = ?",
            tuple(params)
        )
        
        if content or name:
            self._save_template_file(
                name or template['name'],
                category or template['category'],
                content or template['content']
            )
        
        return True
    
    def delete_template(self, template_id: int) -> bool:
        template = self.get_template(template_id)
        if not template:
            return False
        
        self.db.execute("DELETE FROM templates WHERE id = ?", (template_id,))
        
        return True
    
    def use_template(self, template_id: int, variables: Dict[str, str] = None) -> str:
        template = self.get_template(template_id)
        if not template:
            raise ValueError(f"Template not found: {template_id}")
        
        content = template['content']
        
        if variables:
            for var_name, var_value in variables.items():
                content = content.replace(f'{{{{{var_name}}}}}', var_value)
        
        return content
    
    def list_categories(self) -> List[str]:
        templates = self.db.fetchall(
            "SELECT DISTINCT category FROM templates ORDER BY category"
        )
        return [t['category'] for t in templates if t['category']]
    
    def _save_template_file(self, name: str, category: str, content: str):
        templates_dir = self.file_manager.get_templates_dir()
        if category:
            templates_dir = templates_dir / category
            templates_dir.mkdir(exist_ok=True)
        
        filename = self._sanitize_filename(name) + '.md'
        file_path = templates_dir / filename
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def _sanitize_filename(self, filename: str) -> str:
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        return filename.strip()
    
    def load_default_templates(self):
        defaults = [
            {
                'name': '会议纪要',
                'category': '商务',
                'content': '''# 会议纪要

**会议主题**: {{主题}}
**会议时间**: {{时间}}
**会议地点**: {{地点}}
**参会人员**: {{参会人员}}

## 会议内容

### 议题一
-

### 议题二
-

## 行动项
| 任务 | 负责人 | 截止日期 |
|------|--------|----------|
|      |        |          |

## 下次会议
''',
                'variables': ['主题', '时间', '地点', '参会人员']
            },
            {
                'name': '工作周报',
                'category': '商务',
                'content': '''# 工作周报

**汇报人**: {{姓名}}
**日期**: {{日期}}

## 本周工作
1. 
2. 
3. 

## 下周计划
1. 
2. 

## 问题与风险
-

## 需要的支持
-
''',
                'variables': ['姓名', '日期']
            },
            {
                'name': '技术文档',
                'category': '技术',
                'content': '''# {{标题}}

## 概述


## 详细说明


## 使用方法


## 注意事项


## 相关链接
''',
                'variables': ['标题']
            },
        ]
        
        for template_data in defaults:
            existing = self.db.fetchone(
                "SELECT id FROM templates WHERE name = ?",
                (template_data['name'],)
            )
            
            if not existing:
                self.create_template(**template_data)
