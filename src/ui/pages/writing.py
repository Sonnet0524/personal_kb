"""
Writing assistant page.
"""
import flet as ft
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from main import App


class WritingPage(ft.Column):
    def __init__(self, app: "App"):
        super().__init__()
        self.app = app
        
        self.editor = ft.TextField(
            multiline=True,
            expand=True,
            border_color=ft.colors.OUTLINE,
            hint_text="在此写作..."
        )
        
        self.result_field = ft.TextField(
            multiline=True,
            expand=True,
            border_color=ft.colors.OUTLINE,
            read_only=True,
            hint_text="AI处理结果将显示在这里..."
        )
        
        self.template_dropdown = ft.Dropdown(
            label="写作模板",
            options=[],
            width=200
        )
        
        self.load_templates()
        
        self.controls = [
            ft.Row([
                ft.Text("写作助手", size=24, weight=ft.FontWeight.BOLD),
                ft.IconButton(
                    icon=ft.icons.AUTO_AWESOME,
                    tooltip="智能续写",
                    on_click=self.continue_writing
                ),
                ft.IconButton(
                    icon=ft.icons.EDIT,
                    tooltip="润色",
                    on_click=self.polish
                ),
                ft.IconButton(
                    icon=ft.icons.SPELLCHECK,
                    tooltip="语法检查",
                    on_click=self.check_grammar
                ),
                ft.IconButton(
                    icon=ft.icons.LIST,
                    tooltip="生成大纲",
                    on_click=self.generate_outline
                ),
            ]),
            ft.Divider(),
            ft.Row([
                self.template_dropdown,
                ft.ElevatedButton("使用模板", on_click=self.use_template),
            ]),
            ft.Row([
                ft.Container(
                    content=ft.Column([
                        ft.Text("编辑区", size=16, weight=ft.FontWeight.W_500),
                        self.editor
                    ], expand=True),
                    expand=True
                ),
                ft.VerticalDivider(),
                ft.Container(
                    content=ft.Column([
                        ft.Text("AI结果", size=16, weight=ft.FontWeight.W_500),
                        self.result_field
                    ], expand=True),
                    expand=True
                )
            ], expand=True)
        ]
    
    def load_templates(self):
        if not self.app.template_manager:
            return
        
        templates = self.app.template_manager.list_templates()
        self.template_dropdown.options = [
            ft.dropdown.Option(text=t['name'], key=str(t['id']))
            for t in templates
        ]
    
    def continue_writing(self, e):
        if not self.app.writing_assistant:
            self.result_field.value = "请先配置AI模型"
            self.update()
            return
        
        text = self.editor.value
        if not text:
            return
        
        result = self.app.writing_assistant.continue_writing(text)
        self.result_field.value = result
        self.update()
    
    def polish(self, e):
        if not self.app.writing_assistant:
            self.result_field.value = "请先配置AI模型"
            self.update()
            return
        
        text = self.editor.value
        if not text:
            return
        
        result = self.app.writing_assistant.polish(text)
        self.result_field.value = result
        self.update()
    
    def check_grammar(self, e):
        if not self.app.grammar_checker:
            self.result_field.value = "请先配置AI模型"
            self.update()
            return
        
        text = self.editor.value
        if not text:
            return
        
        result = self.app.grammar_checker.check(text)
        issues_text = "\n".join([
            f"- {issue['message']}"
            for issue in result.get('issues', [])
        ])
        self.result_field.value = f"评分: {result['score']}/100\n\n问题:\n{issues_text}"
        self.update()
    
    def generate_outline(self, e):
        if not self.app.writing_assistant:
            self.result_field.value = "请先配置AI模型"
            self.update()
            return
        
        topic = self.editor.value
        if not topic:
            self.result_field.value = "请在编辑区输入主题"
            self.update()
            return
        
        result = self.app.writing_assistant.generate_outline(topic)
        self.result_field.value = result['outline']
        self.update()
    
    def use_template(self, e):
        if not self.template_dropdown.value or not self.app.template_manager:
            return
        
        template_id = int(self.template_dropdown.value)
        content = self.app.template_manager.use_template(template_id)
        self.editor.value = content
        self.update()
