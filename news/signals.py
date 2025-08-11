from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from django.utils import timezone
from .models import News, UserFavoriteCategory
from scraper.scraper import ScrollNewscraper
from scraper.summarizer import get_summarizer
import logging

logger = logging.getLogger(__name__)

@receiver(user_logged_in)
def scrape_on_login(sender, request, user, **kwargs):
    """
    Automatically scrape latest articles when user logs in,
    and store them if not already in the db.
    """
    try:
        logger.info(f"[AUTO SCRAPE] {user.username} logged in, scraping...")
        scraper = ScrollNewscraper()
        summarizer = get_summarizer()
        
        categories = scraper.get_available_categories()

        for category in categories[:5]:  # Limit category scraping for speed
            try:
                articles = scraper.scrape_category(category, max_articles=3)

                for data in articles:
                    # Ensure summary_text is never undefined/empty
                    if not data.get('summary_text') or data.get('summary_text').strip() in ['', 'undefined']:
                        if data.get('full_news') and len(data['full_news']) > 50:
                            data['summary_text'] = data['full_news'][:200].strip() + '...'
                        elif data.get('under_title') and len(data['under_title']) > 20:
                            data['summary_text'] = data['under_title']
                        else:
                            data['summary_text'] = data.get('title', 'No summary available')

                    # Set timestamp if missing
                    if not data.get('time_stamp'):
                        data['time_stamp'] = timezone.now()

                    # Create news item only if it doesn't exist
                    existing = News.objects.filter(title=data['title']).first()
                    if not existing:
                        News.objects.create(
                            title=data['title'],
                            under_title=data.get('under_title', ''),
                            time_stamp=data.get('time_stamp', timezone.now()),
                            img=data.get('img', ''),
                            img_description=data.get('img_description', ''),
                            full_news=data.get('full_news', ''),
                            summary_text=data.get('summary_text', ''),
                            category=category
                        )
                        logger.info(f"Created news: {data['title'][:50]}")
                        
            except Exception as e:
                logger.error(f"Error scraping category {category}: {str(e)}")
                continue

        # Add first 2 favorite categories automatically (if none exist)
        if not UserFavoriteCategory.objects.filter(user=user).exists():
            for default_cat in categories[:2]:
                UserFavoriteCategory.objects.create(user=user, category=default_cat)
                logger.info(f"Added default favorite: {default_cat}")

        logger.info(f"[AUTO SCRAPE] Completed for {user.username}")

    except Exception as e:
        logger.error(f"Auto scrape failed for {user.username}: {str(e)}")
