from django.contrib import admin
from .models import News, UserFavoriteCategory


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'time_stamp', 'created_at')
    list_filter = ('category', 'time_stamp', 'created_at')
    search_fields = ('title', 'category', 'summary_text')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Article Info', {
            'fields': ('title', 'under_title', 'category', 'time_stamp')
        }),
        ('Content', {
            'fields': ('full_news', 'summary_text')
        }),
        ('Media', {
            'fields': ('img', 'img_description')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(UserFavoriteCategory)
class UserFavoriteCategoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'category', 'created_at')
    list_filter = ('category', 'created_at')
    search_fields = ('user__username', 'category')
