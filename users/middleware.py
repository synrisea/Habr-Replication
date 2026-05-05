from django.shortcuts import redirect
from django.contrib import messages


class BanCheckMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated and request.user.is_banned:
            if request.path not in ('/users/logout/',):
                from django.contrib.auth import logout
                logout(request)
                messages.error(request, 'Your account has been banned.')
                return redirect('users:login')
        return self.get_response(request)
