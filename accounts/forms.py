from django import forms

from .models import User


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone', 'city', 'avatar', 'bio']
        widgets = {
            'avatar': forms.FileInput(),
            'bio': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if not phone:
            return phone
        if not phone.startswith('+998') or len(phone) != 13 or not phone[1:].isdigit():
            raise forms.ValidationError('Write the phone like this: +998901234567')
        return phone
