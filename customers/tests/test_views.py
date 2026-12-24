from django.test import TestCase
from django.urls import reverse

from customers.models import Customer
from shop.models import Product, Purchase


class RegistrationTestCase(TestCase):
    data = {
        'username': 'anna',
        'first_name': 'Анна',
        'password1': 'dom-i-uyut-2026',
        'password2': 'dom-i-uyut-2026',
    }

    def test_page_opens(self):
        self.assertContains(self.client.get(reverse('register')), 'Регистрация')

    def test_new_customer_is_logged_in(self):
        response = self.client.post(reverse('register'), self.data)
        self.assertRedirects(response, reverse('catalog'))
        customer = Customer.objects.get(username='anna')
        self.assertEqual(self.client.session['_auth_user_id'], str(customer.pk))
        self.assertFalse(customer.is_staff)

    def test_taken_name_is_rejected(self):
        Customer.objects.create_user('anna')
        response = self.client.post(reverse('register'), self.data)
        self.assertIn('username', response.context['form'].errors)
        self.assertEqual(Customer.objects.count(), 1)


class LoginTestCase(TestCase):
    def setUp(self):
        Customer.objects.create_user('anna', password='dom-i-uyut-2026')

    def test_customer_returns_to_requested_page(self):
        response = self.client.post(
            f'{reverse("login")}?next={reverse("account")}',
            {'username': 'anna', 'password': 'dom-i-uyut-2026'})
        self.assertRedirects(response, reverse('account'))

    def test_wrong_password(self):
        response = self.client.post(
            reverse('login'), {'username': 'anna', 'password': 'wrong'})
        self.assertTrue(response.context['form'].non_field_errors())

    def test_logout(self):
        self.client.login(username='anna', password='dom-i-uyut-2026')
        self.client.post(reverse('logout'))
        self.assertNotIn('_auth_user_id', self.client.session)


class AccountTestCase(TestCase):
    def setUp(self):
        self.anna = Customer.objects.create_user('anna', first_name='Анна')
        self.product = Product.objects.create(name='Швабра', price=1000)
        self.client.force_login(self.anna)

    def buy(self, customer, times):
        for _ in range(times):
            Purchase.objects.register(customer, self.product, 'Волгоград')

    def test_guest_is_sent_to_login(self):
        self.client.logout()
        response = self.client.get(reverse('account'))
        self.assertRedirects(
            response, f'{reverse("login")}?next={reverse("account")}')

    def test_new_customer(self):
        response = self.client.get(reverse('account'))
        self.assertContains(response, 'Покупок пока нет')
        self.assertContains(response, 'До скидки 5% осталось покупок: 3')

    def test_progress_to_next_tier(self):
        self.buy(self.anna, 4)
        response = self.client.get(reverse('account'))
        self.assertContains(response, 'Анна, ваша скидка — 5%')
        self.assertContains(response, 'До скидки 10% осталось покупок: 2')
        self.assertContains(response, '950 ₽')

    def test_maximum_discount(self):
        self.buy(self.anna, 10)
        response = self.client.get(reverse('account'))
        self.assertContains(response, 'Это максимальная скидка')

    def test_foreign_purchases_are_hidden(self):
        self.buy(Customer.objects.create_user('boris'), 2)
        response = self.client.get(reverse('account'))
        self.assertEqual(len(response.context['purchases']), 0)
