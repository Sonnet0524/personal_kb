"""
Playwright browser engine.
"""
from typing import Optional, Dict, Any
from pathlib import Path
import asyncio
from playwright.async_api import async_playwright, Browser, Page, BrowserContext


class PlaywrightEngine:
    def __init__(self, headless: bool = True):
        self.headless = headless
        self._playwright = None
        self._browser: Optional[Browser] = None
        self._contexts: Dict[str, BrowserContext] = {}
    
    async def start(self):
        if self._browser is None:
            self._playwright = await async_playwright().start()
            self._browser = await self._playwright.chromium.launch(
                headless=self.headless,
                args=['--disable-blink-features=AutomationControlled']
            )
    
    async def stop(self):
        if self._browser:
            await self._browser.close()
            self._browser = None
        if self._playwright:
            await self._playwright.stop()
            self._playwright = None
    
    async def create_context(
        self,
        name: str,
        storage_state: Optional[Dict] = None,
        user_agent: Optional[str] = None
    ) -> BrowserContext:
        if self._browser is None:
            await self.start()
        
        context = await self._browser.new_context(
            storage_state=storage_state,
            user_agent=user_agent,
            viewport={'width': 1920, 'height': 1080}
        )
        
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            })
        """)
        
        self._contexts[name] = context
        return context
    
    async def get_context(self, name: str) -> Optional[BrowserContext]:
        return self._contexts.get(name)
    
    async def create_page(self, context_name: str) -> Page:
        context = self._contexts.get(context_name)
        if not context:
            context = await self.create_context(context_name)
        return await context.new_page()
    
    async def save_storage_state(self, context_name: str, path: str):
        context = self._contexts.get(context_name)
        if context:
            await context.storage_state(path=path)
    
    async def load_storage_state(self, context_name: str, path: str) -> Dict:
        import json
        from pathlib import Path
        
        if Path(path).exists():
            with open(path, 'r') as f:
                return json.load(f)
        return {}
    
    async def close_context(self, name: str):
        context = self._contexts.pop(name, None)
        if context:
            await context.close()


class SyncPlaywrightEngine:
    def __init__(self, headless: bool = True):
        from playwright.sync_api import sync_playwright
        self._sync_playwright = sync_playwright
        self.headless = headless
        self._playwright = None
        self._browser = None
        self._contexts: Dict[str, Any] = {}
    
    def start(self):
        if self._browser is None:
            self._playwright = self._sync_playwright().start()
            self._browser = self._playwright.chromium.launch(
                headless=self.headless,
                args=['--disable-blink-features=AutomationControlled']
            )
    
    def stop(self):
        if self._browser:
            self._browser.close()
            self._browser = None
        if self._playwright:
            self._playwright.stop()
            self._playwright = None
    
    def create_context(
        self,
        name: str,
        storage_state: Optional[Dict] = None,
        user_agent: Optional[str] = None
    ):
        if self._browser is None:
            self.start()
        
        context = self._browser.new_context(
            storage_state=storage_state,
            user_agent=user_agent,
            viewport={'width': 1920, 'height': 1080}
        )
        
        context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            })
        """)
        
        self._contexts[name] = context
        return context
    
    def get_context(self, name: str):
        return self._contexts.get(name)
    
    def create_page(self, context_name: str):
        context = self._contexts.get(context_name)
        if not context:
            context = self.create_context(context_name)
        return context.new_page()
    
    def save_storage_state(self, context_name: str, path: str):
        context = self._contexts.get(context_name)
        if context:
            context.storage_state(path=path)
    
    def close_context(self, name: str):
        context = self._contexts.pop(name, None)
        if context:
            context.close()
    
    def __enter__(self):
        self.start()
        return self
    
    def __exit__(self, *args):
        self.stop()


_engine: Optional[SyncPlaywrightEngine] = None


def get_browser_engine(headless: bool = True) -> SyncPlaywrightEngine:
    global _engine
    if _engine is None:
        _engine = SyncPlaywrightEngine(headless=headless)
        _engine.start()
    return _engine
