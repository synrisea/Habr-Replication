from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/<str:username>/', views.profile_view, name='profile'),
    path('settings/', views.settings_view, name='settings'),
    path('authors/', views.authors_list_view, name='authors'),
    path('manage/', views.manage_users_view, name='manage_users'),
    path('ban/<int:user_id>/', views.toggle_ban_view, name='toggle_ban'),
    path('role/<int:user_id>/<str:role>/', views.set_role_view, name='set_role'),
]
