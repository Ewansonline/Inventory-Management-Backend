from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import UserProfile


class UserApiTests(APITestCase):
	def test_register_creates_user_with_hashed_password_and_profile(self):
		response = self.client.post(reverse('register'), {
			'username': 'new-user',
			'email': 'new@example.com',
			'password': 'correct-horse-battery-staple',
			'first_name': 'New',
			'last_name': 'User',
		})

		self.assertEqual(response.status_code, status.HTTP_201_CREATED)
		user = User.objects.get(username='new-user')
		self.assertTrue(user.check_password('correct-horse-battery-staple'))
		self.assertTrue(UserProfile.objects.filter(user=user).exists())
		self.assertNotIn('password', response.data)

	def test_login_returns_token_and_user_details(self):
		user = User.objects.create_user(
			username='existing-user',
			password='password123',
			email='existing@example.com',
		)

		response = self.client.post(reverse('login'), {
			'username': user.username,
			'password': 'password123',
		})

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertEqual(response.data['user_id'], user.pk)
		self.assertEqual(response.data['email'], 'existing@example.com')
		self.assertTrue(Token.objects.filter(user=user, key=response.data['token']).exists())

	def test_user_detail_requires_authentication(self):
		user = User.objects.create_user(username='private-user', password='password123')

		response = self.client.get(reverse('user-detail', args=[user.pk]))

		self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

	def test_authenticated_user_can_update_nested_profile(self):
		user = User.objects.create_user(username='profile-user', password='password123')
		profile = UserProfile.objects.create(user=user)
		self.client.force_authenticate(user=user)

		response = self.client.patch(reverse('user-detail', args=[user.pk]), {
			'first_name': 'Updated',
			'profile': {
				'department': 'Operations',
				'theme_preference': 'dark',
			},
		}, format='json')

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		user.refresh_from_db()
		profile.refresh_from_db()
		self.assertEqual(user.first_name, 'Updated')
		self.assertEqual(profile.department, 'Operations')
		self.assertEqual(profile.theme_preference, 'dark')
