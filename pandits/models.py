from django.db import models
from django.conf import settings

class Pandit(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='pandit_profile')
    
    # Personal Info
    gender = models.CharField(max_length=10, choices=(('male', 'Male'), ('female', 'Female'), ('other', 'Other')), blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    
    # Professional Info
    experience_years = models.IntegerField(default=0)
    qualification = models.CharField(max_length=255, blank=True, null=True)
    specialization = models.CharField(max_length=255, blank=True, null=True)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Skills
    languages = models.CharField(max_length=255, help_text="Comma separated languages")
    additional_skills = models.TextField(blank=True, null=True)
    
    # Status
    is_available = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.0)
    total_bookings = models.IntegerField(default=0)
    max_bookings_per_day = models.IntegerField(default=1)
    
    # Documents
    id_proof = models.FileField(upload_to='pandits/id_proofs/', blank=True, null=True)
    photo = models.ImageField(upload_to='pandits/photos/', blank=True, null=True)
    certificates = models.FileField(upload_to='pandits/certificates/', blank=True, null=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.get_full_name() if self.user else "Pandit Profile"
