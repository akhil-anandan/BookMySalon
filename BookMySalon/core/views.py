from pyexpat.errors import messages
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import datetime, date, timedelta

from accounts.models import User, Salon
from core.models import Service
from .models import (
    Cart,
    CartItem,
    Appointment,
    AppointmentService
)



# ---------- LOGIN ----------
def login_view(request):
    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get('username'),
            password=request.POST.get('password')
        )

        if user:
            login(request, user)

            if user.is_superuser or user.role == 'ADMIN':
                return redirect('/admin/')
            elif user.role == 'SHOP_OWNER':
                return redirect('shop_owner_dashboard')
            else:
                return redirect('customer_dashboard')

        return render(request, 'auth/login.html', {
            'error': 'Invalid username or password'
        })

    return render(request, 'auth/login.html')


# ---------- REGISTER ----------
def register_view(request):
    if request.method == "POST":
        user = User.objects.create_user(
            username=request.POST['username'],
            password=request.POST['password'],
            role=request.POST['role']
        )
        login(request, user)

        if user.role == 'SHOP_OWNER':
            return redirect('add_salon')

        return redirect('customer_dashboard')

    return render(request, 'auth/register.html')


# ---------- SHOP OWNER DASHBOARD ----------
@login_required
def shop_owner_dashboard(request):
    if request.user.role != 'SHOP_OWNER':
        return redirect('login')

    salon = getattr(request.user, 'salon', None)
    services = salon.services.all() if salon else []

    return render(request, 'shop_owner/shop_owner.html', {
        'salon': salon,
        'services': services
    })



# ---------- CUSTOMER DASHBOARD ----------
@login_required
def customer_dashboard(request):
    if request.user.role != 'CUSTOMER':
        return redirect('login')

    return render(request, 'customer/customer.html')


# ---------- ADD SALON ----------
@login_required
def add_salon(request):
    if request.user.role != 'SHOP_OWNER':
        return redirect('login')

    if hasattr(request.user, 'salon'):
        return redirect('shop_owner_dashboard')

    if request.method == "POST":
        Salon.objects.create(
            owner=request.user,
            name=request.POST['name'],
            phone=request.POST['phone'],
            email=request.POST['email'],
            shop_no=request.POST['shop_no'],
            street=request.POST['street'],
            landmark=request.POST.get('landmark', ''),
            city=request.POST['city'],
            district=request.POST['district'],
            state=request.POST['state'],
            pincode=request.POST['pincode'],
            shop_license_number=request.POST['shop_license_number'],
            shop_license_document=request.FILES.get('shop_license_document'),
            gst_number=request.POST.get('gst_number', ''),
            pan_number=request.POST.get('pan_number', ''),
            map_link=request.POST.get('map_link', ''),
            website=request.POST.get('website', ''),
        )
        return redirect('shop_owner_dashboard')

    return render(request, 'shop_owner/add_salon.html')



# ---------- SERVICE CATEGORIES ----------
@login_required
def service_categories(request):
    if request.user.role != 'SHOP_OWNER':
        return redirect('login')

    if not hasattr(request.user, 'salon'):
        return redirect('add_salon')

    categories = [
        'Hair', 'Beard', 'Facial',
        'Skin', 'Massage', 'Bridal', 'Packages'
    ]

    return render(request, 'services/service_categories.html', {
        'categories': categories
    })


# ---------- CATEGORY SERVICES ----------
@login_required
def category_services(request, category):
    if request.user.role != 'SHOP_OWNER':
        return redirect('login')

    if not hasattr(request.user, 'salon'):
        return redirect('add_salon')

    service_map = {
        'Hair': ['Hair Cut', 'Hair Wash', 'Hair Color', 'Hair Spa'],
        'Beard': ['Beard Trim', 'Beard Styling', 'Beard Color'],
        'Facial': ['Basic Facial', 'Gold Facial', 'Anti-Aging Facial'],
        'Skin': ['Clean Up', 'Detan', 'Acne Treatment'],
        'Massage': ['Head Massage', 'Body Massage'],
        'Bridal': ['Bridal Makeup', 'Pre-Bridal Package'],
        'Packages': ['Groom Package', 'Monthly Package'],
    }

    services = service_map.get(category, [])  # ✅ LIST

    return render(request, 'services/category_services.html', {
        'category': category,
        'services': services
    })



