from django.urls import path
from . import views

urlpatterns = [
    path('', views.NewsListView.as_view(), name='news_list'),
    path('<int:pk>/', views.NewsDetailView.as_view(), name='news_detail'),
    path('categories/', views.available_categories, name='available_categories'),
    path('favorites/', views.UserFavoriteCategoriesView.as_view(), name='user_favorites'),
    path('favorites/<str:category>/remove/', views.RemoveFavoriteCategoryView.as_view(), name='remove_favorite'),
    path('favorite-news/', views.user_favorite_news, name='user_favorite_news'),
    path('scrape/', views.scrape_category_news, name='scrape_category_news'),
]