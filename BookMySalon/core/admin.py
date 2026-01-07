from django.contrib import admin
from .models import (
    Service, Cart, CartItem, 
    Appointment, AppointmentService
)

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'salon', 'category', 'price', 'duration', 'is_active')
    list_filter = ('category', 'gender', 'is_active', 'salon')
    search_fields = ('name', 'description', 'salon__name')
    list_editable = ('price', 'duration', 'is_active')

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'total_price', 'total_duration')
    search_fields = ('user__username',)
    
    def total_price(self, obj):
        return obj.total_price()
    total_price.short_description = 'Total Price'
    
    def total_duration(self, obj):
        return obj.total_duration()
    total_duration.short_description = 'Total Duration (min)'

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'service', 'quantity')
    list_filter = ('service__category',)
    search_fields = ('cart__user__username', 'service__name')

class AppointmentServiceInline(admin.TabularInline):
    model = AppointmentService
    extra = 1
    readonly_fields = ('created_at',)

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        'token_number', 'date', 'salon', 'customer', 
        'status', 'get_queue_position', 'get_estimated_wait'
    )
    list_filter = ('status', 'date', 'salon')
    search_fields = ('customer__username', 'salon__name', 'token_number')
    inlines = [AppointmentServiceInline]
    readonly_fields = ('created_at', 'updated_at', 'get_queue_position', 'get_estimated_wait')
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('customer', 'salon', 'date', 'token_number', 'status')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def get_queue_position(self, obj):
        """Calculate queue position dynamically"""
        queue_info = obj.get_queue_info()
        return queue_info['position']
    get_queue_position.short_description = 'Queue Position'
    
    def get_estimated_wait(self, obj):
        """Calculate estimated wait time dynamically"""
        queue_info = obj.get_queue_info()
        return f"{queue_info['estimated_wait_time']} min"
    get_estimated_wait.short_description = 'Estimated Wait'

@admin.register(AppointmentService)
class AppointmentServiceAdmin(admin.ModelAdmin):
    list_display = ('appointment', 'service', 'quantity', 'created_at')
    list_filter = ('service__category',)
    search_fields = ('appointment__customer__username', 'service__name')
    readonly_fields = ('created_at',)