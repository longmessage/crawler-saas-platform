"""
Crawler Engine - Spider Runner
"""
import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime

import httpx
from bs4 import BeautifulSoup
from lxml import etree
from playwright.async_api import async_playwright


async def run_spider(
    url: str,
    selectors: List[Dict[str, Any]],
    selector_type: str = "xpath",
    render_js: bool = False,
    wait_for: Optional[str] = None,
    max_pages: int = 1,
    pagination_config: Optional[Dict] = None
) -> List[Dict[str, Any]]:
    """
    Run a web crawler on the given URL
    """
    items = []
    current_url = url
    pages_crawled = 0
    
    while pages_crawled < max_pages:
        try:
            if render_js:
                # Use Playwright for JavaScript-rendered pages
                page_items = await _crawl_with_playwright(
                    current_url, selectors, selector_type, wait_for
                )
            else:
                # Use httpx for static pages
                page_items = await _crawl_with_httpx(
                    current_url, selectors, selector_type
                )
            
            items.extend(page_items)
            pages_crawled += 1
            
            # Handle pagination
            if pagination_config and pagination_config.get("type") != "none":
                next_url = await _get_next_page(
                    current_url, 
                    pagination_config.get("type"),
                    pagination_config.get("selector")
                )
                if next_url:
                    current_url = next_url
                else:
                    break
            else:
                break
                
        except Exception as e:
            print(f"Error crawling {current_url}: {e}")
            break
    
    return items


async def _crawl_with_httpx(
    url: str,
    selectors: List[Dict[str, Any]],
    selector_type: str
) -> List[Dict[str, Any]]:
    """Crawl static pages using httpx"""
    items = []
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
        response = await client.get(url, headers=headers)
        response.raise_for_status()
        
        html = response.text
        item = _extract_data(html, selectors, selector_type)
        if item:
            items.append(item)
    
    return items


async def _crawl_with_playwright(
    url: str,
    selectors: List[Dict[str, Any]],
    selector_type: str,
    wait_for: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Crawl JavaScript-rendered pages using Playwright"""
    items = []
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        await page.goto(url, wait_until="networkidle")
        
        if wait_for:
            await page.wait_for_selector(wait_for, timeout=10000)
        
        html = await page.content()
        
        item = _extract_data(html, selectors, selector_type)
        if item:
            items.append(item)
        
        await browser.close()
    
    return items


def _extract_data(
    html: str,
    selectors: List[Dict[str, Any]],
    selector_type: str
) -> Optional[Dict[str, Any]]:
    """Extract data from HTML using selectors"""
    if selector_type == "xpath":
        return _extract_with_xpath(html, selectors)
    elif selector_type == "css":
        return _extract_with_css(html, selectors)
    else:
        return _extract_with_css(html, selectors)


def _extract_with_xpath(html: str, selectors: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Extract data using XPath"""
    try:
        tree = etree.HTML(html)
        item = {}
        
        for sel in selectors:
            field_name = sel.get("field_name")
            xpath = sel.get("selector")
            attribute = sel.get("attribute", "text")
            multiple = sel.get("multiple", False)
            
            if multiple:
                elements = tree.xpath(xpath)
                if attribute == "text":
                    item[field_name] = [e.text for e in elements if e.text]
                else:
                    item[field_name] = [e.get(attribute) for e in elements]
            else:
                element = tree.xpath(f"({xpath})[1]")
                if element:
                    if attribute == "text":
                        item[field_name] = element[0].text
                    else:
                        item[field_name] = element[0].get(attribute)
        
        return item if item else None
        
    except Exception as e:
        print(f"XPath extraction error: {e}")
        return None


def _extract_with_css(html: str, selectors: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Extract data using CSS selectors"""
    try:
        soup = BeautifulSoup(html, "lxml")
        item = {}
        
        for sel in selectors:
            field_name = sel.get("field_name")
            css = sel.get("selector")
            attribute = sel.get("attribute", "text")
            multiple = sel.get("multiple", False)
            
            if multiple:
                elements = soup.select(css)
                if attribute == "text":
                    item[field_name] = [e.get_text(strip=True) for e in elements]
                else:
                    item[field_name] = [e.get(attribute) for e in elements]
            else:
                element = soup.select_one(css)
                if element:
                    if attribute == "text":
                        item[field_name] = element.get_text(strip=True)
                    else:
                        item[field_name] = element.get(attribute)
        
        return item if item else None
        
    except Exception as e:
        print(f"CSS extraction error: {e}")
        return None


async def _get_next_page(
    current_url: str,
    pagination_type: str,
    selector: str
) -> Optional[str]:
    """Get next page URL based on pagination type"""
    # Simplified implementation
    # In production, you'd parse the current page to find next link
    return None
