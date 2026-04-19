from django import forms
from .models import ShortenedURL


class ShortenedURLForm(forms.ModelForm):
    class Meta:
        model = ShortenedURL
        fields = ['original_url', 'short_code']
        labels = {
            'original_url': 'URL Original',
            'short_code': 'Código Personalizado (opcional)',
        }
        widgets = {
            'original_url': forms.URLInput(attrs={'placeholder': 'https://exemplo.com/pagina-longa'}),
            'short_code': forms.TextInput(attrs={'placeholder': 'ex: meulink'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['short_code'].required = False

    def clean_short_code(self):
        code = self.cleaned_data.get('short_code', '').strip()
        if not code:
            return code
        if not code.isalnum():
            raise forms.ValidationError('O código deve conter apenas letras e números.')
        if ShortenedURL.objects.filter(short_code=code).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Este código já está em uso. Escolha outro.')
        return code


class EditURLForm(forms.ModelForm):
    class Meta:
        model = ShortenedURL
        fields = ['original_url']
        labels = {'original_url': 'URL Original'}
        widgets = {
            'original_url': forms.URLInput(attrs={'placeholder': 'https://exemplo.com/nova-url'}),
        }
