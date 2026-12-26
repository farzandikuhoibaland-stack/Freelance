from django import forms

from .models import Service


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ['title', 'category', 'description', 'price', 'delivery_days', 'photo']
        labels = {
            'price': "Price (so'm)",
            'delivery_days': 'Delivery days',
        }
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'I will design a modern logo'}),
            'description': forms.Textarea(attrs={'rows': 5}),
            'photo': forms.FileInput(),
        }

    def clean_title(self):
        title = self.cleaned_data['title']
        if len(title) < 10:
            raise forms.ValidationError('Write at least 10 characters.')
        return title

    def clean_price(self):
        price = self.cleaned_data['price']
        if price < 10000:
            raise forms.ValidationError("The price must be at least 10 000 so'm.")
        return price

    def clean_delivery_days(self):
        delivery_days = self.cleaned_data['delivery_days']
        if delivery_days < 1 or delivery_days > 90:
            raise forms.ValidationError('Write a number from 1 to 90.')
        return delivery_days

    def clean_description(self):
        description = self.cleaned_data['description']
        if len(description) < 30:
            raise forms.ValidationError('Write at least 30 characters.')
        return description
