"""
Settings page.
"""
import flet as ft
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from main import App


class SettingsPage(ft.Column):
    def __init__(self, app: "App"):
        super().__init__()
        self.app = app
        settings = self.app.settings
        
        self.api_base_field = ft.TextField(
            label="API地址",
            value=settings.llm.api_base,
            expand=True
        )
        self.api_key_field = ft.TextField(
            label="API密钥",
            value=settings.llm.api_key,
            password=True,
            can_reveal_password=True,
            expand=True
        )
        self.model_name_field = ft.TextField(
            label="模型名称",
            value=settings.llm.model_name,
            expand=True
        )
        
        self.email_client_id = ft.TextField(
            label="Client ID",
            value=settings.email.client_id,
            expand=True
        )
        self.email_tenant_id = ft.TextField(
            label="Tenant ID",
            value=settings.email.tenant_id,
            expand=True
        )
        self.email_username = ft.TextField(
            label="邮箱地址",
            expand=True
        )
        self.email_password = ft.TextField(
            label="密码",
            password=True,
            can_reveal_password=True,
            expand=True
        )
        
        self.controls = [
            ft.Text("设置", size=24, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            
            ft.Text("AI模型配置", size=16, weight=ft.FontWeight.W_500),
            self.api_base_field,
            self.api_key_field,
            self.model_name_field,
            ft.ElevatedButton("测试连接", on_click=self.test_llm_connection),
            ft.ElevatedButton("保存AI配置", on_click=self.save_llm_settings),
            
            ft.Divider(),
            
            ft.Text("邮箱配置", size=16, weight=ft.FontWeight.W_500),
            self.email_client_id,
            self.email_tenant_id,
            self.email_username,
            self.email_password,
            ft.ElevatedButton("保存邮箱配置", on_click=self.save_email_settings),
            
            ft.Divider(),
            
            ft.Text("关于", size=16, weight=ft.FontWeight.W_500),
            ft.Text("Knowledge Assistant v1.0.0"),
            ft.Text("个人知识管理与写作助手"),
        ]
    
    def test_llm_connection(self, e):
        from ai import init_llm_client
        
        try:
            client = init_llm_client(
                api_base=self.api_base_field.value,
                api_key=self.api_key_field.value,
                model_name=self.model_name_field.value
            )
            
            if client.test_connection():
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text("连接成功！"),
                    bgcolor=ft.colors.GREEN
                )
            else:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text("连接失败"),
                    bgcolor=ft.colors.RED
                )
        except Exception as ex:
            self.app.page.snack_bar = ft.SnackBar(
                content=ft.Text(f"连接错误: {str(ex)}"),
                bgcolor=ft.colors.RED
            )
        
        self.app.page.snack_bar.open = True
        self.app.page.update()
    
    def save_llm_settings(self, e):
        self.app.settings.llm.api_base = self.api_base_field.value
        self.app.settings.llm.api_key = self.api_key_field.value
        self.app.settings.llm.model_name = self.model_name_field.value
        
        from config import save_settings
        save_settings(self.app.settings)
        
        from ai import init_llm_client
        init_llm_client(
            api_base=self.api_base_field.value,
            api_key=self.api_key_field.value,
            model_name=self.model_name_field.value
        )
        
        self.app.page.snack_bar = ft.SnackBar(
            content=ft.Text("AI配置已保存"),
            bgcolor=ft.colors.GREEN
        )
        self.app.page.snack_bar.open = True
        self.app.page.update()
    
    def save_email_settings(self, e):
        self.app.settings.email.client_id = self.email_client_id.value
        self.app.settings.email.tenant_id = self.email_tenant_id.value
        self.app.settings.email.enabled = True
        
        from config import save_settings
        save_settings(self.app.settings)
        
        from auth import get_credential_manager
        cred = get_credential_manager()
        cred.save_credential('email_username', self.email_username.value)
        cred.save_credential('email_password', self.email_password.value)
        
        self.app.page.snack_bar = ft.SnackBar(
            content=ft.Text("邮箱配置已保存"),
            bgcolor=ft.colors.GREEN
        )
        self.app.page.snack_bar.open = True
        self.app.page.update()
