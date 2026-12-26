from django import forms

from .models import Order


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['requirements']
        labels = {'requirements': 'What do you need?'}
        widgets = {'requirements': forms.Textarea(attrs={'rows': 6})}

    def clean_requirements(self):
        requirements = self.cleaned_data['requirements']
        if len(requirements) < 20:
            raise forms.ValidationError('Write at least 20 characters.')
        return requirements