# ---------- ADD SERVICE (MULTIPLE TIMES) ----------
@login_required
def add_service(request, category, service_name):
    if request.user.role != 'SHOP_OWNER':
        return redirect('login')

    salon = request.user.salon

    existing_services = Service.objects.filter(
        salon=salon,
        category=category
    )

    if request.method == 'POST':
        Service.objects.create(
            salon=salon,
            category=category,
            name=service_name,
            price=request.POST['price'],
            duration=request.POST['duration'],
            gender=request.POST['gender'],
            description=request.POST.get('description', '')
        )
        return redirect('add_service', category=category, service_name=service_name)

    return render(request, 'shop_owner/add_service.html', {
    'category': category,
    'service_name': service_name,
    'existing_services': existing_services
})


# ---------- CUSTOMER → BROWSE SALONS ----------
@login_required
def customer_salons(request):
    if request.user.role != 'CUSTOMER':
        return redirect('login')

    salons = Salon.objects.all()

    return render(request, 'customer/salons.html', {
        'salons': salons
    })
    
@login_required
def view_salon_details(request, salon_id):
    if request.user.role != 'CUSTOMER':
        return redirect('login')

    salon = Salon.objects.get(id=salon_id)
    services = Service.objects.filter(salon=salon)

    return render(request, 'customer/view_salon_details.html', {
        'salon': salon,
        'services': services
    })


# 👤 CUSTOMER → VIEW SALON SERVICES
@login_required
def customer_salon_services(request, salon_id):
    # 🔐 Only customers
    if request.user.role != 'CUSTOMER':
        return redirect('login')

    # 🏪 Get salon
    salon = get_object_or_404(Salon, id=salon_id)

    # ✅ FETCH SERVICES (THIS WAS MISSING / WRONG)
    services = Service.objects.filter(salon=salon)

    return render(request, 'customer/view_salon_details.html', {
        'salon': salon,
        'services': services
    })



# ---------- CUSTOMER → CART MANAGEMENT ----------

@login_required
def add_to_cart(request, service_id):
    if request.user.role != 'CUSTOMER':
        return redirect('login')

    service = get_object_or_404(Service, id=service_id)

    cart, created = Cart.objects.get_or_create(user=request.user)

    CartItem.objects.get_or_create(
        cart=cart,
        service=service
    )

    return redirect('view_cart')


@login_required
def view_cart(request):
    if request.user.role != 'CUSTOMER':
        return redirect('login')

    cart, created = Cart.objects.get_or_create(user=request.user)

    return render(request, 'customer/cart.html', {
        'cart': cart
    })


@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    item.delete()

    return redirect('view_cart')



# ---------- CUSTOMER → BOOK APPOINTMENT ----------

