from django import forms
from .models import Article
from markdownx.widgets import MarkdownxWidget


class ArticleForm(forms.ModelForm):

    class Meta:
        model = Article
        fields = ('title', 'category', 'image', 'preview_text', 'content')
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Article title',
            }),
            'category': forms.Select(attrs={
                'class': 'form-input',
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-input',
                'accept': 'image/*',
            }),
            'preview_text': forms.Textarea(attrs={
                'class': 'form-input',
                'placeholder': 'Short description for preview (up to 500 characters)...',
                'rows': 3,
            }),
            'content': MarkdownxWidget(attrs={
                'class': 'form-input form-textarea',
                'placeholder': 'Article text (Markdown supported)...',
            }),
        }
