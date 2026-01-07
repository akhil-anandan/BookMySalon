from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from core.models import Service

from accounts.decorators import admin_required, shop_owner_required, customer_required

# 🔁 Central RBAC redirect
@login_required
def redirect_after_login(request):
    user = request.user

    # Superuser first
    if user.is_superuser:
        return redirect('admin_dashboard')

    if user.role == 'ADMIN':
        return redirect('admin_dashboard')
    elif user.role == 'SHOP_OWNER':
        return redirect('shop_owner_dashboard')
    elif user.role == 'CUSTOMER':
        return redirect('customer_dashboard')

    return redirect('login')


@admin_required
def admin_dashboard(request):
    return render(request, 'admin_dashboard.html')


@login_required
def shop_owner_dashboard(request):
    if request.user.role != 'SHOP_OWNER':
        return redirect('login')

    salon = getattr(request.user, 'salon', None)

    return render(request, 'shop_owner/shop_owner.html', {
        'salon': salon
    })


@login_required
def view_salon_details(request):
    if request.user.role != 'SHOP_OWNER':
        return redirect('login')

    salon = getattr(request.user, 'salon', None)

    if not salon:
        return redirect('shop_owner_dashboard')

    services = salon.services.all()

    return render(request, 'customer/view_salon_details.html', {
        'salon': salon,
        'services': services
    })






@login_required
def customer_dashboard(request):
    if request.user.role != 'CUSTOMER':
        return redirect('login')

    return render(request, 'customer/customer.html')


# Logout View-------

from django.contrib.auth import logout

def logout_view(request):
    logout(request)
    return redirect('login')



from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from core.models import Service

@login_required
def view_salon_details(request):
    salon = request.user.salon
    services = Service.objects.filter(salon=salon)

    return render(request, "accounts/salon_details.html", {
        "salon": salon,
        "services": services
    })


from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from core.models import Service

@login_required
def view_salon_details(request):
    salon = request.user.salon
    services = Service.objects.filter(salon=salon)

    return render(request, "accounts/salon_details.html", {
        "salon": salon,
        "services": services
    })
