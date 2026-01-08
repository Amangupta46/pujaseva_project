from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.urls import reverse, path
from django.shortcuts import render
from django.http import HttpResponseRedirect
from django.contrib import messages
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from datetime import timedelta
import json

from users.models import User
from bookings.models import Booking
from pujas.models import Puja, PujaCategory
from pandits.models import Pandit
from payments.models import Payment
from donations.models import Donation

class CustomUserAdmin(BaseUserAdmin):
    list_display = ('email', 'first_name', 'last_name', 'user_type', 'is_verified', 
                   'is_active', 'date_joined')
    list_filter = ('user_type', 'is_verified', 'is_active', 'date_joined')
    search_fields = ('email', 'first_name', 'last_name', 'phone')
    ordering = ('-date_joined',)
    readonly_fields = ('date_joined', 'last_login')
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'phone', 
                                      'date_of_birth', 'profile_picture')}),
        ('Address', {'fields': ('address', 'city', 'state', 'pincode', 'country')}),
        ('Permissions', {'fields': ('user_type', 'is_verified', 'is_active', 
                                   'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'phone', 'first_name', 'last_name', 
                      'user_type', 'password1', 'password2'),
        }),
    )
    
    actions = ['activate_users', 'deactivate_users', 'verify_users']
    
    def activate_users(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} users activated successfully.')
    
    def deactivate_users(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} users deactivated successfully.')
    
    def verify_users(self, request, queryset):
        updated = queryset.update(is_verified=True)
        self.message_user(request, f'{updated} users verified successfully.')

class BookingAdmin(admin.ModelAdmin):
    list_display = ('booking_id', 'user_email', 'puja_name', 'puja_date', 
                   'status', 'payment_status', 'total_amount', 'created_at')
    list_filter = ('status', 'payment_status', 'puja_date', 'created_at')
    search_fields = ('booking_id', 'user__email', 'puja__name', 'full_address')
    readonly_fields = ('booking_id', 'created_at', 'updated_at', 'confirmed_at', 
                      'completed_at', 'cancelled_at')
    list_per_page = 50
    
    fieldsets = (
        ('Booking Info', {'fields': ('booking_id', 'user', 'puja', 'pandit')}),
        ('Schedule', {'fields': ('puja_date', 'puja_time', 'duration_hours')}),
        ('Address', {'fields': ('full_address', 'landmark', 'city', 'state', 'pincode')}),
        ('Details', {'fields': ('special_instructions', 'number_of_people', 
                               'samagri_provided')}),
        ('Pricing', {'fields': ('base_amount', 'discount_amount', 'tax_amount', 
                               'total_amount', 'advance_paid')}),
        ('Status', {'fields': ('status', 'payment_status', 'cancellation_reason')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at', 'confirmed_at', 
                                  'completed_at', 'cancelled_at')}),
    )
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'User Email'
    
    def puja_name(self, obj):
        return obj.puja.name
    puja_name.short_description = 'Puja Name'
    
    actions = ['confirm_bookings', 'cancel_bookings', 'mark_completed', 'export_to_excel']
    
    def confirm_bookings(self, request, queryset):
        for booking in queryset:
            if booking.status == 'pending':
                booking.status = 'confirmed'
                booking.confirmed_at = timezone.now()
                booking.save()
        self.message_user(request, f'{queryset.count()} bookings confirmed.')
    
    def cancel_bookings(self, request, queryset):
        for booking in queryset:
            if booking.status != 'cancelled':
                booking.status = 'cancelled'
                booking.cancelled_at = timezone.now()
                booking.save()
        self.message_user(request, f'{queryset.count()} bookings cancelled.')
    
    def mark_completed(self, request, queryset):
        for booking in queryset:
            if booking.status != 'completed':
                booking.status = 'completed'
                booking.completed_at = timezone.now()
                booking.save()
        self.message_user(request, f'{queryset.count()} bookings marked as completed.')

class PujaAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'base_price', 'discounted_price', 
                   'duration', 'is_featured', 'is_active')
    list_filter = ('category', 'is_featured', 'is_active', 'created_at')
    search_fields = ('name', 'short_description', 'detailed_description')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('is_featured', 'is_active')
    
    fieldsets = (
        ('Basic Info', {'fields': ('name', 'slug', 'short_description', 
                                  'detailed_description')}),
        ('Pricing', {'fields': ('base_price', 'discounted_price')}),
        ('Details', {'fields': ('category', 'duration', 'samagri_required', 
                               'samagri_provided', 'benefits', 'instructions')}),
        ('Images', {'fields': ('main_image', 'gallery_images')}),
        ('Status', {'fields': ('is_featured', 'is_active', 'display_order')}),
        ('Metadata', {'fields': ('created_by', 'created_at', 'updated_at')}),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

class PanditAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'experience_years', 'hourly_rate', 
                   'is_available', 'is_verified', 'rating', 'total_bookings')
    list_filter = ('is_available', 'is_verified', 'experience_years', 'languages')
    search_fields = ('user__first_name', 'user__last_name', 'user__email', 
                    'specialization', 'qualification')
    
    fieldsets = (
        ('Personal Info', {'fields': ('user', 'gender', 'date_of_birth')}),
        ('Professional Info', {'fields': ('experience_years', 'qualification', 
                                         'specialization', 'hourly_rate')}),
        ('Skills', {'fields': ('languages', 'additional_skills')}),
        ('Status', {'fields': ('is_available', 'is_verified', 'rating', 
                              'max_bookings_per_day')}),
        ('Documents', {'fields': ('id_proof', 'photo', 'certificates')}),
        ('Metadata', {'fields': ('created_at', 'updated_at')}),
    )
    
    readonly_fields = ('rating', 'total_bookings', 'created_at', 'updated_at')
    
    def full_name(self, obj):
        return obj.user.get_full_name()
    full_name.short_description = 'Full Name'

