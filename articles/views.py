from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Avg, Count, Q
from django.core.paginator import Paginator

from .models import Article, Category, Rating, Reaction, Bookmark
from .forms import ArticleForm
from users.decorators import admin_required


def article_list(request):
    articles = Article.objects.filter(is_published=True).select_related('author', 'category')
    paginator = Paginator(articles, 10)
    page = request.GET.get('page')
    articles = paginator.get_page(page)
    return render(request, 'articles/article_list.html', {
        'articles': articles,
        'page_title': 'Articles',
        'active_nav': 'articles',
    })


def popular_list(request):
    articles = Article.objects.filter(is_published=True).annotate(
        avg_rating=Avg('ratings__score'),
        rating_count=Count('ratings')
    ).filter(avg_rating__gte=4, rating_count__gte=1).order_by('-avg_rating')

    paginator = Paginator(articles, 10)
    page = request.GET.get('page')
    articles = paginator.get_page(page)
    return render(request, 'articles/article_list.html', {
        'articles': articles,
        'page_title': 'Popular',
        'active_nav': 'popular',
    })


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)
    articles = Article.objects.filter(
        is_published=True, category=category
    ).select_related('author', 'category')

    paginator = Paginator(articles, 10)
    page = request.GET.get('page')
    articles = paginator.get_page(page)
    return render(request, 'articles/article_list.html', {
        'articles': articles,
        'page_title': f'Category: {category.name}',
        'active_nav': 'categories',
        'current_category': category,
    })


@login_required
def favorites_list(request):
    bookmark_ids = Bookmark.objects.filter(user=request.user).values_list('article_id', flat=True)
    articles = Article.objects.filter(
        id__in=bookmark_ids, is_published=True
    ).select_related('author', 'category')

    paginator = Paginator(articles, 10)
    page = request.GET.get('page')
    articles = paginator.get_page(page)
    return render(request, 'articles/article_list.html', {
        'articles': articles,
        'page_title': 'Favorites',
        'active_nav': 'favorites',
    })




def article_detail(request, slug):
    article = get_object_or_404(Article, slug=slug)

    if not article.is_published:
        if not request.user.is_authenticated:
            return redirect('articles:article_list')
        if request.user != article.author and not request.user.is_admin_user:
            return redirect('articles:article_list')

    Article.objects.filter(pk=article.pk).update(views_count=models.F('views_count') + 1)

    user_rating = None
    user_reaction = None
    is_bookmarked = False

    if request.user.is_authenticated:
        user_rating_obj = Rating.objects.filter(user=request.user, article=article).first()
        user_rating = user_rating_obj.score if user_rating_obj else None

        user_reaction_obj = Reaction.objects.filter(user=request.user, article=article).first()
        user_reaction = user_reaction_obj.reaction_type if user_reaction_obj else None

        is_bookmarked = Bookmark.objects.filter(user=request.user, article=article).exists()

    context = {
        'article': article,
        'user_rating': user_rating,
        'user_reaction': user_reaction,
        'is_bookmarked': is_bookmarked,
    }
    return render(request, 'articles/article_detail.html', context)




@login_required
def article_create(request):
    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            # Admins and superadmins can publish directly
            if request.user.is_admin_user:
                article.is_published = True
            article.save()
            if article.is_published:
                messages.success(request, 'Article published!')
            else:
                messages.info(request, 'Article sent for moderation. Admin will review it soon.')
            return redirect('articles:article_detail', slug=article.slug)
    else:
        form = ArticleForm()

    return render(request, 'articles/article_form.html', {
        'form': form,
        'form_title': 'New Article',
    })


@login_required
def article_edit(request, slug):
    article = get_object_or_404(Article, slug=slug)

    if article.author != request.user and not request.user.is_admin_user:
        messages.error(request, 'You do not have permission to edit this article.')
        return redirect('articles:article_detail', slug=article.slug)

    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            article = form.save(commit=False)
            # If regular user edits, send back to moderation
            if not request.user.is_admin_user:
                article.is_published = False
                messages.info(request, 'Article updated and sent for re-moderation.')
            else:
                messages.success(request, 'Article updated!')
            article.save()
            return redirect('articles:article_detail', slug=article.slug)
    else:
        form = ArticleForm(instance=article)

    return render(request, 'articles/article_form.html', {
        'form': form,
        'form_title': 'Edit Article',
        'article': article,
    })


@login_required
def article_delete(request, slug):
    article = get_object_or_404(Article, slug=slug)

    if article.author != request.user and not request.user.is_admin_user:
        messages.error(request, 'You do not have permission to delete this article.')
        return redirect('articles:article_detail', slug=article.slug)

    if request.method == 'POST':
        article.delete()
        messages.success(request, 'Article deleted.')
        return redirect('articles:article_list')

    return render(request, 'articles/article_confirm_delete.html', {'article': article})




@admin_required
def pending_articles(request):
    articles = Article.objects.filter(is_published=False).select_related('author', 'category')
    return render(request, 'articles/pending_list.html', {'articles': articles})


@admin_required
def approve_article(request, pk):
    article = get_object_or_404(Article, pk=pk)
    article.is_published = True
    article.save()
    messages.success(request, f'Article "{article.title}" approved.')
    return redirect('articles:pending_articles')


@admin_required
def reject_article(request, pk):
    article = get_object_or_404(Article, pk=pk)
    title = article.title
    article.delete()
    messages.success(request, f'Article "{title}" rejected and deleted.')
    return redirect('articles:pending_articles')




@login_required
def rate_article(request, slug):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=405)

    article = get_object_or_404(Article, slug=slug)
    try:
        score = int(request.POST.get('score', 0))
        if score < 1 or score > 5:
            raise ValueError
    except (ValueError, TypeError):
        return JsonResponse({'error': 'Invalid score'}, status=400)

    rating, created = Rating.objects.update_or_create(
        user=request.user,
        article=article,
        defaults={'score': score}
    )

    return JsonResponse({
        'success': True,
        'average_rating': article.average_rating,
        'ratings_count': article.ratings_count,
        'user_score': score,
    })


@login_required
def react_article(request, slug):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=405)

    article = get_object_or_404(Article, slug=slug)
    reaction_type = request.POST.get('reaction_type')

    if reaction_type not in ('like', 'dislike'):
        return JsonResponse({'error': 'Invalid reaction'}, status=400)

    existing = Reaction.objects.filter(user=request.user, article=article).first()

    if existing:
        if existing.reaction_type == reaction_type:
            # Toggle off
            existing.delete()
            user_reaction = None
        else:
            # Switch reaction
            existing.reaction_type = reaction_type
            existing.save()
            user_reaction = reaction_type
    else:
        Reaction.objects.create(
            user=request.user,
            article=article,
            reaction_type=reaction_type
        )
        user_reaction = reaction_type

    return JsonResponse({
        'success': True,
        'likes_count': article.likes_count,
        'dislikes_count': article.dislikes_count,
        'user_reaction': user_reaction,
    })


@login_required
def bookmark_article(request, slug):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=405)

    article = get_object_or_404(Article, slug=slug)
    bookmark = Bookmark.objects.filter(user=request.user, article=article)

    if bookmark.exists():
        bookmark.delete()
        is_bookmarked = False
    else:
        Bookmark.objects.create(user=request.user, article=article)
        is_bookmarked = True

    return JsonResponse({
        'success': True,
        'is_bookmarked': is_bookmarked,
        'bookmarks_count': article.bookmarks_count,
    })


from django.db import models
