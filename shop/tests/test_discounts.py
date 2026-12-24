from django.test import SimpleTestCase

from shop.discounts import TIERS, apply_discount, discount_for, next_tier


class DiscountForTestCase(SimpleTestCase):
    def test_boundaries_of_every_tier(self):
        expected = {0: 0, 2: 0, 3: 5, 5: 5, 6: 10, 9: 10, 10: 15, 100: 15}
        for purchases, percent in expected.items():
            with self.subTest(purchases=purchases):
                self.assertEqual(discount_for(purchases), percent)


class NextTierTestCase(SimpleTestCase):
    def test_returns_nearest_unreached_tier(self):
        for purchases, tier in ((0, TIERS[0]), (3, TIERS[1]), (9, TIERS[2])):
            with self.subTest(purchases=purchases):
                self.assertEqual(next_tier(purchases), tier)

    def test_no_tier_after_the_last_one(self):
        self.assertIsNone(next_tier(TIERS[-1].purchases))


class ApplyDiscountTestCase(SimpleTestCase):
    def test_zero_discount_keeps_price(self):
        self.assertEqual(apply_discount(1490, 0), 1490)

    def test_result_is_rounded_to_whole_rubles(self):
        # 119 * 0,95 = 113,05; 119 * 0,85 = 101,15; 350 * 0,95 = 332,5
        self.assertEqual(apply_discount(119, 5), 113)
        self.assertEqual(apply_discount(119, 15), 101)
        self.assertEqual(apply_discount(350, 5), 333)
