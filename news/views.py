from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.db.models import Count, Q
import logging

from .models import News, UserFavoriteCategory
from .serializers import (
    NewsSerializer, NewsListSerializer, 
    UserFavoriteCategorySerializer, CategorySerializer
)

logger = logging.getLogger(__name__)

class NewsListPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50

class NewsListView(generics.ListAPIView):
    """List all news with filtering and pagination"""
    serializer_class = NewsListSerializer
    pagination_class = NewsListPagination
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        queryset = News.objects.all()
        category = self.request.query_params.get('category', '')
        search = self.request.query_params.get('search', '')
        
        if category:
            queryset = queryset.filter(category__icontains=category)
        
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | 
                Q(summary_text__icontains=search) |
                Q(category__icontains=search)
            )
        
        return queryset.order_by('-time_stamp')

class NewsDetailView(generics.RetrieveAPIView):
    """Get detailed news article"""
    queryset = News.objects.all()
    serializer_class = NewsSerializer
    permission_classes = [AllowAny]

class UserFavoriteCategoriesView(generics.ListCreateAPIView):
    """List and create user favorite categories"""
    serializer_class = UserFavoriteCategorySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return UserFavoriteCategory.objects.filter(user=self.request.user)

class RemoveFavoriteCategoryView(generics.DestroyAPIView):
    """Remove favorite category"""
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return UserFavoriteCategory.objects.filter(user=self.request.user)
    
    def get_object(self):
        category = self.kwargs.get('category')
        return self.get_queryset().get(category=category)

