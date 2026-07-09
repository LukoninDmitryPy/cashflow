"""Модель записи о движении денежных средств."""

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from dictionaries.models import Category, Status, Subcategory, TransactionType


class CashFlowRecord(models.Model):
    """Запись ДДС с проверкой зависимостей тип → категория → подкатегория."""

    created_at = models.DateField(
        'Дата создания',
        default=timezone.localdate,
    )
    status = models.ForeignKey(
        Status,
        on_delete=models.PROTECT,
        related_name='records',
        verbose_name='Статус',
    )
    transaction_type = models.ForeignKey(
        TransactionType,
        on_delete=models.PROTECT,
        related_name='records',
        verbose_name='Тип',
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='records',
        verbose_name='Категория',
    )
    subcategory = models.ForeignKey(
        Subcategory,
        on_delete=models.PROTECT,
        related_name='records',
        verbose_name='Подкатегория',
    )
    amount = models.DecimalField(
        'Сумма',
        max_digits=12,
        decimal_places=2,
    )
    comment = models.TextField('Комментарий', blank=True)

    class Meta:
        verbose_name = 'Запись ДДС'
        verbose_name_plural = 'Записи ДДС'
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f'{self.created_at}: {self.amount} ₽ ({self.transaction_type})'

    def clean(self):
        """Серверная валидация логических зависимостей."""
        errors = {}

        if self.category_id and self.transaction_type_id:
            if self.category.transaction_type_id != self.transaction_type_id:
                errors['category'] = (
                    'Категория должна относиться к выбранному типу операции.'
                )

        if self.subcategory_id and self.category_id:
            if self.subcategory.category_id != self.category_id:
                errors['subcategory'] = (
                    'Подкатегория должна относиться к выбранной категории.'
                )

        if self.amount is not None and self.amount <= 0:
            errors['amount'] = 'Сумма должна быть больше нуля.'

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)
