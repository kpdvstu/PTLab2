from django.contrib.auth.forms import UserCreationForm

from .models import Customer


class RegistrationForm(UserCreationForm):
    class Meta:
        model = Customer
        fields = ['username', 'first_name']
