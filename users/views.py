from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count, Q

from .models import CustomUser
from .forms import UserRegistrationForm, UserLoginForm, UserProfileForm
from .decorators import admin_required, superadmin_required


def register_view(request):
    if request.user.is_authenticated:
        return redirect('articles:article_list')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}!')
            return redirect('articles:article_list')
    else:
        form = UserRegistrationForm()

    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('articles:article_list')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.is_banned:
                messages.error(request, 'Your account has been banned.')
                return redirect('users:login')
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            next_url = request.GET.get('next', '/')
            return redirect(next_url)
    else:
        form = UserLoginForm()

    return render(request, 'users/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('articles:article_list')


def profile_view(request, username):
    profile_user = get_object_or_404(CustomUser, username=username)
    articles = profile_user.article_set.filter(is_published=True).order_by('-created_at')

    context = {
        'profile_user': profile_user,
        'articles': articles,
    }
    return render(request, 'users/profile.html', context)


@login_required
def settings_view(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('users:settings')
    else:
        form = UserProfileForm(instance=request.user)

    return render(request, 'users/settings.html', {'form': form})


def authors_list_view(request):
    authors = CustomUser.objects.annotate(
        published_count=Count('article', filter=Q(article__is_published=True))
    ).filter(published_count__gt=0).order_by('-published_count')

    return render(request, 'users/authors_list.html', {'authors': authors})


@admin_required
def manage_users_view(request):
    users = CustomUser.objects.exclude(role=CustomUser.Role.SUPERADMIN).order_by('-date_joined')
    return render(request, 'users/manage_users.html', {'users_list': users})


@admin_required
def toggle_ban_view(request, user_id):
    target_user = get_object_or_404(CustomUser, id=user_id)

    if target_user.is_superadmin:
        messages.error(request, 'Cannot ban superadmin.')
        return redirect('users:manage_users')

    if target_user.role == CustomUser.Role.ADMIN and not request.user.is_superadmin:
        messages.error(request, 'Only superadmin can ban other admins.')
        return redirect('users:manage_users')

    target_user.is_banned = not target_user.is_banned
    target_user.save()

    status = 'banned' if target_user.is_banned else 'unbanned'
    messages.success(request, f'User {target_user.username} has been {status}.')
    return redirect('users:manage_users')


@superadmin_required
def set_role_view(request, user_id, role):
    target_user = get_object_or_404(CustomUser, id=user_id)

    if role not in dict(CustomUser.Role.choices):
        messages.error(request, 'Invalid role.')
        return redirect('users:manage_users')

    if target_user == request.user:
        messages.error(request, 'You cannot change your own role.')
        return redirect('users:manage_users')

    target_user.role = role
    target_user.save()

    messages.success(request, f'User {target_user.username} role changed to {target_user.get_role_display()}.')
    return redirect('users:manage_users')
