"""
Setup wizard for first-time configuration.
"""
import flet as ft
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from main import App


class SetupWizard(ft.Column):
    def __init__(self, app: "App"):
        super().__init__()
        self.app = app
        self.step = 0
        
        self.api_base = ft.TextField(label="API地址", width=400)
        self.api_key = ft.TextField(label="API密钥", password=True, width=400)
        self.model_name = ft.TextField(label="模型名称", width=400)
        
        self.wizard_content = ft.Container()
        self.update_step()
        
        self.controls = [
            ft.Container(
                content=ft.Column([
                    ft.Icon(ft.icons.SETTINGS, size=60),
                    ft.Text("欢迎使用知识助手", size=28, weight=ft.FontWeight.BOLD),
                    ft.Text("让我们完成初始化设置", size=16),
                    ft.Divider(height=30),
                    self.wizard_content,
                    ft.Divider(height=30),
                    ft.Row([
                        ft.TextButton("跳过", on_click=self.skip),
                        ft.ElevatedButton("下一步", on_click=self.next_step)
                    ], alignment=ft.MainAxisAlignment.END)
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                padding=40,
                alignment=ft.alignment.center
            )
        ]
    
    def update_step(self):
        if self.step == 0:
            self.wizard_content.content = ft.Column([
                ft.Text("步骤 1/3: 配置AI模型", size=20, weight=ft.FontWeight.W_500),
                ft.Text("请输入内网大模型API信息"),
                ft.Divider(height=20),
                self.api_base,
                self.api_key,
                self.model_name,
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10)
        elif self.step == 1:
            self.wizard_content.content = ft.Column([
                ft.Text("步骤 2/3: 配置邮箱（可选）", size=20, weight=ft.FontWeight.W_500),
                ft.Text("可以在设置中稍后配置"),
                ft.Divider(height=20),
                ft.Text("点击"下一步"跳过邮箱配置"),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10)
        elif self.step == 2:
            self.wizard_content.content = ft.Column([
                ft.Text("设置完成！", size=20, weight=ft.FontWeight.W_500),
                ft.Icon(ft.icons.CHECK_CIRCLE, size=60, color=ft.colors.GREEN),
                ft.Text("点击"下一步"开始使用"),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10)
        
        self.update()
    
    def next_step(self, e):
        if self.step == 0:
            if self.api_base.value and self.api_key.value:
                self.app.settings.llm.api_base = self.api_base.value
                self.app.settings.llm.api_key = self.api_key.value
                self.app.settings.llm.model_name = self.model_name.value or "default"
                
                from config import save_settings
                save_settings(self.app.settings)
                
                from ai import init_llm_client
                init_llm_client(
                    self.api_base.value,
                    self.api_key.value,
                    self.model_name.value or "default"
                )
        
        self.step += 1
        
        if self.step > 2:
            self.app.show_main_app()
        else:
            self.update_step()
    
    def skip(self, e):
        self.app.show_main_app()
