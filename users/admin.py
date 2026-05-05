from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_banned', 'date_joined')
    list_filter = ('role', 'is_banned', 'is_active')
    list_editable = ('role', 'is_banned')
    search_fields = ('username', 'email')
    ordering = ('-date_joined',)

    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {
            'fields': ('role', 'is_banned', 'avatar', 'bio'),
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Additional', {
            'fields': ('role', 'email'),
        }),
    )

    actions = ['ban_users', 'unban_users', 'make_admin', 'make_user']

    @admin.action(description='Ban selected users')
    def ban_users(self, request, queryset):
        queryset.exclude(role=CustomUser.Role.SUPERADMIN).update(is_banned=True)

    @admin.action(description='Unban selected users')
    def unban_users(self, request, queryset):
        queryset.update(is_banned=False)

    @admin.action(description='Make Admin')
    def make_admin(self, request, queryset):
        queryset.exclude(role=CustomUser.Role.SUPERADMIN).update(role=CustomUser.Role.ADMIN)

    @admin.action(description='Remove Admin role')
    def make_user(self, request, queryset):
        queryset.exclude(role=CustomUser.Role.SUPERADMIN).update(role=CustomUser.Role.USER)
