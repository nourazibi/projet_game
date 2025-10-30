from django import forms
from .models import GameProject

class GameForm(forms.ModelForm):
    class Meta:
        model = GameProject
        fields = ['title', 'genre', 'ambiance', 'keywords', 'references']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Titre du jeu'}),
            'genre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: RPG, Action, Simulation...'}),
            'ambiance': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: sombre, humoristique...'}),
            'keywords': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Mots-clés optionnels'}),
            'references': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Références ou inspirations'}),
        }
