#!/usr/bin/env python3
"""
Simple scraper using requests instead of Selenium
"""

import requests
import json
import time
import re
from typing import List, Dict
from bs4 import BeautifulSoup
from config import Config

class SimpleMeezanScraper:
    def __init__(self):
        self.scraped_data = []
        self.session = requests.Session()
        
        # Set headers to mimic a real browser
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
        
    def clean_text(self, text: str) -> str:
        """Clean and normalize text content"""
        if not text:
            return ""
        
        # Remove extra whitespace and newlines
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\-\(\)\:]', '', text)
        # Remove common boilerplate phrases
        boilerplate_patterns = [
            r'cookies?\s+policy',
            r'privacy\s+policy',
            r'terms?\s+(?:and|&)\s+conditions?',
            r'all\s+rights?\s+reserved',
            r'copyright\s+\d{4}',
        ]
        
        for pattern in boilerplate_patterns:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)
            
        return text.strip()
    
    def extract_page_content(self, url: str) -> Dict:
        """Extract content from a single page using requests"""
        try:
            print(f"Scraping: {url}")
            
            # Make request
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            # Parse with BeautifulSoup
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove unwanted elements
            for element in soup(["script", "style", "nav", "footer", "header", "noscript", "iframe"]):
                element.decompose()
            
            # Extract title
            title = soup.find('title')
            title_text = title.get_text() if title else ""
            
            # Enhanced content selectors for banking pages
            content_selectors = [
                # Main content areas
                'main', '.main-content', '.content', '.page-content',
                # Product specific selectors
                '.product-details', '.product-info', '.product-description',
                '.account-details', '.account-features', '.account-benefits',
                # Banking content selectors
                '.banking-content', '.service-details', '.feature-list',
                # Generic content containers
                '.container', '.wrapper', '.inner-content',
                # Text content areas
                'article', 'section', '.text-content', '.description',
            ]
            
            content_text = ""
            extracted_sections = set()  # Avoid duplicate content
            
            for selector in content_selectors:
                elements = soup.select(selector)
                for element in elements:
                    element_text = element.get_text().strip()
                    # Only add if it's substantial content and not already extracted
                    if len(element_text) > 50 and element_text not in extracted_sections:
                        content_text += element_text + " "
                        extracted_sections.add(element_text)
            
            # If no specific content found, get body text but filter out navigation
            if not content_text.strip():
                body = soup.find('body')
                if body:
                    # Remove navigation and menu elements
                    for nav_element in body.find_all(['nav', 'menu', '.navigation', '.menu', '.navbar']):
                        nav_element.decompose()
                    content_text = body.get_text()
            
            # Extract structured data (like features, benefits, requirements)
            structured_data = self.extract_structured_data(soup)
            if structured_data:
                content_text += " " + structured_data
            
            # Clean the extracted text
            cleaned_content = self.clean_text(content_text)
            
            return {
                'url': url,
                'title': self.clean_text(title_text),
                'content': cleaned_content,
                'content_length': len(cleaned_content),
                'timestamp': time.time(),
                'status_code': response.status_code
            }
            
        except requests.RequestException as e:
            print(f"Request error for {url}: {str(e)}")
            return {
                'url': url,
                'title': "",
                'content': "",
                'error': f"Request error: {str(e)}",
                'timestamp': time.time()
            }
        except Exception as e:
            print(f"Error scraping {url}: {str(e)}")
            return {
                'url': url,
                'title': "",
                'content': "",
                'error': str(e),
                'timestamp': time.time()
            }
    
    def extract_structured_data(self, soup: BeautifulSoup) -> str:
        """Extract structured data like features, benefits, requirements"""
        structured_content = []
        
        # Look for common banking page structures
        feature_selectors = [
            '.features li', '.benefits li', '.requirements li',
            '.feature-item', '.benefit-item', '.requirement-item',
            'ul li', 'ol li', '.list-item', '.bullet-point'
        ]
        
        for selector in feature_selectors:
            items = soup.select(selector)
            for item in items:
                text = item.get_text().strip()
                if text and len(text) > 10 and len(text) < 200:  # Reasonable length
                    structured_content.append(text)
        
        # Look for tables with banking information
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            for row in rows:
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 2:
                    row_text = " - ".join([cell.get_text().strip() for cell in cells])
                    if row_text and len(row_text) > 10:
                        structured_content.append(row_text)
        
        return " ".join(structured_content)
    
    def scrape_all_pages(self) -> List[Dict]:
        """Scrape all configured pages"""
        for i, url in enumerate(Config.SCRAPE_URLS):
            print(f"Progress: {i+1}/{len(Config.SCRAPE_URLS)}")
            
            # Retry logic for failed pages
            max_retries = 2
            for attempt in range(max_retries + 1):
                try:
                    page_data = self.extract_page_content(url)
                    if page_data.get('content'):  # Only add if content was extracted
                        self.scraped_data.append(page_data)
                        print(f"✅ Successfully scraped: {url} ({len(page_data['content'])} chars)")
                        break
                    elif attempt < max_retries:
                        print(f"⚠️  No content found, retrying... (attempt {attempt + 1})")
                        time.sleep(2)
                    else:
                        print(f"❌ Failed to extract content from: {url}")
                        # Still add the failed attempt for debugging
                        self.scraped_data.append(page_data)
                except Exception as e:
                    if attempt < max_retries:
                        print(f"⚠️  Error occurred, retrying... (attempt {attempt + 1}): {str(e)}")
                        time.sleep(2)
                    else:
                        print(f"❌ Failed after {max_retries + 1} attempts: {url} - {str(e)}")
            
            # Be respectful with delays between pages
            if i < len(Config.SCRAPE_URLS) - 1:  # Don't delay after last page
                time.sleep(1)
        
        return self.scraped_data
    
    def save_data(self, filename: str = "scraped_data.json"):
        """Save scraped data to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.scraped_data, f, indent=2, ensure_ascii=False)
        
        print(f"Saved {len(self.scraped_data)} pages to {filename}")

if __name__ == "__main__":
    print("🏦 Meezan Bank Simple Web Scraper")
    print("=" * 40)
    
    scraper = SimpleMeezanScraper()
    print(f"📋 Configured to scrape {len(Config.SCRAPE_URLS)} pages")
    
    data = scraper.scrape_all_pages()
    scraper.save_data()
    
    # Print detailed summary
    if data:
        successful_scrapes = [d for d in data if d.get('content')]
        failed_scrapes = [d for d in data if not d.get('content')]
        
        total_content = sum(len(item['content']) for item in successful_scrapes)
        
        print(f"\n📊 Scraping Summary:")
        print(f"   ✅ Successfully scraped: {len(successful_scrapes)} pages")
        print(f"   ❌ Failed to scrape: {len(failed_scrapes)} pages")
        print(f"   📝 Total content: {total_content:,} characters")
        
        if successful_scrapes:
            avg_content = total_content / len(successful_scrapes)
            print(f"   📄 Average per page: {avg_content:,.0f} characters")
            
            # Show top pages by content length
            sorted_pages = sorted(successful_scrapes, key=lambda x: len(x['content']), reverse=True)
            print(f"\n🏆 Top pages by content:")
            for i, page in enumerate(sorted_pages[:3]):
                print(f"   {i+1}. {page['title'][:50]}... ({len(page['content']):,} chars)")
        
        if failed_scrapes:
            print(f"\n❌ Failed pages:")
            for page in failed_scrapes:
                print(f"   - {page['url']} ({page.get('error', 'Unknown error')})")
    else:
        print("❌ No data was scraped. Check the URLs and try again.")