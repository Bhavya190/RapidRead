from rest_framework import serializers
from .models import News, UserFavoriteCategory
import logging

class NewsSerializer(serializers.ModelSerializer):
    class Meta:
        model = News
        fields = [
            'id', 'title', 'under_title', 'time_stamp', 'img', 
            'img_description', 'full_news', 'summary_text', 
            'category', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class NewsListSerializer(serializers.ModelSerializer):
    """Serializer for news list view (without full content)"""
    class Meta:
        model = News
        fields = [
            'id', 'title', 'under_title', 'time_stamp', 'img', 
            'img_description', 'summary_text', 'category', 'created_at'
        ]


class UserFavoriteCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = UserFavoriteCategory
        fields = ['id', 'category', 'created_at']
        read_only_fields = ['id', 'created_at']

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class CategorySerializer(serializers.Serializer):
    """Serializer for available categories"""
    name = serializers.CharField()
    count = serializers.IntegerField()