from django.contrib import admin
from .models import Article, Category, Rating, Reaction, Bookmark


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'is_published', 'views_count', 'created_at')
    list_filter = ('is_published', 'category', 'created_at')
    list_editable = ('is_published',)
    search_fields = ('title', 'content')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('views_count', 'created_at', 'updated_at')
    date_hierarchy = 'created_at'

    actions = ['approve_articles', 'reject_articles']

    @admin.action(description='Approve selected articles')
    def approve_articles(self, request, queryset):
        queryset.update(is_published=True)

    @admin.action(description='Unpublish selected articles')
    def reject_articles(self, request, queryset):
        queryset.update(is_published=False)


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('user', 'article', 'score', 'created_at')
    list_filter = ('score',)


@admin.register(Reaction)
class ReactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'article', 'reaction_type', 'created_at')
    list_filter = ('reaction_type',)


@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ('user', 'article', 'created_at')
