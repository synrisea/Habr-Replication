from django import template

register = template.Library()


@register.filter
def is_superadmin(user):
    return user.is_authenticated and user.is_superadmin


@register.filter
def is_admin_user(user):
    return user.is_authenticated and user.is_admin_user


@register.filter
def is_regular_user(user):
    return user.is_authenticated and user.is_regular_user
