from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from dictionaries.models import Category, Status, Subcategory, TransactionType

from .models import CashFlowRecord


class CashFlowModelTests(TestCase):
    def setUp(self):
        self.status = Status.objects.create(name='Бизнес')
        self.income = TransactionType.objects.create(name='Пополнение')
        self.expense = TransactionType.objects.create(name='Списание')
        self.category = Category.objects.create(
            name='Маркетинг',
            transaction_type=self.expense,
        )
        self.subcategory = Subcategory.objects.create(
            name='Avito',
            category=self.category,
        )

    def test_valid_record(self):
        record = CashFlowRecord.objects.create(
            status=self.status,
            transaction_type=self.expense,
            category=self.category,
            subcategory=self.subcategory,
            amount=Decimal('1000.00'),
        )
        self.assertEqual(record.amount, Decimal('1000.00'))

    def test_category_must_match_type(self):
        with self.assertRaises(ValidationError):
            CashFlowRecord.objects.create(
                status=self.status,
                transaction_type=self.income,
                category=self.category,
                subcategory=self.subcategory,
                amount=Decimal('100.00'),
            )

    def test_subcategory_must_match_category(self):
        other = Category.objects.create(name='Инфраструктура', transaction_type=self.expense)
        with self.assertRaises(ValidationError):
            CashFlowRecord.objects.create(
                status=self.status,
                transaction_type=self.expense,
                category=other,
                subcategory=self.subcategory,
                amount=Decimal('100.00'),
            )


class CashFlowViewTests(TestCase):
    def setUp(self):
        self.status = Status.objects.create(name='Личное')
        self.expense = TransactionType.objects.create(name='Списание')
        self.category = Category.objects.create(
            name='Инфраструктура',
            transaction_type=self.expense,
        )
        self.subcategory = Subcategory.objects.create(
            name='VPS',
            category=self.category,
        )

    def test_list_page(self):
        response = self.client.get(reverse('cashflow:list'))
        self.assertEqual(response.status_code, 200)

    def test_create_record(self):
        response = self.client.post(
            reverse('cashflow:create'),
            {
                'created_at': '2025-01-01',
                'status': self.status.pk,
                'transaction_type': self.expense.pk,
                'category': self.category.pk,
                'subcategory': self.subcategory.pk,
                'amount': '1500.00',
                'comment': 'Тест',
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(CashFlowRecord.objects.count(), 1)

    def test_api_options(self):
        response = self.client.get(
            '/api/options/categories/',
            {'transaction_type': self.expense.pk},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
