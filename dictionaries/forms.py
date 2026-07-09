from django import forms

from .models import Category, Status, Subcategory, TransactionType


class StatusForm(forms.ModelForm):
    class Meta:
        model = Status
        fields = ('name',)
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
        }


class TransactionTypeForm(forms.ModelForm):
    class Meta:
        model = TransactionType
        fields = ('name',)
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
        }


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ('name', 'transaction_type')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'transaction_type': forms.Select(attrs={'class': 'form-select', 'required': True}),
        }


class SubcategoryForm(forms.ModelForm):
    class Meta:
        model = Subcategory
        fields = ('name', 'category')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'category': forms.Select(attrs={'class': 'form-select', 'required': True}),
        }
