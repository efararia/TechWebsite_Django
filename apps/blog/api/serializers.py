"""
Blog API Serializers
"""

from rest_framework import serializers
from ..models import Post, Category


class CategorySerializer(serializers.ModelSerializer):
    """Category serializer"""
    post_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'color', 'post_count']
    
    def get_post_count(self, obj):
        return obj.get_post_count()


class PostListSerializer(serializers.ModelSerializer):
    """Post list serializer with minimal fields"""
    author = serializers.StringRelatedField()
    category = CategorySerializer(read_only=True)
    tags = serializers.StringRelatedField(many=True)
    
    class Meta:
        model = Post
        fields = [
            'id', 'title', 'slug', 'author', 'category', 'tags',
            'excerpt', 'featured_image', 'published_at', 'views_count',
            'reading_time', 'is_featured'
        ]


class PostDetailSerializer(serializers.ModelSerializer):
    """Post detail serializer with full fields"""
    author = serializers.StringRelatedField()
    category = CategorySerializer(read_only=True)
    tags = serializers.StringRelatedField(many=True)
    
    class Meta:
        model = Post
        fields = [
            'id', 'title', 'slug', 'author', 'category', 'tags',
            'excerpt', 'content', 'featured_image', 'published_at',
            'views_count', 'reading_time', 'is_featured', 'allow_comments',
            'meta_description', 'meta_keywords'
        ]
