from django.contrib import admin

from .models import CashFlowRecord


@admin.register(CashFlowRecord)
class CashFlowRecordAdmin(admin.ModelAdmin):
    list_display = (
        'created_at',
        'status',
        'transaction_type',
        'category',
        'subcategory',
        'amount',
    )
    list_filter = (
        'created_at',
        'status',
        'transaction_type',
        'category',
        'subcategory',
    )
    search_fields = ('comment',)
    date_hierarchy = 'created_at'
