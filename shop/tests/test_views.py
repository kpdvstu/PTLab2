from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from shop.models import Product, Purchase


class ShopTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.customer = get_user_model().objects.create_user('anna')
        cls.mop = Product.objects.create(name='Швабра', price=1000)
        cls.pan = Product.objects.create(
            name='Сковорода', price=2000, category=Product.Category.KITCHEN)
        cls.buy_url = reverse('buy', args=[cls.mop.pk])

    def give_purchases(self, count):
        for _ in range(count):
            Purchase.objects.register(self.customer, self.mop, 'Волгоград')


class CatalogTestCase(ShopTestCase):
    def test_guest_sees_all_products_at_full_price(self):
        response = self.client.get('/')
        self.assertContains(response, 'Швабра')
        self.assertContains(response, 'Сковорода')
        self.assertContains(response, '1000 ₽')
        self.assertNotContains(response, '<s>')

    def test_category_filter(self):
        response = self.client.get('/', {'category': 'kitchen'})
        self.assertQuerySetEqual(response.context['products'], [self.pan])

    def test_unknown_category_shows_everything(self):
        response = self.client.get('/', {'category': 'cars'})
        self.assertEqual(len(response.context['products']), 2)

    def test_empty_catalog(self):
        Product.objects.all().delete()
        self.assertContains(self.client.get('/'), 'пока нет товаров')

    def test_new_customer_is_told_when_discount_starts(self):
        self.client.force_login(self.customer)
        self.assertContains(self.client.get('/'), 'после 3 покупок')

    def test_regular_customer_sees_reduced_prices(self):
        self.give_purchases(3)
        self.client.force_login(self.customer)
        response = self.client.get('/')
        self.assertContains(response, '<s>1000 ₽</s>')
        self.assertContains(response, '950 ₽')


class BuyTestCase(ShopTestCase):
    def test_guest_is_sent_to_login(self):
        response = self.client.post(self.buy_url, {'address': 'Волгоград'})
        self.assertRedirects(response, f'{reverse("login")}?next={self.buy_url}')
        self.assertFalse(Purchase.objects.exists())

    def test_page_shows_price_with_discount(self):
        self.give_purchases(6)
        self.client.force_login(self.customer)
        self.assertContains(self.client.get(self.buy_url), '900 ₽')

    def test_purchase(self):
        self.client.force_login(self.customer)
        response = self.client.post(self.buy_url, {'address': 'Волгоград'},
                                    follow=True)
        self.assertRedirects(response, reverse('account'))
        self.assertContains(response, 'Спасибо за покупку')
        self.assertEqual(self.customer.purchases_count, 1)

    def test_customer_cannot_choose_price_or_discount(self):
        self.client.force_login(self.customer)
        self.client.post(self.buy_url, {'address': 'Волгоград',
                                        'full_price': 1, 'discount': 99})
        self.assertEqual(Purchase.objects.get().paid, 1000)

    def test_address_is_required(self):
        self.client.force_login(self.customer)
        response = self.client.post(self.buy_url, {'address': ' '})
        self.assertFormError(response.context['form'], 'address',
                             'Обязательное поле.')
        self.assertFalse(Purchase.objects.exists())

    def test_unknown_product(self):
        self.client.force_login(self.customer)
        self.assertEqual(self.client.get(reverse('buy', args=[0])).status_code, 404)


class AdminTestCase(ShopTestCase):
    def setUp(self):
        self.client.force_login(
            get_user_model().objects.create_superuser('admin'))

    def test_customer_list_shows_count_and_discount(self):
        self.give_purchases(7)
        response = self.client.get(
            reverse('admin:customers_customer_changelist'))
        self.assertContains(response, '<td class="field-count">7</td>')
        self.assertContains(response, '<td class="field-percent">10</td>')

    def test_purchases_are_read_only(self):
        self.give_purchases(4)
        response = self.client.get(reverse('admin:shop_purchase_changelist'))
        self.assertContains(response, '<td class="field-paid">950</td>')
        response = self.client.get(reverse('admin:shop_purchase_add'))
        self.assertEqual(response.status_code, 403)
        url = reverse('admin:shop_purchase_change',
                      args=[Purchase.objects.first().pk])
        response = self.client.post(url, {'address': 'Москва'})
        self.assertEqual(response.status_code, 403)


class FixtureTestCase(TestCase):
    def test_products_have_known_categories(self):
        call_command('loaddata', 'products.yaml', verbosity=0)
        self.assertEqual(
            set(Product.objects.values_list('category', flat=True)),
            set(Product.Category.values))
        for product in Product.objects.all():
            product.full_clean()
