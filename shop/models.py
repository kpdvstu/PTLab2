from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import models, transaction

from .discounts import apply_discount


class Product(models.Model):
    class Category(models.TextChoices):
        CLEANING = 'cleaning', 'Уборка'
        LAUNDRY = 'laundry', 'Стирка и глажка'
        KITCHEN = 'kitchen', 'Кухня'
        STORAGE = 'storage', 'Хранение'

    name = models.CharField('название', max_length=200)
    category = models.CharField('раздел', max_length=20,
                                choices=Category.choices,
                                default=Category.CLEANING)
    price = models.PositiveIntegerField('цена без скидки, ₽')

    class Meta:
        verbose_name = 'товар'
        verbose_name_plural = 'товары'
        ordering = ['category', 'name']

    def __str__(self) -> str:
        return self.name


class PurchaseManager(models.Manager):
    @transaction.atomic
    def register(self, customer, product: Product,
                 address: str) -> 'Purchase':
        """Учесть покупку по текущей цене и текущей скидке покупателя.

        Запись покупателя блокируется, чтобы его одновременные покупки
        учитывались по очереди и каждая получила верную скидку.
        """
        customer = get_user_model().objects.select_for_update().get(
            pk=customer.pk)
        return self.create(customer=customer, product=product,
                           address=address, full_price=product.price,
                           discount=customer.discount)


class Purchase(models.Model):
    # PROTECT: удаление товара или покупателя не должно стирать покупки,
    # по которым считается скидка.
    customer = models.ForeignKey(settings.AUTH_USER_MODEL,
                                 on_delete=models.PROTECT,
                                 related_name='purchases',
                                 verbose_name='покупатель')
    product = models.ForeignKey(Product, on_delete=models.PROTECT,
                                verbose_name='товар')
    address = models.CharField('адрес доставки', max_length=200)
    date = models.DateTimeField('дата', auto_now_add=True)
    full_price = models.PositiveIntegerField('цена без скидки, ₽')
    discount = models.PositiveSmallIntegerField('скидка, %', default=0)

    objects = PurchaseManager()

    class Meta:
        verbose_name = 'покупка'
        verbose_name_plural = 'покупки'
        ordering = ['-date', '-pk']

    def __str__(self) -> str:
        return f'{self.product} — {self.customer}'

    @property
    def paid(self) -> int:
        return apply_discount(self.full_price, self.discount)
