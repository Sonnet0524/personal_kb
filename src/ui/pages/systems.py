"""
External systems management page.
"""
import flet as ft
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from main import App


class SystemsPage(ft.Column):
    def __init__(self, app: "App"):
        super().__init__()
        self.app = app
        
        self.systems_list = ft.ListView(expand=True, spacing=10)
        self.search_input = ft.TextField(
            label="搜索文件",
            expand=True
        )
        self.files_list = ft.ListView(expand=True, spacing=5)
        
        self.load_systems()
        
        self.controls = [
            ft.Row([
                ft.Text("外部系统", size=24, weight=ft.FontWeight.BOLD),
                ft.IconButton(
                    icon=ft.icons.ADD_CIRCLE,
                    tooltip="添加系统",
                    on_click=self.show_add_dialog
                ),
            ]),
            ft.Divider(),
            ft.Text("已配置系统", size=16, weight=ft.FontWeight.W_500),
            self.systems_list,
            ft.Divider(),
            ft.Text("文件搜索", size=16, weight=ft.FontWeight.W_500),
            ft.Row([
                self.search_input,
                ft.ElevatedButton("搜索", icon=ft.icons.SEARCH, on_click=self.search_files)
            ]),
            self.files_list
        ]
    
    def load_systems(self):
        if not self.app.web_systems_manager:
            self.systems_list.controls = [
                ft.Text("Web系统管理器未初始化", color=ft.colors.ERROR)
            ]
            return
        
        systems = self.app.web_systems_manager.get_system_names()
        
        if not systems:
            self.systems_list.controls = [
                ft.Text("尚未配置外部系统", color=ft.colors.ON_SURFACE_VARIANT)
            ]
            return
        
        self.systems_list.controls.clear()
        
        for name in systems:
            adapter = self.app.web_systems_manager.get_adapter(name)
            status = "已登录" if adapter.is_logged_in() else "未登录"
            status_color = ft.colors.GREEN if status == "已登录" else ft.colors.GREY
            
            self.systems_list.controls.append(
                ft.Card(
                    content=ft.Container(
                        content=ft.Row([
                            ft.Column([
                                ft.Text(name, size=14, weight=ft.FontWeight.W_500),
                                ft.Text(status, size=12, color=status_color)
                            ], expand=True),
                            ft.IconButton(
                                icon=ft.icons.LOGIN,
                                tooltip="登录",
                                on_click=lambda e, n=name: self.login_system(n)
                            ),
                            ft.IconButton(
                                icon=ft.icons.LOGOUT,
                                tooltip="登出",
                                on_click=lambda e, n=name: self.logout_system(n)
                            ),
                            ft.IconButton(
                                icon=ft.icons.DELETE,
                                tooltip="删除",
                                on_click=lambda e, n=name: self.remove_system(n)
                            )
                        ]),
                        padding=10
                    )
                )
            )
    
    def show_add_dialog(self, e):
        def close_dialog(e):
            self.app.page.dialog.open = False
            self.app.page.update()
        
        self.app.page.dialog = ft.AlertDialog(
            title=ft.Text("添加外部系统"),
            content=ft.Text("请将系统配置文件(YAML)放置在配置目录中"),
            actions=[
                ft.TextButton("确定", on_click=close_dialog)
            ]
        )
        self.app.page.dialog.open = True
        self.app.page.update()
    
    def login_system(self, system_name: str):
        if self.app.web_systems_manager:
            success = self.app.web_systems_manager.login_system(system_name)
            self.load_systems()
            self.update()
    
    def logout_system(self, system_name: str):
        if self.app.web_systems_manager:
            self.app.web_systems_manager.logout_system(system_name)
            self.load_systems()
            self.update()
    
    def remove_system(self, system_name: str):
        if self.app.web_systems_manager:
            self.app.web_systems_manager.remove_system(system_name)
            self.load_systems()
            self.update()
    
    def search_files(self, e):
        if not self.app.web_systems_manager:
            self.files_list.controls = [
                ft.Text("Web系统管理器未初始化", color=ft.colors.ERROR)
            ]
            self.update()
            return
        
        query = self.search_input.value
        if not query:
            return
        
        results = self.app.web_systems_manager.search_all_systems(query)
        
        self.files_list.controls.clear()
        
        for system_name, files in results.items():
            for file in files:
                self.files_list.controls.append(
                    ft.ListTile(
                        title=ft.Text(file.get('title', 'Unknown')),
                        subtitle=ft.Text(system_name),
                        trailing=ft.IconButton(
                            icon=ft.icons.DOWNLOAD,
                            on_click=lambda e, s=system_name, f=file: self.download_file(s, f)
                        )
                    )
                )
        
        self.update()
    
    def download_file(self, system_name: str, file_info: dict):
        if not self.app.web_systems_manager:
            return
        
        adapter = self.app.web_systems_manager.get_adapter(system_name)
        if adapter:
            try:
                save_path = str(self.app.settings.app.data_dir) + "/downloads"
                adapter.download_file(file_info.get('id', ''), save_path)
            except Exception as e:
                print(f"Download failed: {e}")
