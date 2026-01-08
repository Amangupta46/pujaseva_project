from rest_framework import serializers
from django.contrib.auth import authenticate
from django.utils import timezone
from .models import User, UserAddress, OTP
import random
import string
from datetime import timedelta

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    confirm_password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    
    class Meta:
        model = User
        fields = ['email', 'phone', 'first_name', 'last_name', 'password', 'confirm_password', 'user_type']
        extra_kwargs = {
            'email': {'required': True},
            'phone': {'required': True},
            'first_name': {'required': True},
        }
    
    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        
        if User.objects.filter(email=data['email']).exists():
            raise serializers.ValidationError({"email": "User with this email already exists."})
        
        if User.objects.filter(phone=data['phone']).exists():
            raise serializers.ValidationError({"phone": "User with this phone number already exists."})
        
        return data
    
    def create(self, validated_data):
        validated_data.pop('confirm_password')
        user = User.objects.create_user(**validated_data)
        
        # Generate OTP for verification
        otp = ''.join(random.choices(string.digits, k=6))
        expires_at = timezone.now() + timedelta(minutes=10)
        
        OTP.objects.create(
            email=user.email,
            phone=user.phone,
            otp=otp,
            purpose='registration',
            expires_at=expires_at
        )
        
        # Send OTP via email and SMS (implement in utils)
        # send_verification_otp(user.email, user.phone, otp)
        
        return user

class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(required=False)
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    
    def validate(self, data):
        email = data.get('email')
        phone = data.get('phone')
        password = data.get('password')
        
        if not (email or phone):
            raise serializers.ValidationError("Either email or phone must be provided.")
        
        user = None
        if email:
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                raise serializers.ValidationError({"email": "User with this email does not exist."})
        elif phone:
            try:
                user = User.objects.get(phone=phone)
            except User.DoesNotExist:
                raise serializers.ValidationError({"phone": "User with this phone number does not exist."})
        
        if user and not user.check_password(password):
            raise serializers.ValidationError({"password": "Invalid password."})
        
        if user and not user.is_active:
            raise serializers.ValidationError({"account": "Your account is inactive. Please contact admin."})
        
        data['user'] = user
        return data

class OTPVerificationSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6)
    purpose = serializers.CharField(default='registration')
    
    def validate(self, data):
        try:
            otp_obj = OTP.objects.get(
                email=data['email'],
                otp=data['otp'],
                purpose=data['purpose'],
                is_used=False
            )
        except OTP.DoesNotExist:
            raise serializers.ValidationError("Invalid OTP or OTP has expired.")
        
        if not otp_obj.is_valid():
            raise serializers.ValidationError("OTP has expired.")
        
        data['otp_obj'] = otp_obj
        return data

class UserProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'phone', 'first_name', 'last_name', 'full_name',
            'user_type', 'profile_picture', 'date_of_birth', 'is_verified',
            'address', 'city', 'state', 'pincode', 'country',
            'date_joined', 'last_login'
        ]
        read_only_fields = ['email', 'user_type', 'date_joined', 'last_login']
    
    def get_full_name(self, obj):
        return obj.get_full_name()

class UserAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserAddress
        fields = [
            'id', 'address_type', 'full_address', 'landmark',
            'city', 'state', 'pincode', 'is_default', 'created_at'
        ]
    
    def validate(self, data):
        user = self.context['request'].user
        
        # If setting as default, unset other defaults
        if data.get('is_default'):
            UserAddress.objects.filter(user=user, is_default=True).update(is_default=False)
        
        return data

class PasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()
    
    def validate(self, data):
        try:
            user = User.objects.get(email=data['email'])
        except User.DoesNotExist:
            raise serializers.ValidationError({"email": "User with this email does not exist."})
        
        data['user'] = user
        return data

class PasswordResetConfirmSerializer(serializers.Serializer):
    otp = serializers.CharField(max_length=6)
    new_password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    confirm_password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    
    def validate(self, data):
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return data