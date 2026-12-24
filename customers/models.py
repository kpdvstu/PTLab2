from django.contrib.auth.models import AbstractUser

from shop import discounts


class Customer(AbstractUser):
    """Покупатель — учётная запись, за которой закреплены покупки."""

    class Meta(AbstractUser.Meta):
        verbose_name = 'покупатель'
        verbose_name_plural = 'покупатели'

    @property
    def purchases_count(self) -> int:
        return self.purchases.count()

    @property
    def discount(self) -> int:
        """Скидка в процентах на следующую покупку."""
        return discounts.discount_for(self.purchases_count)
