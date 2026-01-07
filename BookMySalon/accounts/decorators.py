from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from pyparsing import wraps

def admin_required(view_func):
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.is_superuser or request.user.role == 'ADMIN':
            return view_func(request, *args, **kwargs)
        return redirect('login')
    return wrapper


def shop_owner_required(view_func):
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.role == 'SHOP_OWNER':
            return view_func(request, *args, **kwargs)
        return redirect('login')
    return wrapper


def customer_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.role == 'CUSTOMER':
            return view_func(request, *args, **kwargs)
        return redirect('login')
    return wrapper
