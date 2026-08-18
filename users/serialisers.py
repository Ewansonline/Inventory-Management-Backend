from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile

class UserProfileSerialiser(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['department', 'job_title', 'theme_preference']

class UserSerialiser(serializers.ModelSerializer):
    profile = UserProfileSerialiser(required=False)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'profile']

    def update(self, instance, validated_data):
        profile_data = validated_data.pop('profile', None)
        
        # Update User fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        # Update or create UserProfile fields
        if profile_data and hasattr(instance, 'profile'):
            for attr, value in profile_data.items():
                setattr(instance.profile, attr, value)
            instance.profile.save()

        return instance