@api_view(['GET'])
@permission_classes([AllowAny])
def available_categories(request):
    """Get all available news categories with correct links"""
    try:
        from scraper.scraper import ScrollNewscraper
        
        scraper = ScrollNewscraper()
        categories = scraper.get_available_categories()
        
        category_data = []
        for category in categories:
            count = News.objects.filter(category__iexact=category).count()
            category_data.append({
                'name': category,
                'count': count
            })
        
        logger.info(f"✅ Returning {len(category_data)} categories with correct URLs")
        return Response(category_data)
        
    except Exception as e:
        logger.error(f"❌ Error fetching categories: {str(e)}")
        # Fallback with updated categories
        fallback_categories = [
            'Politics', 'Culture', 'India', 'World', 'Film and TV',
            'Music', 'Books and Ideas', 'Business and Economy', 
            'Science and Technology', 'In Picture', 'Announcements',
            'The Field', 'Pulse'
        ]
        return Response([{'name': cat, 'count': 0} for cat in fallback_categories])

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_favorite_news(request):
    """Get news from user's favorite categories"""
    favorite_categories = UserFavoriteCategory.objects.filter(
        user=request.user
    ).values_list('category', flat=True)
    
    if not favorite_categories:
        return Response({
            'message': 'No favorite categories set',
            'results': []
        })
    
    queryset = News.objects.filter(
        category__in=favorite_categories
    ).order_by('-time_stamp')
    
    # Apply pagination
    paginator = NewsListPagination()
    paginated_queryset = paginator.paginate_queryset(queryset, request)
    serializer = NewsListSerializer(paginated_queryset, many=True)
    
    return paginator.get_paginated_response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_favorites(request):
    """Get user's favorite categories"""
    favorites = UserFavoriteCategory.objects.filter(user=request.user)
    serializer = UserFavoriteCategorySerializer(favorites, many=True)
    return Response(serializer.data)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def remove_favorite_category(request, category):
    """Remove a favorite category"""
    try:
        deleted, _ = UserFavoriteCategory.objects.filter(
            user=request.user, 
            category=category
        ).delete()
        
        if deleted:
            return Response({'message': f'Removed {category} from favorites'})
        else:
            return Response(
                {'error': 'Category not found in favorites'}, 
                status=status.HTTP_404_NOT_FOUND
            )
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def scrape_category_news(request):
    """Enhanced news scraping that creates fresh scraper instance every time"""
    category = request.data.get('category')
    max_articles = request.data.get('max_articles', 10)
    
    if not category:
        return Response({
            'error': 'Category is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        logger.info(f"🚀 NEW SCRAPING REQUEST: {category} by {request.user.username}")
        
        # ✅ CRITICAL: Create completely fresh scraper instance each time
        from scraper.scraper import ScrollNewscraper
        from scraper.summarizer import get_summarizer
        from django.utils import timezone
        
        scraper = ScrollNewscraper()  # Fresh instance every time
        summarizer = get_summarizer()
        
        # Scrape with enhanced method
        articles = scraper.scrape_category(category, max_articles)
        
        created_count = 0
        updated_count = 0
        
        for article_data in articles:
            try:
                # Enhanced summary if needed
                if not article_data.get('summary_text') or len(article_data['summary_text']) < 20:
                    if article_data.get('full_news'):
                        summary = summarizer.summarize_text(article_data['full_news'])
                        article_data['summary_text'] = summary or article_data['full_news'][:200] + '...'
                
                # Update or create article
                existing_article = News.objects.filter(
                    title=article_data['title'],
                    category=category
                ).first()
                
                if existing_article:
                    # Update existing with fresh data
                    existing_article.under_title = article_data.get('under_title', '')
                    existing_article.time_stamp = timezone.now()
                    existing_article.img = article_data.get('img', '')
                    existing_article.img_description = article_data.get('img_description', '')
                    existing_article.full_news = article_data.get('full_news', '')
                    existing_article.summary_text = article_data.get('summary_text', '')
                    existing_article.save()
                    updated_count += 1
                else:
                    # Create new article
                    News.objects.create(
                        title=article_data['title'],
                        under_title=article_data.get('under_title', ''),
                        time_stamp=timezone.now(),
                        img=article_data.get('img', ''),
                        img_description=article_data.get('img_description', ''),
                        full_news=article_data.get('full_news', ''),
                        summary_text=article_data.get('summary_text', ''),
                        category=category
                    )
                    created_count += 1
                    
            except Exception as e:
                logger.error(f"❌ Error saving article: {e}")
                continue
        
        total_processed = created_count + updated_count
        message = f'✅ Fresh scraping completed! {category}: {total_processed} articles '
        message += f'({created_count} new, {updated_count} updated)'
        
        return Response({
            'message': message,
            'created_count': created_count,
            'updated_count': updated_count,
            'total_processed': total_processed,
            'category': category,
            'success': True
        })
        
    except Exception as e:
        error_msg = f'❌ Fresh scraping failed for {category}: {str(e)}'
        logger.error(error_msg)
        return Response({
            'error': error_msg,
            'success': False
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.db.models import Count, Q
import logging

from .models import News, UserFavoriteCategory
from .serializers import NewsSerializer, NewsListSerializer, UserFavoriteCategorySerializer

logger = logging.getLogger(__name__)

class NewsListPagination(PageNumberPagination):
    page_size = 12  # Perfect for your 3-column grid (md=4)
    page_size_query_param = 'page_size'
    max_page_size = 50

class NewsListView(generics.ListAPIView):
    """Enhanced news list view optimized for your UI"""
    serializer_class = NewsListSerializer
    pagination_class = NewsListPagination
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        queryset = News.objects.all()
        
        # Handle category filter from your UI
        category = self.request.query_params.get('category', '')
        if category:
            queryset = queryset.filter(category__iexact=category)
        
        # Handle search from your UI
        search = self.request.query_params.get('search', '')
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | 
                Q(summary_text__icontains=search) |
                Q(full_news__icontains=search) |
                Q(under_title__icontains=search)
            )
        
        return queryset.order_by('-time_stamp')

@api_view(['GET'])
@permission_classes([AllowAny])
def available_categories(request):
    """Get categories optimized for your dropdown UI"""
    try:
        from scraper.scraper import ScrollNewscraper
        
        scraper = ScrollNewscraper()
        all_categories = scraper.get_available_categories()
        
        category_data = []
        for category in all_categories:
            count = News.objects.filter(category__iexact=category).count()
            category_data.append({
                'name': category,
                'count': count,
                'has_content': count > 0  # UI can show this
            })
        
        # Sort by count (most articles first) for better UI experience
        category_data.sort(key=lambda x: x['count'], reverse=True)
        
        return Response(category_data)
        
    except Exception as e:
        logger.error(f"❌ Error fetching categories: {str(e)}")
        # Updated fallback to match your scraper
        fallback_categories = [
            {'name': 'Politics', 'count': 0, 'has_content': False},
            {'name': 'Culture', 'count': 0, 'has_content': False},
            {'name': 'India', 'count': 0, 'has_content': False},
            {'name': 'World', 'count': 0, 'has_content': False},
            {'name': 'Film and TV', 'count': 0, 'has_content': False},
            {'name': 'Music', 'count': 0, 'has_content': False},
            {'name': 'Books and Ideas', 'count': 0, 'has_content': False},
            {'name': 'Business and Economy', 'count': 0, 'has_content': False},
            {'name': 'Science and Technology', 'count': 0, 'has_content': False},
            {'name': 'In Picture', 'count': 0, 'has_content': False},
            {'name': 'Announcements', 'count': 0, 'has_content': False},
            {'name': 'The Field', 'count': 0, 'has_content': False},
            {'name': 'Pulse', 'count': 0, 'has_content': False}
        ]
        return Response(fallback_categories)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def scrape_category_news(request):
    """Enhanced scraping endpoint optimized for your UI workflow"""
    category = request.data.get('category')
    max_articles = request.data.get('max_articles', 10)
    
    if not category:
        return Response({
            'success': False,
            'error': 'Category is required',
            'message': 'Please select a category to scrape'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        logger.info(f"🚀 UI-triggered scraping: {category} by {request.user.username}")
        
        from scraper.scraper import ScrollNewscraper
        from scraper.summarizer import get_summarizer
        from django.utils import timezone
        
        # Create fresh scraper instance
        scraper = ScrollNewscraper()
        summarizer = get_summarizer()
        
        # Scrape with enhanced method
        articles = scraper.scrape_category(category, max_articles)
        
        if not articles:
            return Response({
                'success': False,
                'message': f'No articles found for {category}. This might be due to website changes or network issues.',
                'created_count': 0,
                'updated_count': 0,
                'category': category,
                'suggestions': [
                    'Try a different category',
                    'Check your internet connection',
                    'Try again in a few minutes'
                ]
            })
        
        created_count = 0
        updated_count = 0
        processed_articles = []
        
        for article_data in articles:
            try:
                # Enhance summary if needed
                if not article_data.get('summary_text') or len(article_data['summary_text']) < 20:
                    if article_data.get('full_news'):
                        try:
                            summary = summarizer.summarize_text(article_data['full_news'])
                            article_data['summary_text'] = summary or article_data['full_news'][:200] + '...'
                        except:
                            article_data['summary_text'] = article_data['full_news'][:200] + '...'
                
                # Check if article exists
                existing_article = News.objects.filter(
                    title=article_data['title'],
                    category=category
                ).first()
                
                if existing_article:
                    # Update existing article
                    existing_article.under_title = article_data.get('under_title', '')
                    existing_article.time_stamp = timezone.now()
                    existing_article.img = article_data.get('img', '')
                    existing_article.img_description = article_data.get('img_description', '')
                    existing_article.full_news = article_data.get('full_news', '')
                    existing_article.summary_text = article_data.get('summary_text', '')
                    existing_article.save()
                    updated_count += 1
                    processed_articles.append({
                        'id': existing_article.id,
                        'title': existing_article.title,
                        'status': 'updated'
                    })
                else:
                    # Create new article
                    new_article = News.objects.create(
                        title=article_data['title'],
                        under_title=article_data.get('under_title', ''),
                        time_stamp=timezone.now(),
                        img=article_data.get('img', ''),
                        img_description=article_data.get('img_description', ''),
                        full_news=article_data.get('full_news', ''),
                        summary_text=article_data.get('summary_text', ''),
                        category=category
                    )
                    created_count += 1
                    processed_articles.append({
                        'id': new_article.id,
                        'title': new_article.title,
                        'status': 'created'
                    })
                    
            except Exception as e:
                logger.error(f"❌ Error saving article: {e}")
                continue
        
        total_processed = created_count + updated_count
        
        # Create user-friendly response for UI
        if total_processed > 0:
            message = f'Successfully scraped {total_processed} articles from {category}!'
            if created_count > 0 and updated_count > 0:
                message += f' ({created_count} new, {updated_count} updated)'
            elif created_count > 0:
                message += f' ({created_count} new articles)'
            elif updated_count > 0:
                message += f' ({updated_count} articles updated)'
        else:
            message = f'No new articles found for {category}. The scraper ran successfully but found no new content.'
        
        return Response({
            'success': True,
            'message': message,
            'created_count': created_count,
            'updated_count': updated_count,
            'total_processed': total_processed,
            'category': category,
            'articles': processed_articles[:5]  # Return first 5 for UI preview
        })
        
    except Exception as e:
        error_msg = f'Scraping failed for {category}: {str(e)}'
        logger.error(f"❌ {error_msg}")
        return Response({
            'success': False,
            'error': error_msg,
            'message': 'Something went wrong while scraping. Please try again.',
            'category': category,
            'troubleshooting': [
                'Check your internet connection',
                'Try scraping a different category',
                'Contact support if the issue persists'
            ]
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_favorite_news(request):
    """Get news from favorite categories for Dashboard"""
    try:
        favorite_categories = UserFavoriteCategory.objects.filter(
            user=request.user
        ).values_list('category', flat=True)
        
        if not favorite_categories:
            return Response({
                'results': [],
                'count': 0,
                'message': 'No favorite categories set. Add some categories to see personalized news.',
                'next': None,
                'previous': None
            })
        
        queryset = News.objects.filter(
            category__in=favorite_categories
        ).order_by('-time_stamp')
        
        # Apply pagination for UI
        paginator = NewsListPagination()
        page = paginator.paginate_queryset(queryset, request)
        
        if page is not None:
            serializer = NewsListSerializer(page, many=True)
            return paginator.get_paginated_response(serializer.data)
        
        serializer = NewsListSerializer(queryset, many=True)
        return Response({
            'results': serializer.data,
            'count': len(serializer.data)
        })
        
    except Exception as e:
        logger.error(f"Error fetching favorite news: {e}")
        return Response({
            'results': [],
            'count': 0,
            'error': 'Failed to fetch favorite news'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def bulk_scrape_favorites(request):
    """Scrape all favorite categories at once - useful for Dashboard"""
    try:
        favorite_categories = UserFavoriteCategory.objects.filter(
            user=request.user
        ).values_list('category', flat=True)
        
        if not favorite_categories:
            return Response({
                'success': False,
                'message': 'No favorite categories to scrape. Add some favorites first.'
            })
        
        max_articles_per_category = request.data.get('max_articles', 5)
        results = {}
        total_created = 0
        total_updated = 0
        
        from scraper.scraper import ScrollNewscraper
        scraper = ScrollNewscraper()
        
        for category in favorite_categories:
            try:
                articles = scraper.scrape_category(category, max_articles_per_category)
                created, updated = 0, 0
                
                for article_data in articles:
                    # Save logic similar to above
                    existing = News.objects.filter(
                        title=article_data['title'], 
                        category=category
                    ).first()
                    
                    if existing:
                        # Update existing
                        existing.time_stamp = timezone.now()
                        existing.save()
                        updated += 1
                    else:
                        # Create new
                        News.objects.create(
                            title=article_data['title'],
                            category=category,
                            # ... other fields
                        )
                        created += 1
                
                results[category] = {'created': created, 'updated': updated}
                total_created += created
                total_updated += updated
                
            except Exception as e:
                logger.error(f"Error scraping {category}: {e}")
                results[category] = {'error': str(e)}
        
        return Response({
            'success': True,
            'message': f'Bulk scraping completed! {total_created + total_updated} articles processed.',
            'total_created': total_created,
            'total_updated': total_updated,
            'results': results
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
