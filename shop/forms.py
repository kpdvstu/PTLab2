from django import forms

from .models import Purchase


class PurchaseForm(forms.ModelForm):
    class Meta:
        model = Purchase
        fields = ['address']
        widgets = {
            'address': forms.TextInput(
                attrs={'autocomplete': 'street-address'}),
        }
