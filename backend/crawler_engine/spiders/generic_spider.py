"""
Generic Spider - 通用爬虫
"""
import scrapy
from typing import Iterator, Dict, Any


class GenericSpider(scrapy.Spider):
    """通用爬虫"""
    
    name = "generic"
    
    def __init__(self, start_url: str = None, selectors: Dict = None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.start_urls = [start_url] if start_url else []
        self.selectors = selectors or {}
    
    def parse(self, response) -> Iterator[Dict[str, Any]]:
        """解析页面"""
        for selector_name, selector_config in self.selectors.items():
            selector_type = selector_config.get("type", "css")
            selector_value = selector_config.get("selector", "")
            attribute = selector_config.get("attribute", "text")
            multiple = selector_config.get("multiple", False)
            
            if multiple:
                if selector_type == "css":
                    elements = response.css(selector_value)
                else:
                    elements = response.xpath(selector_value)
                
                values = []
                for elem in elements:
                    if attribute == "text":
                        values.append(elem.get())
                    elif attribute == "href":
                        values.append(elem.attrib.get("href", ""))
                    elif attribute == "src":
                        values.append(elem.attrib.get("src", ""))
                    else:
                        values.append(elem.get())
                
                yield {selector_name: values}
            else:
                if selector_type == "css":
                    elem = response.css(selector_value).get()
                else:
                    elem = response.xpath(selector_value).get()
                
                if elem:
                    if attribute == "text":
                        value = elem.get()
                    elif attribute == "href":
                        value = elem.attrib.get("href", "")
                    elif attribute == "src":
                        value = elem.attrib.get("src", "")
                    else:
                        value = elem.get()
                    
                    yield {selector_name: value}
