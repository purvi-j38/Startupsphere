from django import forms
from .models import StartupIdea

class StartupIdeaForm(forms.ModelForm):
    class Meta:
        model = StartupIdea
        fields = [
            'name', 'industry', 'venture_type', 'location_area', 'target_country', 'estimated_budget', 
            'funding_requirement', 'description', 'problem_statement', 
            'target_audience', 'additional_notes'
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control form-glass-input', 
                'placeholder': 'Enter your startup or project name',
                'required': 'required'
            }),
            'industry': forms.TextInput(attrs={
                'class': 'form-control form-glass-input', 
                'placeholder': 'e.g., FinTech, SaaS, Cafe, HealthTech',
                'list': 'industry-list',
                'required': 'required'
            }),
            'venture_type': forms.Select(attrs={
                'class': 'form-select form-glass-input',
                'required': 'required'
            }),
            'location_area': forms.TextInput(attrs={
                'class': 'form-control form-glass-input',
                'placeholder': 'e.g., Bandra West Mumbai, Tier-2 Gujarat (optional)'
            }),
            'target_country': forms.TextInput(attrs={
                'class': 'form-control form-glass-input', 
                'placeholder': 'e.g., India, United States, United Kingdom',
                'required': 'required'
            }),
            'estimated_budget': forms.NumberInput(attrs={
                'class': 'form-control form-glass-input', 
                'placeholder': 'e.g. 5000',
                'min': '0',
                'required': 'required'
            }),
            'funding_requirement': forms.NumberInput(attrs={
                'class': 'form-control form-glass-input', 
                'placeholder': 'e.g. 25000',
                'min': '0',
                'required': 'required'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control form-glass-input', 
                'rows': 3, 
                'placeholder': 'Outline your core business idea, product concept, and goals in details...',
                'required': 'required'
            }),
            'problem_statement': forms.Textarea(attrs={
                'class': 'form-control form-glass-input', 
                'rows': 3, 
                'placeholder': 'Identify the direct pain point or gap you are solving and why it is critical...',
                'required': 'required'
            }),
            'target_audience': forms.Textarea(attrs={
                'class': 'form-control form-glass-input', 
                'rows': 3, 
                'placeholder': 'Detail who benefits from this service. Specify age, profiles, and sizing if known...',
                'required': 'required'
            }),
            'additional_notes': forms.Textarea(attrs={
                'class': 'form-control form-glass-input', 
                'rows': 2, 
                'placeholder': 'Any specific competitor notes or guidelines for the AI consultant (optional)',
            }),
        }
