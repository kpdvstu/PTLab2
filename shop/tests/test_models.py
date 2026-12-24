from django.contrib.auth import get_user_model
from django.db.models import ProtectedError
from django.test import TestCase

from shop.models import Product, Purchase


class PurchaseTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.anna = get_user_model().objects.create_user('anna')
        cls.boris = get_user_model().objects.create_user('boris')
        cls.mop = Product.objects.create(name='Швабра', price=1000)
        cls.pan = Product.objects.create(
            name='Сковорода', price=2000, category=Product.Category.KITCHEN)

    def buy(self, customer, product, times=1):
        for _ in range(times):
            purchase = Purchase.objects.register(customer, product, 'Волгоград')
        return purchase

    def test_purchase_is_recorded(self):
        purchase = self.buy(self.anna, self.mop)
        purchase.refresh_from_db()
        self.assertEqual(purchase.customer, self.anna)
        self.assertEqual(purchase.product, self.mop)
        self.assertEqual(purchase.address, 'Волгоград')
        self.assertEqual(purchase.full_price, 1000)
        self.assertEqual(str(purchase), 'Швабра — anna')

    def test_discount_starts_with_purchase_after_threshold(self):
        third = self.buy(self.anna, self.mop, times=3)
        fourth = self.buy(self.anna, self.mop)
        self.assertEqual((third.discount, third.paid), (0, 1000))
        self.assertEqual((fourth.discount, fourth.paid), (5, 950))

    def test_discount_grows_through_all_tiers(self):
        discounts = [self.buy(self.anna, self.mop).discount for _ in range(12)]
        self.assertEqual(discounts, [0] * 3 + [5] * 3 + [10] * 4 + [15] * 2)

    def test_purchases_of_different_products_are_summed(self):
        self.buy(self.anna, self.mop, times=2)
        self.buy(self.anna, self.pan)
        self.assertEqual(self.anna.purchases_count, 3)
        self.assertEqual(self.buy(self.anna, self.pan).paid, 1900)

    def test_customers_are_counted_separately(self):
        self.buy(self.anna, self.mop, times=3)
        self.assertEqual(self.anna.discount, 5)
        self.assertEqual(self.boris.discount, 0)

    def test_history_does_not_change_with_product_price(self):
        purchase = self.buy(self.anna, self.mop, times=4)
        self.mop.price = 5000
        self.mop.save()
        purchase.refresh_from_db()
        self.assertEqual(purchase.paid, 950)

    def test_bought_product_and_customer_cannot_be_deleted(self):
        self.buy(self.anna, self.mop)
        for item in (self.mop, self.anna):
            with self.subTest(item=item), self.assertRaises(ProtectedError):
                item.delete()
