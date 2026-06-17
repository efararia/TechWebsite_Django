"""
Comment forms
"""

from django import forms
from .models import Comment, CommentReport


class CommentForm(forms.ModelForm):
    """Comment submission form"""
    
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Write your comment here... (Markdown supported)'
            })
        }


class CommentReportForm(forms.ModelForm):
    """Comment report form"""
    
    class Meta:
        model = CommentReport
        fields = ['reason', 'description']
        widgets = {
            'reason': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Provide additional details (optional)'
            })
        }
