from functools import wraps
from django.http import HttpResponseForbidden
from django.shortcuts import redirect


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('users:login')
        if not request.user.is_admin_user:
            return HttpResponseForbidden('Access denied. Administrator role required.')
        return view_func(request, *args, **kwargs)
    return wrapper


def superadmin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('users:login')
        if not request.user.is_superadmin:
            return HttpResponseForbidden('Access denied. Superadmin role required.')
        return view_func(request, *args, **kwargs)
    return wrapper
