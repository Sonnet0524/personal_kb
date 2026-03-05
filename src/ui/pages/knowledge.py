"""
Knowledge management page.
"""
import flet as ft
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from main import App


class KnowledgePage(ft.Column):
    def __init__(self, app: "App"):
        super().__init__()
        self.app = app
        
        self.note_list = ft.ListView(expand=True, spacing=10)
        self.editor = ft.TextField(
            multiline=True,
            expand=True,
            border_color=ft.colors.OUTLINE,
            hint_text="在此编辑笔记内容..."
        )
        self.title_field = ft.TextField(
            label="标题",
            border_color=ft.colors.OUTLINE
        )
        self.category_field = ft.TextField(
            label="分类",
            border_color=ft.colors.OUTLINE
        )
        self.tags_field = ft.TextField(
            label="标签（逗号分隔）",
            border_color=ft.colors.OUTLINE
        )
        
        self.load_notes()
        
        self.controls = [
            ft.Row([
                ft.Text("知识管理", size=24, weight=ft.FontWeight.BOLD),
                ft.IconButton(
                    icon=ft.icons.ADD,
                    tooltip="新建笔记",
                    on_click=self.create_note
                ),
                ft.IconButton(
                    icon=ft.icons.SAVE,
                    tooltip="保存",
                    on_click=self.save_note
                ),
                ft.IconButton(
                    icon=ft.icons.DELETE,
                    tooltip="删除",
                    on_click=self.delete_note
                ),
            ]),
            ft.Divider(),
            ft.Row([
                ft.Container(
                    content=ft.Column([
                        ft.Text("笔记列表", size=16, weight=ft.FontWeight.W_500),
                        self.note_list
                    ]),
                    width=300,
                    expand=True
                ),
                ft.VerticalDivider(),
                ft.Container(
                    content=ft.Column([
                        self.title_field,
                        ft.Row([self.category_field, self.tags_field]),
                        self.editor
                    ], expand=True),
                    expand=True
                )
            ], expand=True)
        ]
    
    def load_notes(self):
        if not self.app.note_manager:
            self.note_list.controls = [
                ft.Text("请先配置AI模型", color=ft.colors.ERROR)
            ]
            return
        
        notes = self.app.note_manager.list_notes(limit=50)
        self.note_list.controls.clear()
        
        for note in notes:
            self.note_list.controls.append(
                ft.ListTile(
                    title=ft.Text(note['title']),
                    subtitle=ft.Text(note.get('category', '')),
                    on_click=lambda e, nid=note['id']: self.select_note(nid)
                )
            )
    
    def create_note(self, e):
        if not self.app.note_manager:
            return
        
        note = self.app.note_manager.create_note(
            title="新建笔记",
            content="",
            tags=[],
            category=""
        )
        self.load_notes()
        self.select_note(note['id'])
    
    def select_note(self, note_id: int):
        if not self.app.note_manager:
            return
        
        note = self.app.note_manager.get_note(note_id)
        if note:
            self.current_note_id = note_id
            self.title_field.value = note['title']
            self.category_field.value = note.get('category', '')
            self.tags_field.value = ', '.join(note.get('tags', []))
            self.editor.value = note.get('content', '')
            self.update()
    
    def save_note(self, e):
        if not hasattr(self, 'current_note_id') or not self.app.note_manager:
            return
        
        import json
        tags = [t.strip() for t in self.tags_field.value.split(',') if t.strip()]
        
        self.app.note_manager.update_note(
            self.current_note_id,
            title=self.title_field.value,
            content=self.editor.value,
            category=self.category_field.value,
            tags=tags
        )
        self.load_notes()
    
    def delete_note(self, e):
        if hasattr(self, 'current_note_id') and self.app.note_manager:
            self.app.note_manager.delete_note(self.current_note_id)
            self.load_notes()
            self.title_field.value = ""
            self.category_field.value = ""
            self.tags_field.value = ""
            self.editor.value = ""
            self.update()
