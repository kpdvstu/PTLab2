from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Customer


@admin.register(Customer)
class CustomerAdmin(UserAdmin):
    list_display = ['username', 'first_name', 'count', 'percent',
                    'date_joined']

    @admin.display(description='покупок')
    def count(self, customer):
        return customer.purchases_count

    @admin.display(description='скидка, %')
    def percent(self, customer):
        return customer.discount
