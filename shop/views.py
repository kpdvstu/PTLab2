from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .discounts import TIERS
from .forms import PurchaseForm
from .models import Product, Purchase


def catalog(request):
    category = request.GET.get('category')
    products = Product.objects.all()
    if category in Product.Category.values:
        products = products.filter(category=category)
    else:
        category = None
    return render(request, 'shop/catalog.html', {
        'products': products,
        'categories': Product.Category.choices,
        'current_category': category,
        'tiers': TIERS,
    })


@login_required
def buy(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    form = PurchaseForm(request.POST or None)
    if form.is_valid():
        purchase = Purchase.objects.register(
            request.user, product, form.cleaned_data['address'])
        messages.success(
            request, f'Спасибо за покупку! «{product}» за {purchase.paid} ₽.')
        return redirect('account')
    return render(request, 'shop/buy.html', {'product': product,
                                             'form': form})
