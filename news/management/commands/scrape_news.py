from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import datetime
from news.models import News
from scraper.scraper import ScrollNewscraper
from scraper.summarizer import summarize_news
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Scrape news from scroll.in and save to database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--category',
            type=str,
            help='Category to scrape (if not provided, scrapes all categories)',
        )
        parser.add_argument(
            '--max-articles',
            type=int,
            default=10,
            help='Maximum number of articles to scrape per category',
        )

    def handle(self, *args, **options):
        scraper = ScrollNewscraper()
        category = options.get('category')
        max_articles = options.get('max_articles', 10)

        if category:
            categories = [category]
        else:
            categories = scraper.get_available_categories()

        total_scraped = 0
        total_saved = 0

        for cat in categories:
            self.stdout.write(f"Scraping category: {cat}")
            
            try:
                articles = scraper.scrape_category(cat, max_articles)
                total_scraped += len(articles)

                for article_data in articles:
                    try:
                        # Parse timestamp
                        try:
                            timestamp = datetime.fromisoformat(article_data['time_stamp'].replace('Z', '+00:00'))
                            if timezone.is_naive(timestamp):
                                timestamp = timezone.make_aware(timestamp)
                        except (ValueError, KeyError):
                            timestamp = timezone.now()

                        # Check if article already exists
                        existing_article = News.objects.filter(
                            title=article_data['title'],
                            category=cat
                        ).first()

                        if existing_article:
                            self.stdout.write(f"Article already exists: {article_data['title'][:50]}...")
                            continue

                        # Summarize the news
                        summary = summarize_news(article_data['full_news'])

                        # Create news object
                        news = News.objects.create(
                            title=article_data['title'],
                            under_title=article_data['under_title'],
                            time_stamp=timestamp,
                            img=article_data['img'],
                            img_description=article_data['img_description'],
                            full_news=article_data['full_news'],
                            summary_text=summary,
                            category=cat
                        )

                        total_saved += 1
                        self.stdout.write(
                            self.style.SUCCESS(f"Saved: {news.title[:50]}...")
                        )

                    except Exception as e:
                        self.stdout.write(
                            self.style.ERROR(f"Error saving article: {e}")
                        )
                        continue

            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"Error scraping category {cat}: {e}")
                )
                continue

        self.stdout.write(
            self.style.SUCCESS(
                f"Scraping completed. Scraped: {total_scraped}, Saved: {total_saved}"
            )
        )