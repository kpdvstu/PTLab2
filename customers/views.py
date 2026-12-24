from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from shop.discounts import TIERS, next_tier

from .forms import RegistrationForm


def register(request):
    form = RegistrationForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect('catalog')
    return render(request, 'customers/register.html', {'form': form})


@login_required
def account(request):
    count = request.user.purchases_count
    upcoming = next_tier(count)
    return render(request, 'customers/account.html', {
        'purchases': request.user.purchases.select_related('product'),
        'count': count,
        'tiers': TIERS,
        'upcoming': upcoming,
        'left': upcoming.purchases - count if upcoming else 0,
    })
