
from django import forms
from .models import Job, Company


class JobForm(forms.ModelForm):

    class Meta:
        model = Job

        fields = [
            'title',
            'description',
            'skills_required',
            'location',
            'job_type',
            'salary',
            'deadline'
        ]

        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'skills_required': forms.Textarea(attrs={'rows': 3}),
            'deadline': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class CompanyForm(forms.ModelForm):

    class Meta:
        model = Company

        fields = [
            'company_name',
            'description',
            'website',
            'location'
        ]

        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'website': forms.URLInput(
                attrs={'placeholder': 'https://www.example.com'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
