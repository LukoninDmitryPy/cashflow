"""Заполнение справочников начальными данными из ТЗ."""

from django.core.management.base import BaseCommand

from dictionaries.models import Category, Status, Subcategory, TransactionType


class Command(BaseCommand):
    help = 'Создаёт статусы, типы, категории и подкатегории по умолчанию'

    def handle(self, *args, **options):
        for name in ('Бизнес', 'Личное', 'Налог'):
            Status.objects.get_or_create(name=name)

        income, _ = TransactionType.objects.get_or_create(name='Пополнение')
        expense, _ = TransactionType.objects.get_or_create(name='Списание')

        infra, _ = Category.objects.get_or_create(
            name='Инфраструктура',
            transaction_type=expense,
        )
        marketing, _ = Category.objects.get_or_create(
            name='Маркетинг',
            transaction_type=expense,
        )
        salary, _ = Category.objects.get_or_create(
            name='Выручка',
            transaction_type=income,
        )

        for name in ('VPS', 'Proxy'):
            Subcategory.objects.get_or_create(name=name, category=infra)
        for name in ('Farpost', 'Avito'):
            Subcategory.objects.get_or_create(name=name, category=marketing)
        Subcategory.objects.get_or_create(name='Продажи', category=salary)

        self.stdout.write(self.style.SUCCESS('Справочники успешно заполнены.'))
