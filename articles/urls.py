from django.urls import path
from . import views

app_name = 'articles'

urlpatterns = [
    path('', views.article_list, name='article_list'),
    path('popular/', views.popular_list, name='popular'),
    path('favorites/', views.favorites_list, name='favorites'),
    path('category/<slug:slug>/', views.category_detail, name='category_detail'),

    path('article/new/', views.article_create, name='article_create'),
    path('article/<slug:slug>/', views.article_detail, name='article_detail'),
    path('article/<slug:slug>/edit/', views.article_edit, name='article_edit'),
    path('article/<slug:slug>/delete/', views.article_delete, name='article_delete'),

    path('moderation/', views.pending_articles, name='pending_articles'),
    path('moderation/<int:pk>/approve/', views.approve_article, name='approve_article'),
    path('moderation/<int:pk>/reject/', views.reject_article, name='reject_article'),

    path('article/<slug:slug>/rate/', views.rate_article, name='rate_article'),
    path('article/<slug:slug>/react/', views.react_article, name='react_article'),
    path('article/<slug:slug>/bookmark/', views.bookmark_article, name='bookmark_article'),
]
