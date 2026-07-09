from django import forms

from dictionaries.models import Category, Status, Subcategory, TransactionType

from .models import CashFlowRecord


class CashFlowRecordForm(forms.ModelForm):
    """Форма записи ДДС с серверной проверкой зависимостей."""

    class Meta:
        model = CashFlowRecord
        fields = (
            'created_at',
            'status',
            'transaction_type',
            'category',
            'subcategory',
            'amount',
            'comment',
        )
        widgets = {
            'created_at': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date', 'class': 'form-control', 'required': True},
            ),
            'status': forms.Select(attrs={'class': 'form-select', 'required': True}),
            'transaction_type': forms.Select(
                attrs={'class': 'form-select', 'id': 'id_transaction_type', 'required': True}
            ),
            'category': forms.Select(
                attrs={'class': 'form-select', 'id': 'id_category', 'required': True}
            ),
            'subcategory': forms.Select(
                attrs={'class': 'form-select', 'id': 'id_subcategory', 'required': True}
            ),
            'amount': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'step': '0.01',
                    'min': '0.01',
                    'required': True,
                }
            ),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['status'].queryset = Status.objects.all()
        self.fields['transaction_type'].queryset = TransactionType.objects.all()
        self.fields['comment'].required = False

        type_id = None
        category_id = None

        if self.data:
            type_id = self.data.get('transaction_type')
            category_id = self.data.get('category')
        elif self.instance.pk:
            type_id = self.instance.transaction_type_id
            category_id = self.instance.category_id

        if type_id:
            self.fields['category'].queryset = Category.objects.filter(
                transaction_type_id=type_id
            )
        else:
            self.fields['category'].queryset = Category.objects.none()

        if category_id:
            self.fields['subcategory'].queryset = Subcategory.objects.filter(
                category_id=category_id
            )
        else:
            self.fields['subcategory'].queryset = Subcategory.objects.none()

    def clean(self):
        cleaned = super().clean()
        transaction_type = cleaned.get('transaction_type')
        category = cleaned.get('category')
        subcategory = cleaned.get('subcategory')
        amount = cleaned.get('amount')

        if category and transaction_type and category.transaction_type_id != transaction_type.id:
            self.add_error(
                'category',
                'Категория должна относиться к выбранному типу операции.',
            )

        if subcategory and category and subcategory.category_id != category.id:
            self.add_error(
                'subcategory',
                'Подкатегория должна относиться к выбранной категории.',
            )

        if amount is not None and amount <= 0:
            self.add_error('amount', 'Сумма должна быть больше нуля.')

        return cleaned


class CashFlowFilterForm(forms.Form):
    """Фильтры списка записей ДДС."""

    date_from = forms.DateField(
        required=False,
        label='Дата с',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
    )
    date_to = forms.DateField(
        required=False,
        label='Дата по',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
    )
    status = forms.ModelChoiceField(
        queryset=Status.objects.all(),
        required=False,
        label='Статус',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    transaction_type = forms.ModelChoiceField(
        queryset=TransactionType.objects.all(),
        required=False,
        label='Тип',
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'filter_transaction_type'}),
    )
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        label='Категория',
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'filter_category'}),
    )
    subcategory = forms.ModelChoiceField(
        queryset=Subcategory.objects.all(),
        required=False,
        label='Подкатегория',
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'filter_subcategory'}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        type_id = self.data.get('transaction_type') if self.data else None
        category_id = self.data.get('category') if self.data else None

        if type_id:
            self.fields['category'].queryset = Category.objects.filter(
                transaction_type_id=type_id
            )
        if category_id:
            self.fields['subcategory'].queryset = Subcategory.objects.filter(
                category_id=category_id
            )
