import requests
from bs4 import BeautifulSoup
import logging
from typing import Dict, List, Optional
from datetime import datetime
import time
import random

logger = logging.getLogger(__name__)

class ScrollNewscraper:
    """Enhanced news scraper for scroll.in with correct category links"""
    
    def __init__(self):
        self.base_url = 'https://scroll.in'
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
        # ✅ UPDATED with REAL working category links
        self.category_links = {
            'Politics': 'https://scroll.in/category/76/politics',
            'Culture': 'https://scroll.in/category/107/culture',
            'India': 'https://scroll.in/category/105/india',
            'World': 'https://scroll.in/category/3554/world',  # ✅ Corrected URL
            'Film and TV': 'https://scroll.in/category/3/film-and-tv',  # ✅ Corrected URL
            'Music': 'https://scroll.in/category/4/music',  # ✅ Corrected URL
            'Books and Ideas': 'https://scroll.in/category/80/books-and-ideas',
            'Business and Economy': 'https://scroll.in/category/77/business-and-economy',  # ✅ Corrected URL
            'Science and Technology': 'https://scroll.in/category/83/science-and-technology',
            'In Picture': 'https://scroll.in/roving/',  # ✅ New category
            'Announcements': 'https://scroll.in/announcements/',  # ✅ New category
            'The Field': 'https://scroll.in/field/',  # ✅ New category
            'Pulse': 'https://scroll.in/pulse/',  # ✅ New category
        }
        # Note: Bookshop is excluded as it's an e-commerce site, not news content
    
    def _create_fresh_session(self):
        """Create a fresh session for each scraping attempt"""
        if self.session:
            self.session.close()
        
        self.session = requests.Session()
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0'
        ]
        
        self.session.headers.update({
            'User-Agent': random.choice(user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Cache-Control': 'no-cache',
            'Pragma': 'no-cache',
            'Upgrade-Insecure-Requests': '1'
        })
        logger.info("🔄 Created fresh session with new headers")
    
    def _add_cache_buster(self, url: str) -> str:
        """Add cache-busting parameters to avoid cached responses"""
        separator = '&' if '?' in url else '?'
        timestamp = int(time.time())
        random_id = random.randint(1000, 9999)
        return f"{url}{separator}t={timestamp}&r={random_id}"
    
    def get_article_links(self, category_url: str, max_links: int = 20) -> List[str]:
        """Enhanced article link extraction with support for different URL structures"""
        try:
            # Always use fresh session
            self._create_fresh_session()
            
            # Add cache-busting parameters
            fresh_url = self._add_cache_buster(category_url)
            
            logger.info(f"🔍 Fetching articles from: {category_url}")
            
            response = self.session.get(fresh_url, timeout=25)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            article_links = []
            
            # ✅ Enhanced selectors for different scroll.in page structures
            selectors = [
                # Standard article selectors
                'article a[href*="/article/"]',
                '.story-card a[href*="/article/"]',
                '.article-title a[href*="/article/"]',
                '.story-title a[href*="/article/"]',
                'h2 a[href*="/article/"]',
                'h3 a[href*="/article/"]',
                '.headline a[href*="/article/"]',
                
                # General link selectors for different page types
                'a[href*="/article/"]',
                'a[href*="/story/"]',
                
                # Container-based selectors
                '.row a[href]',
                '.content a[href]',
                'div a[href]',
                
                # Fallback for any internal links
                'a[href^="/"]'
            ]
            
            for selector in selectors:
                links = soup.select(selector)
                for link in links:
                    href = link.get('href')
                    if href:
                        # Filter for article/story URLs
                        if '/article/' in href or '/story/' in href or any(keyword in href for keyword in ['/field/', '/pulse/', '/roving/']):
                            # Convert to absolute URL
                            if href.startswith('/'):
                                href = self.base_url + href
                            elif not href.startswith('http'):
                                href = self.base_url + '/' + href
                                
                            # Validate it's a scroll.in content URL
                            if 'scroll.in' in href and href not in article_links:
                                # Additional filtering to avoid non-content pages
                                if not any(exclude in href for exclude in ['/tag/', '/author/', '/search']):
                                    article_links.append(href)
                
                if len(article_links) >= max_links:
                    break
            
            # ✅ Special handling for different category types
            if not article_links:
                logger.warning(f"No articles found with standard selectors, trying alternative approach")
                # Look for any content links that might be articles
                all_links = soup.find_all('a', href=True)
                for link in all_links:
                    href = link.get('href')
                    if href and ('scroll.in' in href or href.startswith('/')):
                        if href.startswith('/'):
                            href = self.base_url + href
                        
                        # Check if it looks like content
                        link_text = link.get_text(strip=True)
                        if len(link_text) > 20 and href not in article_links:
                            if not any(exclude in href for exclude in ['/category/', '/tag/', '/author/', 'javascript:', '#']):
                                article_links.append(href)
            
            # Remove duplicates while preserving order
            unique_links = list(dict.fromkeys(article_links))
            
            logger.info(f"✅ Found {len(unique_links)} unique article links from {category_url}")
            return unique_links[:max_links]
            
        except requests.RequestException as e:
            logger.error(f"❌ Network error fetching articles from {category_url}: {e}")
            return []
        except Exception as e:
            logger.error(f"❌ Unexpected error in get_article_links: {e}")
            return []
    
    def scrape_article(self, article_url: str) -> Optional[Dict]:
        """Enhanced article scraping that works with different content types"""
        try:
            # Add cache-busting to article URL
            fresh_url = self._add_cache_buster(article_url)
            
            response = self.session.get(fresh_url, timeout=25)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            article_data = {}
            
            # ✅ Enhanced title extraction for different content types
            title_selectors = [
                'h1.article-title',
                'h1.headline',
                '.article-header h1',
                '.story-title h1',
                'h1',
                'h2.article-title',
                '.title h1',
                '.main-title'
            ]
            
            title_element = None
            for selector in title_selectors:
                title_element = soup.select_one(selector)
                if title_element and len(title_element.get_text(strip=True)) > 5:
                    break
            
            if not title_element:
                logger.warning(f"⚠️ No valid title found for {article_url}")
                return None
                
            article_data['title'] = title_element.get_text(strip=True)
            
            # ✅ Enhanced subtitle extraction
            subtitle_selectors = [
                '.article-subtitle',
                '.sub-headline',
                '.story-subtitle',
                'h2.subtitle',
                '.lead',
                'p.lead',
                '.description'
            ]
            
            article_data['under_title'] = ""
            for selector in subtitle_selectors:
                subtitle_element = soup.select_one(selector)
                if subtitle_element and subtitle_element != title_element:
                    subtitle_text = subtitle_element.get_text(strip=True)
                    if len(subtitle_text) > 10 and len(subtitle_text) < 300:
                        article_data['under_title'] = subtitle_text
                        break
            
            # ✅ Enhanced timestamp extraction
            article_data['time_stamp'] = datetime.now().isoformat()
            time_selectors = [
                'time[datetime]',
                '.date-time time',
                '.published-date time',
                '.article-date time',
                '.timestamp'
            ]
            
            for selector in time_selectors:
                time_element = soup.select_one(selector)
                if time_element:
                    datetime_attr = time_element.get('datetime')
                    if datetime_attr:
                        article_data['time_stamp'] = datetime_attr
                        break
            
            # ✅ Enhanced image extraction
            img_selectors = [
                '.article-image img',
                '.featured-image img',
                'article img[src]',
                '.hero-image img',
                '.main-image img',
                'figure img',
                '.story-image img'
            ]
            
            article_data['img'] = ""
            for selector in img_selectors:
                img_element = soup.select_one(selector)
                if img_element and img_element.get('src'):
                    src = img_element['src']
                    if src.startswith('//'):
                        src = 'https:' + src
                    elif src.startswith('/'):
                        src = self.base_url + src
                    # Validate it's a proper image URL
                    if any(ext in src.lower() for ext in ['.jpg', '.jpeg', '.png', '.webp', '.gif']):
                        article_data['img'] = src
                        break
            
            # ✅ Enhanced content extraction for different content types
            content_selectors = [
                '.article-body',
                '.story-content',
                '.post-content',
                '.article-content',
                '.main-content',
                'article .content',
                '.article-text',
                '.field-content',  # For "The Field" articles
                '.pulse-content'   # For "Pulse" articles
            ]
            
            article_data['full_news'] = ""
            for selector in content_selectors:
                content_container = soup.select_one(selector)
                if content_container:
                    # Extract all meaningful text content
                    paragraphs = content_container.find_all(['p', 'div'], recursive=True)
                    content_parts = []
                    
                    for para in paragraphs:
                        text = para.get_text(strip=True)
                        if text and len(text) > 25:  # Filter out short/meaningless text
                            content_parts.append(text)
                    
                    if content_parts:
                        article_data['full_news'] = ' '.join(content_parts)
                        break
            
            # ✅ Fallback content extraction
            if not article_data['full_news']:
                # Try to get content from all paragraphs in the article
                article_paragraphs = soup.select('article p, .main p, .content p')
                if not article_paragraphs:
                    article_paragraphs = soup.find_all('p')
                
                meaningful_paras = []
                for para in article_paragraphs:
                    text = para.get_text(strip=True)
                    if len(text) > 30:
                        meaningful_paras.append(text)
                
                if meaningful_paras:
                    article_data['full_news'] = ' '.join(meaningful_paras[:15])  # Limit to 15 paragraphs
            
            # ✅ Guarantee summary text is never empty
            if not article_data.get('summary_text') or article_data.get('summary_text').strip() == '':
                if article_data.get('full_news') and len(article_data['full_news']) > 50:
                    article_data['summary_text'] = article_data['full_news'][:300].strip() + '...'
                elif article_data.get('under_title') and len(article_data['under_title']) > 15:
                    article_data['summary_text'] = article_data['under_title']
                else:
                    article_data['summary_text'] = article_data.get('title', 'Summary not available')
            
            # Set metadata
            article_data['source_url'] = article_url
            article_data['img_description'] = article_data.get('img_description', 'Image from scroll.in')
            
            # Ensure all required fields exist
            required_fields = ['title', 'under_title', 'time_stamp', 'img', 'img_description', 
                             'full_news', 'summary_text', 'source_url']
            
            for field in required_fields:
                if field not in article_data or article_data[field] is None:
                    article_data[field] = ''
            
            return article_data
            
        except requests.RequestException as e:
            logger.error(f"❌ Network error scraping {article_url}: {e}")
            return None
        except Exception as e:
            logger.error(f"❌ Unexpected error scraping {article_url}: {e}")
            return None
    
    def scrape_category(self, category: str, max_articles: int = 10) -> List[Dict]:
        """Enhanced category scraping with support for all scroll.in content types"""
        
        if category not in self.category_links:
            logger.error(f"❌ Category '{category}' not found")
            logger.info(f"✅ Available categories: {list(self.category_links.keys())}")
            return []
        
        category_url = self.category_links[category]
        
        logger.info(f"🚀 Starting FRESH scraping for '{category}' from: {category_url}")
        
        # Get article links with enhanced detection
        article_links = self.get_article_links(category_url, max_articles * 3)
        
        if not article_links:
            logger.warning(f"⚠️ No article links found for '{category}' at {category_url}")
            return []
        
        # Randomize links to get different articles each time
        random.shuffle(article_links)
        
        news_articles = []
        successful_scrapes = 0
        
        for i, link in enumerate(article_links, 1):
            if successful_scrapes >= max_articles:
                break
                
            logger.info(f"🔄 Scraping article {successful_scrapes + 1}/{max_articles}: {link}")
            
            # Smart delay between articles
            if i > 1:
                delay = random.uniform(2, 5)
                logger.info(f"⏳ Waiting {delay:.1f} seconds...")
                time.sleep(delay)
            
            article_data = self.scrape_article(link)
            if article_data and article_data.get('title') and len(article_data['title']) > 10:
                article_data['category'] = category
                
                # Check for duplicate titles
                existing_titles = [art.get('title', '') for art in news_articles]
                if article_data['title'] not in existing_titles:
                    news_articles.append(article_data)
                    successful_scrapes += 1
                    logger.info(f"✅ Successfully scraped: {article_data['title'][:60]}...")
                else:
                    logger.info(f"⚠️ Duplicate title skipped: {article_data['title'][:40]}...")
            else:
                logger.warning(f"⚠️ Failed to extract valid content from: {link}")
        
        logger.info(f"🎉 Completed scraping {successful_scrapes} articles from '{category}'")
        return news_articles
    
    def get_available_categories(self) -> List[str]:
        """Get all available categories"""
        return list(self.category_links.keys())
    
    def get_all_available_categories(self) -> List[str]:
        """Alias for get_available_categories"""
        return self.get_available_categories()


# Legacy functions for backward compatibility
def scrape_and_summarize(category):
    """Legacy function that creates fresh scraper each time"""
    scraper = ScrollNewscraper()
    return scraper.scrape_category(category, max_articles=5)

def scrapping(category):
    """Legacy function"""
    return scrape_and_summarize(category)
