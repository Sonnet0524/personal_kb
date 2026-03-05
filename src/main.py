"""
Main application entry point.
"""
import flet as ft
from config import init_config, get_settings
from storage import get_database, get_vector_store, get_file_manager
from ai import get_llm_client
from auth import get_credential_manager
from browser import get_browser_engine
from core import (
    NoteManager, ContentCollector, SearchEngine,
    WritingAssistant, GrammarChecker, TemplateManager,
    OutlookClient, EmailSyncService, WebSystemsManager
)
from ui.pages.knowledge import KnowledgePage
from ui.pages.writing import WritingPage
from ui.pages.search import SearchPage
from ui.pages.systems import SystemsPage
from ui.pages.settings import SettingsPage
from ui.components.setup_wizard import SetupWizard


class App:
    def __init__(self):
        self.page = None
        self.settings = None
        self.db = None
        self.vector_store = None
        self.file_manager = None
        self.llm_client = None
        self.note_manager = None
        self.content_collector = None
        self.search_engine = None
        self.writing_assistant = None
        self.grammar_checker = None
        self.template_manager = None
        self.email_client = None
        self.email_sync = None
        self.web_systems_manager = None
        self.browser_engine = None
    
    def initialize(self, page: ft.Page):
        self.page = page
        self.settings = init_config()
        
        self.db = get_database()
        self.vector_store = get_vector_store()
        self.file_manager = get_file_manager()
        
        self.llm_client = get_llm_client()
        
        if self.llm_client:
            self.note_manager = NoteManager(self.db, self.file_manager, self.vector_store)
            self.content_collector = ContentCollector(self.note_manager, self.db)
            self.search_engine = SearchEngine(self.vector_store, self.db)
            self.writing_assistant = WritingAssistant(self.llm_client)
            self.grammar_checker = GrammarChecker(self.llm_client)
            self.template_manager = TemplateManager(self.db, self.file_manager)
            self.template_manager.load_default_templates()
        
        self.browser_engine = get_browser_engine()
        
        self._init_email()
        self._init_web_systems()
        
        if not self.settings.llm.api_base:
            self.show_setup_wizard()
        else:
            self.show_main_app()
    
    def _init_email(self):
        if self.settings.email.enabled:
            cred_manager = get_credential_manager()
            username = cred_manager.get_credential('email_username')
            password = cred_manager.get_credential('email_password')
            
            if username and password:
                self.email_client = OutlookClient(
                    client_id=self.settings.email.client_id,
                    tenant_id=self.settings.email.tenant_id
                )
                if self.email_client.authenticate(username, password):
                    self.email_sync = EmailSyncService(
                        self.email_client, self.db, 
                        self.file_manager, self.vector_store
                    )
                    if self.settings.email.auto_sync:
                        self.email_sync.start_auto_sync(self.settings.email.sync_interval)
    
    def _init_web_systems(self):
        cred_manager = get_credential_manager()
        config_dir = str(self.settings.app.data_dir) + '/web_configs'
        
        import os
        os.makedirs(config_dir, exist_ok=True)
        
        self.web_systems_manager = WebSystemsManager(
            self.browser_engine,
            cred_manager,
            self.db,
            config_dir
        )
    
    def show_setup_wizard(self):
        wizard = SetupWizard(self)
        self.page.add(wizard)
    
    def show_main_app(self):
        self.page.clean()
        
        rail = ft.NavigationRail(
            selected_index=0,
            label_type=ft.NavigationRailLabelType.ALL,
            destinations=[
                ft.NavigationRailDestination(
                    icon=ft.icons.FOLDER_OUTLINED,
                    selected_icon=ft.icons.FOLDER,
                    label="知识管理"
                ),
                ft.NavigationRailDestination(
                    icon=ft.icons.EDIT_OUTLINED,
                    selected_icon=ft.icons.EDIT,
                    label="写作助手"
                ),
                ft.NavigationRailDestination(
                    icon=ft.icons.SEARCH_OUTLINED,
                    selected_icon=ft.icons.SEARCH,
                    label="搜索"
                ),
                ft.NavigationRailDestination(
                    icon=ft.icons.CLOUD_OUTLINED,
                    selected_icon=ft.icons.CLOUD,
                    label="外部系统"
                ),
                ft.NavigationRailDestination(
                    icon=ft.icons.SETTINGS_OUTLINED,
                    selected_icon=ft.icons.SETTINGS,
                    label="设置"
                ),
            ],
            on_change=self.on_nav_change,
        )
        
        self.content_area = ft.Container(
            content=ft.Text(""),
            expand=True,
            padding=20
        )
        
        self.page.add(
            ft.Row(
                [
                    rail,
                    ft.VerticalDivider(width=1),
                    self.content_area,
                ],
                expand=True,
            )
        )
        
        self.show_knowledge_page()
    
    def on_nav_change(self, e):
        index = e.control.selected_index
        self.page.controls[0].controls[0].selected_index = index
        
        if index == 0:
            self.show_knowledge_page()
        elif index == 1:
            self.show_writing_page()
        elif index == 2:
            self.show_search_page()
        elif index == 3:
            self.show_systems_page()
        elif index == 4:
            self.show_settings_page()
        
        self.page.update()
    
    def show_knowledge_page(self):
        page = KnowledgePage(self)
        self.content_area.content = page
        self.page.update()
    
    def show_writing_page(self):
        page = WritingPage(self)
        self.content_area.content = page
        self.page.update()
    
    def show_search_page(self):
        page = SearchPage(self)
        self.content_area.content = page
        self.page.update()
    
    def show_systems_page(self):
        page = SystemsPage(self)
        self.content_area.content = page
        self.page.update()
    
    def show_settings_page(self):
        page = SettingsPage(self)
        self.content_area.content = page
        self.page.update()


def main(page: ft.Page):
    page.title = "Knowledge Assistant"
    page.window.width = 1400
    page.window.height = 900
    page.theme_mode = ft.ThemeMode.LIGHT
    
    app = App()
    app.initialize(page)


if __name__ == "__main__":
    ft.app(target=main)
