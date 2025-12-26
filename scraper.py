import json
import time
import re
from typing import List, Dict
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from config import Config

class MeezanBankScraper:
    def __init__(self):
        self.driver = None
        self.scraped_data = []
        
    def setup_driver(self):
        """Setup Chrome driver with appropriate options"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        except Exception as e:
            print(f"❌ Chrome driver setup failed: {e}")
            print("💡 Trying alternative Chrome setup...")
            try:
                # Try without service
                self.driver = webdriver.Chrome(options=chrome_options)
            except Exception as e2:
                print(f"❌ Alternative Chrome setup also failed: {e2}")
                raise Exception("Could not setup Chrome driver. Please ensure Chrome is installed.")
        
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
        
        # Look for definition lists (common in banking pages)
        dl_elements = soup.find_all('dl')
        for dl in dl_elements:
            dt_elements = dl.find_all('dt')
            dd_elements = dl.find_all('dd')
            for dt, dd in zip(dt_elements, dd_elements):
                definition = f"{dt.get_text().strip()}: {dd.get_text().strip()}"
                if len(definition) > 10:
                    structured_content.append(definition)
        
        return " ".join(structured_content)
    
    def extract_page_content(self, url: str) -> Dict:
        """Extract content from a single page"""
        try:
            print(f"Scraping: {url}")
            self.driver.get(url)
            
            # Wait for page to load
            WebDriverWait(self.driver, 15).wait(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Additional wait for dynamic content and lazy loading
            time.sleep(5)
            
            # Scroll to load lazy content
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            self.driver.execute_script("window.scrollTo(0, 0);")
            time.sleep(1)
            
            # Get page source and parse with BeautifulSoup
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # Remove unwanted elements
            for element in soup(["script", "style", "nav", "footer", "header", "noscript", "iframe"]):
                element.decompose()
            
            # Extract title
            title = soup.find('title')
            title_text = title.get_text() if title else ""
            
            # Enhanced content selectors for Meezan Bank pages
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
                # List and table content
                'ul', 'ol', 'table', '.features', '.benefits', '.requirements'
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
    
    def scrape_all_pages(self) -> List[Dict]:
        """Scrape all configured pages with retry logic"""
        self.setup_driver()
        
        try:
            for i, url in enumerate(Config.SCRAPE_URLS):
                print(f"Progress: {i+1}/{len(Config.SCRAPE_URLS)}")
                
                # Retry logic for failed pages
                max_retries = 2
                for attempt in range(max_retries + 1):
                    try:
                        page_data = self.extract_page_content(url)
                        if page_data['content']:  # Only add if content was extracted
                            self.scraped_data.append(page_data)
                            print(f"✅ Successfully scraped: {url} ({len(page_data['content'])} chars)")
                            break
                        elif attempt < max_retries:
                            print(f"⚠️  No content found, retrying... (attempt {attempt + 1})")
                            time.sleep(3)
                        else:
                            print(f"❌ Failed to extract content from: {url}")
                    except Exception as e:
                        if attempt < max_retries:
                            print(f"⚠️  Error occurred, retrying... (attempt {attempt + 1}): {str(e)}")
                            time.sleep(3)
                        else:
                            print(f"❌ Failed after {max_retries + 1} attempts: {url} - {str(e)}")
                
                # Be respectful with delays between pages
                if i < len(Config.SCRAPE_URLS) - 1:  # Don't delay after last page
                    time.sleep(3)
                
        finally:
            if self.driver:
                self.driver.quit()
        
        return self.scraped_data
    
    def save_data(self, filename: str = "scraped_data.json"):
        """Save scraped data to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.scraped_data, f, indent=2, ensure_ascii=False)
        
        print(f"Saved {len(self.scraped_data)} pages to {filename}")

if __name__ == "__main__":
    print("🏦 Meezan Bank Web Scraper")
    print("=" * 40)
    
    scraper = MeezanBankScraper()
    print(f"📋 Configured to scrape {len(Config.SCRAPE_URLS)} pages")
    
    data = scraper.scrape_all_pages()
    scraper.save_data()
    
    # Print detailed summary
    if data:
        total_content = sum(len(item['content']) for item in data)
        avg_content = total_content / len(data)
        
        print(f"\n📊 Scraping Summary:")
        print(f"   ✅ Successfully scraped: {len(data)} pages")
        print(f"   📝 Total content: {total_content:,} characters")
        print(f"   📄 Average per page: {avg_content:,.0f} characters")
        
        # Show top pages by content length
        sorted_pages = sorted(data, key=lambda x: len(x['content']), reverse=True)
        print(f"\n🏆 Top pages by content:")
        for i, page in enumerate(sorted_pages[:3]):
            print(f"   {i+1}. {page['title'][:50]}... ({len(page['content']):,} chars)")
    else:
        print("❌ No data was scraped. Check the URLs and try again.")