from django.db import models
from django.contrib.auth.models import User


class News(models.Model):
    title = models.CharField(max_length=255)
    under_title = models.CharField(max_length=255)
    time_stamp = models.DateTimeField()
    img = models.URLField()
    img_description = models.TextField()
    full_news = models.TextField()
    summary_text = models.TextField()
    category = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-time_stamp']
        verbose_name_plural = 'News'

    def __str__(self):
        return self.title


class UserFavoriteCategory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorite_categories')
    category = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'category')
        verbose_name = 'User Favorite Category'
        verbose_name_plural = 'User Favorite Categories'

    def __str__(self):
        return f"{self.user.username} - {self.category}"
