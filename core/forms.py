from django import forms
from .models import Client, Order, PriceItem, OrderItem

class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ["client_type", "name", "inn", "phone", "discount_percent"]

class OrderCreateForm(forms.ModelForm):
    price_items = forms.ModelMultipleChoiceField(
        queryset=PriceItem.objects.filter(is_active=True),
        widget=forms.CheckboxSelectMultiple,
        required=True,
        label="Услуги из прайса"
    )

    class Meta:
        model = Order
        fields = ["client", "received_at", "days_to_complete", "extra_discount_percent", "note"]

    def save(self, commit=True):
        order = super().save(commit=commit)
        items = self.cleaned_data["price_items"]
        # для MVP: qty=1 для всех
        for pi in items:
            OrderItem.objects.create(
                order=order,
                price_item=pi,
                qty=1,
                unit_price=pi.price,
                line_total=pi.price,
            )
        return order