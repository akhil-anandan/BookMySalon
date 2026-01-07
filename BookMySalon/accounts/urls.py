from django.urls import path
from . import views

urlpatterns = [
    path('redirect/', views.redirect_after_login, name='redirect_after_login'),

    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('shop-dashboard/', views.shop_owner_dashboard, name='shop_owner_dashboard'),
    path('customer-dashboard/', views.customer_dashboard, name='customer_dashboard'),
    path('salon/details/', views.view_salon_details, name='view_salon_details'),
    path('logout/', views.logout_view, name='logout'),
]
