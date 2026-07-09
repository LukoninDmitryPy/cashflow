"""Справочники: статусы, типы, категории и подкатегории."""

from django.db import models


class Status(models.Model):
    """Статус записи ДДС (Бизнес, Личное, Налог и т.д.)."""

    name = models.CharField('Название', max_length=100, unique=True)

    class Meta:
        verbose_name = 'Статус'
        verbose_name_plural = 'Статусы'
        ordering = ['name']

    def __str__(self):
        return self.name


class TransactionType(models.Model):
    """Тип операции (Пополнение, Списание и т.д.)."""

    name = models.CharField('Название', max_length=100, unique=True)

    class Meta:
        verbose_name = 'Тип'
        verbose_name_plural = 'Типы'
        ordering = ['name']

    def __str__(self):
        return self.name


class Category(models.Model):
    """Категория, привязанная к типу операции."""

    name = models.CharField('Название', max_length=100)
    transaction_type = models.ForeignKey(
        TransactionType,
        on_delete=models.PROTECT,
        related_name='categories',
        verbose_name='Тип',
    )

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']
        unique_together = [('name', 'transaction_type')]

    def __str__(self):
        return f'{self.name} ({self.transaction_type})'


class Subcategory(models.Model):
    """Подкатегория, привязанная к категории."""

    name = models.CharField('Название', max_length=100)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='subcategories',
        verbose_name='Категория',
    )

    class Meta:
        verbose_name = 'Подкатегория'
        verbose_name_plural = 'Подкатегории'
        ordering = ['name']
        unique_together = [('name', 'category')]

    def __str__(self):
        return f'{self.name} ({self.category.name})'
