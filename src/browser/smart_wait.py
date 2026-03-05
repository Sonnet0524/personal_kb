"""
Smart wait strategies for browser automation.
"""
from typing import Optional


class SmartWait:
    def __init__(self, page):
        self.page = page
    
    def wait_for_navigation(self, timeout: int = 30000):
        self.page.wait_for_load_state('networkidle', timeout=timeout)
    
    def wait_for_element(self, selector: str, timeout: int = 30000):
        self.page.wait_for_selector(selector, timeout=timeout)
    
    def wait_for_text(self, text: str, timeout: int = 30000):
        self.page.wait_for_function(
            f'document.body.textContent.includes("{text}")',
            timeout=timeout
        )
    
    def wait_for_url(self, url_pattern: str, timeout: int = 30000):
        import re
        pattern = re.compile(url_pattern)
        self.page.wait_for_url(pattern, timeout=timeout)
    
    def wait_for_download(self, timeout: int = 60000):
        return self.page.wait_for_event('download', timeout=timeout)
    
    def smart_wait(self, check_func, timeout: int = 30000, interval: int = 500):
        import time
        start_time = time.time()
        
        while time.time() - start_time < timeout / 1000:
            try:
                if check_func():
                    return True
            except Exception:
                pass
            time.sleep(interval / 1000)
        
        raise TimeoutError(f"Smart wait timed out after {timeout}ms")
