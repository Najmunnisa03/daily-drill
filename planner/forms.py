from django import forms
from .models import Subject, ScheduledDay

# Form 1: For adding a new subject to the list
class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ['name', 'image_url']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Python'}),
            'image_url': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'https://example.com/image.png'}),
        }

# Form 2: For scheduling a subject on a date
class ScheduledDayForm(forms.ModelForm):
    class Meta:
        model = ScheduledDay
        fields = ['date', 'subject', 'is_test']
        widgets = {
            # This gives a nice popup calendar
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), 
            'subject': forms.Select(attrs={'class': 'form-select'}),
        }