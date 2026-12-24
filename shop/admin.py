from django.contrib import admin

from .models import Product, Purchase


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price']
    list_filter = ['category']
    search_fields = ['name']


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    """Журнал покупок: записи создаёт только сам магазин."""

    list_display = ['date', 'customer', 'product', 'full_price', 'discount',
                    'paid']
    list_select_related = ['customer', 'product']
    search_fields = ['customer__username', 'product__name']

    @admin.display(description='оплачено, ₽')
    def paid(self, purchase):
        return purchase.paid

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