@login_required
def book_appointment(request):
    if request.user.role != 'CUSTOMER':
        return redirect('login')

    if request.method == 'POST':
        date_str = request.POST.get('appointment_date')
        
        if not date_str:
            messages.error(request, "Please select a date")
            return redirect('view_cart')
        
        try:
            appointment_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            messages.error(request, "Invalid date format")
            return redirect('view_cart')
        
        # Check if date is in the past
        if appointment_date < date.today():
            messages.error(request, "Cannot book appointments in the past")
            return redirect('view_cart')
        
        # Get cart
        cart = Cart.objects.filter(user=request.user).prefetch_related('items__service').first()
        if not cart or not cart.items.exists():
            messages.error(request, "Your cart is empty")
            return redirect('customer_dashboard')
        
        # Get salon from first service
        salon = cart.items.first().service.salon
        
        # Calculate next token number for the selected date
        last_appointment = (
            Appointment.objects
            .filter(salon=salon, date=appointment_date)
            .order_by('-token_number')
            .first()
        )
        
        next_token = last_appointment.token_number + 1 if last_appointment else 1
        
        # Create appointment
        appointment = Appointment.objects.create(
            customer=request.user,
            salon=salon,
            date=appointment_date,
            token_number=next_token,
            status='WAITING'
        )
        
        # Add services to appointment
        for item in cart.items.all():
            AppointmentService.objects.create(
                appointment=appointment,
                service=item.service
            )
        
        # Clear cart
        cart.items.all().delete()
        
        messages.success(
            request,
            f"Booking confirmed for {appointment_date}! Your token number is {next_token}"
        )
        
        return redirect('booking_success')
    
    # GET request - show booking form
    cart = Cart.objects.filter(user=request.user).prefetch_related('items__service').first()
    if not cart or not cart.items.exists():
        messages.error(request, "Your cart is empty")
        return redirect('customer_dashboard')
    
    return render(request, 'customer/book_appointment.html', {
        'cart': cart,
        'today': date.today().strftime("%Y-%m-%d"),
        'max_date': (date.today() + timedelta(days=30)).strftime("%Y-%m-%d")  # Allow booking up to 30 days in advance
    })


@login_required
def booking_success(request):
    # Get the latest appointment for this customer
    appointment = (
        Appointment.objects
        .filter(customer=request.user)
        .order_by('-created_at')
        .first()
    )
    
    if not appointment:
        messages.error(request, "No appointment found")
        return redirect('customer_dashboard')
    
    # Get currently serving appointment for the same salon and date
    serving = Appointment.objects.filter(
        salon=appointment.salon,
        date=appointment.date,
        status='SERVING'
    ).first()
    
    # Count appointments ahead in queue (WAITING status with lower token number)
    ahead = Appointment.objects.filter(
        salon=appointment.salon,
        date=appointment.date,
        status='WAITING',
        token_number__lt=appointment.token_number
    ).count()
    
    return render(request, 'customer/booking_success.html', {
        'appointment': appointment,
        'serving': serving,
        'ahead': ahead
    })


# ---------- SHOP OWNER → MANAGE APPOINTMENTS ----------

@login_required
def confirm_appointment(request, appointment_id):
    if request.user.role != 'SHOP_OWNER':
        return redirect('login')

    appointment = get_object_or_404(
        Appointment,
        id=appointment_id,
        salon__owner=request.user
    )

    appointment.status = 'CONFIRMED'
    appointment.save()

    messages.success(request, "Booking confirmed")
    return redirect('shop_owner_dashboard')


@login_required
def complete_appointment(request, appointment_id):
    if request.user.role != 'SHOP_OWNER':
        return redirect('login')

    appointment = get_object_or_404(
        Appointment,
        id=appointment_id,
        salon__owner=request.user
    )

    appointment.status = 'COMPLETED'
    appointment.save()

    messages.success(request, "Service completed")
    return redirect('shop_owner_dashboard')



@login_required
def salon_bookings(request):
    if request.user.role != 'SHOP_OWNER':
        return redirect('login')

    # 🔒 Get salon owned by this user
    salon = Salon.objects.filter(owner=request.user).first()

    if not salon:
        return render(request, 'shop_owner/shop_owner.html', {
            'salon': None
        })

    # Get selected date from request or default to today
    selected_date = request.GET.get('date')
    if selected_date:
        try:
            selected_date = datetime.strptime(selected_date, "%Y-%m-%d").date()
        except ValueError:
            selected_date = date.today()
    else:
        selected_date = date.today()

    # 🔥 Get appointments for selected date
    appointments = (
        Appointment.objects
        .filter(salon=salon, date=selected_date)
        .select_related('customer')
        .prefetch_related('services__service')
        .order_by('token_number')
    )

    return render(request, 'shop_owner/salon_bookings.html', {
        'salon': salon,
        'appointments': appointments,
        'selected_date': selected_date
    })



# ---------- SHOP OWNER → SALON QUEUE ----------

