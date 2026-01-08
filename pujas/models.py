from django.db import models
import uuid
from django.utils.text import slugify
from django.core.validators import MinValueValidator

class PujaCategory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    description = models.TextField(blank=True, null=True)
    icon = models.CharField(max_length=50, blank=True, null=True)  # Icon class name
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'puja_categories'
        verbose_name = 'Puja Category'
        verbose_name_plural = 'Puja Categories'
        ordering = ['display_order', 'name']
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name

class Puja(models.Model):
    DURATION_CHOICES = [
        ('1-2', '1-2 hours'),
        ('2-3', '2-3 hours'),
        ('3-4', '3-4 hours'),
        ('4-5', '4-5 hours'),
        ('full_day', 'Full Day'),
        ('multiple_days', 'Multiple Days'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    short_description = models.CharField(max_length=300)
    detailed_description = models.TextField()
    
    # Pricing
    base_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    discounted_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(0)]
    )
    
    # Details
    category = models.ForeignKey(
        PujaCategory,
        on_delete=models.SET_NULL,
        null=True,
        related_name='pujas'
    )
    duration = models.CharField(max_length=20, choices=DURATION_CHOICES, default='2-3')
    samagri_required = models.TextField(help_text="List of required samagri items")
    samagri_provided = models.TextField(help_text="Samagri items we provide", blank=True, null=True)
    benefits = models.TextField(help_text="Benefits of performing this puja")
    instructions = models.TextField(help_text="Instructions for devotees", blank=True, null=True)
    
    # Images
    main_image = models.ImageField(upload_to='puja_images/')
    gallery_images = models.JSONField(default=list, blank=True)  # List of image URLs
    
    # Status
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_pujas'
    )
    
    class Meta:
        db_table = 'pujas'
        verbose_name = 'Puja'
        verbose_name_plural = 'Pujas'
        ordering = ['display_order', '-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['category']),
            models.Index(fields=['is_active']),
            models.Index(fields=['is_featured']),
        ]
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name
    
    @property
    def actual_price(self):
        return self.discounted_price if self.discounted_price else self.base_price
    
    @property
    def discount_percentage(self):
        if self.discounted_price and self.base_price > self.discounted_price:
            return int(((self.base_price - self.discounted_price) / self.base_price) * 100)
        return 0

class PujaSchedule(models.Model):
    """Available schedules for each puja"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    puja = models.ForeignKey(Puja, on_delete=models.CASCADE, related_name='schedules')
    day_of_week = models.PositiveSmallIntegerField(
        choices=[(0, 'Monday'), (1, 'Tuesday'), (2, 'Wednesday'), 
                 (3, 'Thursday'), (4, 'Friday'), (5, 'Saturday'), (6, 'Sunday')]
    )
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'puja_schedules'
        verbose_name = 'Puja Schedule'
        verbose_name_plural = 'Puja Schedules'
        unique_together = ['puja', 'day_of_week']
        ordering = ['day_of_week', 'start_time']
    
    def __str__(self):
        return f"{self.puja.name} - {self.get_day_of_week_display()}"

class PujaReview(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    puja = models.ForeignKey(Puja, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='puja_reviews')
    rating = models.PositiveSmallIntegerField(
        choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')]
    )
    comment = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'puja_reviews'
        verbose_name = 'Puja Review'
        verbose_name_plural = 'Puja Reviews'
        unique_together = ['puja', 'user']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.email} - {self.puja.name} ({self.rating}★)"