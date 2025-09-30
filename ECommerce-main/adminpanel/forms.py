from django import forms
from homepage.models import Product  # import Product from homepage app

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'price', 'stock', 'available', 'category', 'image']