class PaymentAdmin(admin.ModelAdmin):
    list_display = ('payment_id', 'user_email', 'amount', 'payment_method', 
                   'status', 'created_at')
    list_filter = ('status', 'payment_method', 'gateway', 'created_at')
    search_fields = ('payment_id', 'user__email', 'gateway_payment_id')
    readonly_fields = ('created_at', 'updated_at', 'captured_at')
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'User Email'

class DonationAdmin(admin.ModelAdmin):
    list_display = ('donation_id', 'donor_name', 'donor_email', 'amount', 
                   'purpose', 'payment_status', 'created_at')
    list_filter = ('purpose', 'payment_status', 'created_at')
    search_fields = ('donation_id', 'donor_name', 'donor_email', 'donor_phone')
    
    fieldsets = (
        ('Donor Info', {'fields': ('donor_name', 'donor_email', 'donor_phone', 
                                  'donor_address')}),
        ('Donation Details', {'fields': ('amount', 'purpose', 'message', 
                                        'is_anonymous')}),
        ('Payment', {'fields': ('payment_status', 'payment', 'receipt_number')}),
        ('Metadata', {'fields': ('created_at', 'updated_at')}),
    )
    
    readonly_fields = ('created_at', 'updated_at')

# Custom Admin Site
from django.contrib.admin import AdminSite

class PujaSevaAdminSite(AdminSite):
    site_header = "PujaSeva Administration"
    site_title = "PujaSeva Admin Portal"
    index_title = "Welcome to PujaSeva Admin Panel"
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('dashboard/', self.admin_view(self.dashboard_view), name='dashboard'),
            path('reports/', self.admin_view(self.reports_view), name='reports'),
            path('analytics/', self.admin_view(self.analytics_view), name='analytics'),
        ]
        return custom_urls + urls
    
    def dashboard_view(self, request):
        # Calculate stats
        today = timezone.now().date()
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)
        
        stats = {
            'total_users': User.objects.count(),
            'total_pandits': Pandit.objects.count(),
            'total_pujas': Puja.objects.count(),
            'total_bookings': Booking.objects.count(),
            'total_revenue': Payment.objects.filter(status='captured').aggregate(
                Sum('amount')
            )['amount__sum'] or 0,
            
            'today_bookings': Booking.objects.filter(
                created_at__date=today
            ).count(),
            'week_revenue': Payment.objects.filter(
                status='captured',
                created_at__date__gte=week_ago
            ).aggregate(Sum('amount'))['amount__sum'] or 0,
            
            'pending_bookings': Booking.objects.filter(status='pending').count(),
            'confirmed_bookings': Booking.objects.filter(status='confirmed').count(),
            'completed_bookings': Booking.objects.filter(status='completed').count(),
            
            'recent_bookings': Booking.objects.select_related(
                'user', 'puja'
            ).order_by('-created_at')[:10],
            
            'top_pujas': Booking.objects.values(
                'puja__name'
            ).annotate(
                count=Count('id')
            ).order_by('-count')[:5],
        }
        
        context = {
            **self.each_context(request),
            'stats': stats,
            'title': 'Dashboard',
        }
        return render(request, 'admin/dashboard.html', context)
    
    def reports_view(self, request):
        context = {
            **self.each_context(request),
            'title': 'Reports',
        }
        return render(request, 'admin/reports.html', context)
    
    def analytics_view(self, request):
        context = {
            **self.each_context(request),
            'title': 'Analytics',
        }
        return render(request, 'admin/analytics.html', context)

# Register models with custom admin site
admin_site = PujaSevaAdminSite(name='pujaseva_admin')

admin_site.register(User, CustomUserAdmin)
admin_site.register(Booking, BookingAdmin)
admin_site.register(Puja, PujaAdmin)
admin_site.register(PujaCategory)
admin_site.register(Pandit, PanditAdmin)
admin_site.register(Payment, PaymentAdmin)
admin_site.register(Donation, DonationAdmin)

# Also register with default admin for backup
admin.site.register(User, CustomUserAdmin)
admin.site.register(Booking, BookingAdmin)
admin.site.register(Puja, PujaAdmin)
admin.site.register(PujaCategory)
admin.site.register(Pandit, PanditAdmin)
admin.site.register(Payment, PaymentAdmin)
admin.site.register(Donation, DonationAdmin)

python -m venv .venv
.\.venv\Scripts\activate