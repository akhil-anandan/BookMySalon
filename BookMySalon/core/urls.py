from django.urls import path
from . import views

urlpatterns = [
    # ---------- AUTH ----------
    path('', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),

    # ---------- DASHBOARDS ----------
    path('shop-dashboard/', views.shop_owner_dashboard, name='shop_owner_dashboard'),
    path('customer-dashboard/', views.customer_dashboard, name='customer_dashboard'),

    # ---------- SALON MANAGEMENT ----------
    path('add-salon/', views.add_salon, name='add_salon'),

    # ---------- SERVICE MANAGEMENT ----------
    path('services/', views.service_categories, name='service_categories'),
    path('services/<str:category>/', views.category_services, name='category_services'),
    path('services/<str:category>/<str:service_name>/', views.add_service, name='add_service'),

    # ---------- CUSTOMER: BROWSE SALONS ----------
    path('salons/', views.customer_salons, name='customer_salons'),
    path('salon/<int:salon_id>/', views.view_salon_details, name='view_salon_details'),
    path('salon/<int:salon_id>/services/', views.customer_salon_services, name='customer_salon_services'),

    # ---------- CUSTOMER: CART MANAGEMENT ----------
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/add/<int:service_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),

    # ---------- CUSTOMER: APPOINTMENTS (TOKEN SYSTEM) ----------
    path('book-appointment/', views.book_appointment, name='book_appointment'),
    path('booking-success/', views.booking_success, name='booking_success'),
    path('my-appointments/', views.my_appointments, name='my_appointments'),
    path('appointment-status/<int:appointment_id>/', views.appointment_status, name='appointment_status'),

    # ---------- SHOP OWNER: APPOINTMENT MANAGEMENT ----------
    path('shop-owner/bookings/', views.salon_bookings, name='salon_bookings'),
    path('shop-owner/queue/', views.salon_queue, name='salon_queue'),
    path('appointment/<int:appointment_id>/confirm/', views.confirm_appointment, name='confirm_appointment'),
    path('appointment/<int:appointment_id>/complete/', views.complete_appointment, name='complete_appointment'),
    path('start-service/<int:appointment_id>/', views.start_service, name='start_service'),
    path('complete-service/<int:appointment_id>/', views.complete_service, name='complete_service'),
    path('appointment/<int:appointment_id>/cancel/', views.cancel_appointment, name='cancel_appointment'),
]