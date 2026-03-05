"""
Search page.
"""
import flet as ft
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from main import App


class SearchPage(ft.Column):
    def __init__(self, app: "App"):
        super().__init__()
        self.app = app
        
        self.search_input = ft.TextField(
            label="搜索关键词",
            expand=True,
            on_submit=self.search
        )
        
        self.source_checkboxes = ft.Row([
            ft.Checkbox(label="笔记", value=True, data="notes"),
            ft.Checkbox(label="邮件", value=True, data="emails"),
            ft.Checkbox(label="外部系统", value=True, data="web_files"),
        ])
        
        self.results_list = ft.ListView(expand=True, spacing=10)
        
        self.controls = [
            ft.Text("统一搜索", size=24, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Row([
                self.search_input,
                ft.ElevatedButton("搜索", icon=ft.icons.SEARCH, on_click=self.search)
            ]),
            ft.Row([ft.Text("来源:"), self.source_checkboxes]),
            ft.Divider(),
            ft.Text("搜索结果", size=16, weight=ft.FontWeight.W_500),
            self.results_list
        ]
    
    def search(self, e):
        if not self.app.search_engine:
            self.results_list.controls = [
                ft.Text("请先配置AI模型", color=ft.colors.ERROR)
            ]
            self.update()
            return
        
        query = self.search_input.value
        if not query:
            return
        
        from core.knowledge import SearchSource
        sources = []
        if self.source_checkboxes.controls[0].value:
            sources.append(SearchSource.NOTES)
        if self.source_checkboxes.controls[1].value:
            sources.append(SearchSource.EMAILS)
        if self.source_checkboxes.controls[2].value:
            sources.append(SearchSource.WEB_FILES)
        
        results = self.app.search_engine.search(query, sources, limit=20)
        
        self.results_list.controls.clear()
        
        if not results:
            self.results_list.controls.append(
                ft.Text("未找到相关结果")
            )
        else:
            for result in results:
                self.results_list.controls.append(
                    ft.Card(
                        content=ft.Container(
                            content=ft.Column([
                                ft.Row([
                                    ft.Text(result.title, size=14, weight=ft.FontWeight.W_500),
                                    ft.Container(
                                        content=ft.Text(result.source, size=12),
                                        bgcolor=ft.colors.SURFACE_VARIANT,
                                        padding=ft.padding.symmetric(horizontal=8, vertical=2),
                                        border_radius=4
                                    )
                                ]),
                                ft.Text(
                                    result.content[:200] + "..." if len(result.content) > 200 else result.content,
                                    size=12,
                                    color=ft.colors.ON_SURFACE_VARIANT
                                )
                            ]),
                            padding=10
                        )
                    )
                )
        
        self.update()
