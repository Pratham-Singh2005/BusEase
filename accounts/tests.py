from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import UserProfile


class AccountsTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_user_registration(self):
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'newuser@example.com',
            'phone': '+91 9988776655',
            'password1': 'ComplexPass123!',
            'password2': 'ComplexPass123!',
        })
        self.assertRedirects(response, reverse('login'))
        self.assertTrue(User.objects.filter(username='newuser').exists())
        profile = UserProfile.objects.get(user__username='newuser')
        self.assertEqual(profile.phone, '+91 9988776655')

    def test_user_login_and_logout(self):
        User.objects.create_user(username='loginuser', password='password123', email='log@test.com')
        
        # Login
        response = self.client.post(reverse('login'), {
            'username': 'loginuser',
            'password': 'password123'
        })
        self.assertRedirects(response, reverse('home'))
        
        # Profile view authenticated
        profile_response = self.client.get(reverse('profile'))
        self.assertEqual(profile_response.status_code, 200)

        # Logout
        logout_response = self.client.get(reverse('logout'))
        self.assertRedirects(logout_response, reverse('home'))
