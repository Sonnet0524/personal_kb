"""
Navigation executor for browser automation.
"""
from typing import Dict, List, Any, Optional
import time
import re


class Navigator:
    def __init__(self, page):
        self.page = page
    
    def execute_steps(self, steps: List[Dict], variables: Dict = None) -> Any:
        variables = variables or {}
        
        for step in steps:
            action = step.get('action')
            
            if action == 'goto':
                url = step['url']
                url = self._interpolate(url, variables)
                self.page.goto(url)
            
            elif action == 'click':
                selector = step['selector']
                selector = self._interpolate(selector, variables)
                self.page.click(selector)
            
            elif action == 'fill':
                selector = step['selector']
                value = step.get('value', step.get('field'))
                if step.get('field'):
                    value = variables.get(value, '')
                else:
                    value = self._interpolate(str(value), variables)
                self.page.fill(selector, value)
            
            elif action == 'select':
                selector = step['selector']
                value = self._interpolate(step['value'], variables)
                self.page.select_option(selector, value)
            
            elif action == 'wait':
                if 'selector' in step:
                    selector = self._interpolate(step['selector'], variables)
                    timeout = step.get('timeout', 30000)
                    self.page.wait_for_selector(selector, timeout=timeout)
                elif 'timeout' in step:
                    time.sleep(step['timeout'] / 1000)
            
            elif action == 'press':
                key = step['key']
                self.page.keyboard.press(key)
            
            elif action == 'screenshot':
                path = step['path']
                self.page.screenshot(path=path)
            
            elif action == 'evaluate':
                script = step['script']
                return self.page.evaluate(script)
        
        return None
    
    def extract_data(self, config: Dict, variables: Dict = None) -> List[Dict]:
        variables = variables or {}
        result_type = config.get('type', 'list')
        
        if result_type == 'list':
            container = config.get('container')
            items_config = config.get('items', {})
            
            if container:
                elements = self.page.query_selector_all(container)
            else:
                elements = [self.page]
            
            results = []
            for element in elements:
                item = {}
                for key, selector in items_config.items():
                    if selector.startswith('@'):
                        prop = selector[1:]
                        value = element.get_attribute(prop)
                    elif selector.endswith('@href'):
                        sel = selector[:-5]
                        link = element.query_selector(sel)
                        value = link.get_attribute('href') if link else None
                    else:
                        text_el = element.query_selector(selector)
                        value = text_el.inner_text() if text_el else None
                    
                    item[key] = value
                results.append(item)
            
            return results
        
        elif result_type == 'download':
            return self._handle_download(config, variables)
        
        return []
    
    def _handle_download(self, config: Dict, variables: Dict) -> str:
        download_dir = variables.get('download_dir', './downloads')
        
        with self.page.expect_download() as download_info:
            pass
        
        download = download_info.value
        filename = download.suggested_filename
        save_path = f"{download_dir}/{filename}"
        download.save_as(save_path)
        
        return save_path
    
    def _interpolate(self, text: str, variables: Dict) -> str:
        pattern = r'\$\{(\w+)\}'
        
        def replace(match):
            key = match.group(1)
            return str(variables.get(key, match.group(0)))
        
        return re.sub(pattern, replace, text)