@login_required
def salon_queue(request):
    if request.user.role != 'SHOP_OWNER':
        return redirect('login')

    salon = request.user.salon
    
    # Get selected date from request or default to today
    selected_date = request.GET.get('date')
    if selected_date:
        try:
            selected_date = datetime.strptime(selected_date, "%Y-%m-%d").date()
        except ValueError:
            selected_date = date.today()
    else:
        selected_date = date.today()

    appointments = Appointment.objects.filter(
        salon=salon,
        date=selected_date
    ).prefetch_related('services__service').order_by('token_number')

    # Get currently serving customer
    serving_appointment = appointments.filter(status='SERVING').first()

    return render(request, 'shop_owner/salon_queue.html', {
        'salon': salon,
        'appointments': appointments,
        'serving_appointment': serving_appointment,
        'selected_date': selected_date
    })


# ---------- SHOP OWNER → START SERVICE ----------

@login_required
def start_service(request, appointment_id):
    appointment = get_object_or_404(
        Appointment,
        id=appointment_id,
        salon__owner=request.user
    )

    # Update all SERVING appointments for the same date to WAITING
    Appointment.objects.filter(
        salon=appointment.salon,
        date=appointment.date,
        status='SERVING'
    ).update(status='WAITING')

    # Start service for this appointment
    appointment.status = 'SERVING'
    appointment.save()

    return redirect('salon_queue')


# ---------- SHOP OWNER → COMPLETE SERVICE ----------

@login_required
def complete_service(request, appointment_id):
    appointment = get_object_or_404(
        Appointment,
        id=appointment_id,
        salon__owner=request.user
    )

    appointment.status = 'COMPLETED'
    appointment.save()

    return redirect('salon_queue')


# ---------- CUSTOMER → VIEW QUEUE STATUS ----------

@login_required
def my_appointments(request):
    if request.user.role != 'CUSTOMER':
        return redirect('login')
    
    appointments = (
        Appointment.objects
        .filter(customer=request.user)
        .select_related('salon')
        .prefetch_related('services__service')
        .order_by('-date', '-created_at')
    )
    
    return render(request, 'customer/my_appointments.html', {
        'appointments': appointments
    })


@login_required
def appointment_status(request, appointment_id):
    if request.user.role != 'CUSTOMER':
        return redirect('login')
    
    appointment = get_object_or_404(
        Appointment,
        id=appointment_id,
        customer=request.user
    )
    
    # Get currently serving appointment for the same salon and date
    serving = Appointment.objects.filter(
        salon=appointment.salon,
        date=appointment.date,
        status='SERVING'
    ).first()
    
    # Count appointments ahead in queue (WAITING status with lower token number)
    ahead = Appointment.objects.filter(
        salon=appointment.salon,
        date=appointment.date,
        status='WAITING',
        token_number__lt=appointment.token_number
    ).count()
    
    # Count total appointments for the day
    total_today = Appointment.objects.filter(
        salon=appointment.salon,
        date=appointment.date
    ).count()
    
    # Get completed appointments count
    completed = Appointment.objects.filter(
        salon=appointment.salon,
        date=appointment.date,
        status='COMPLETED'
    ).count()
    
    return render(request, 'customer/appointment_status.html', {
        'appointment': appointment,
        'serving': serving,
        'ahead': ahead,
        'total_today': total_today,
        'completed': completed
    })
    
    
    
    
# ---------- CUSTOMER → CANCEL APPOINTMENT ----------
    
@login_required
def cancel_appointment(request, appointment_id):
    if request.user.role != 'CUSTOMER':
        return redirect('login')
    
    appointment = get_object_or_404(
        Appointment,
        id=appointment_id,
        customer=request.user
    )
    
    if appointment.status == 'WAITING':
        appointment.status = 'CANCELLED'
        appointment.save()
        messages.success(request, "Appointment cancelled successfully")
    else:
        messages.error(request, "Cannot cancel appointment that is already in progress")
    
    return redirect('my_appointments')