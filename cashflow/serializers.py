from rest_framework import serializers

from dictionaries.models import Category, Subcategory

from .models import CashFlowRecord


class CashFlowRecordSerializer(serializers.ModelSerializer):
    status_name = serializers.CharField(source='status.name', read_only=True)
    transaction_type_name = serializers.CharField(
        source='transaction_type.name',
        read_only=True,
    )
    category_name = serializers.CharField(source='category.name', read_only=True)
    subcategory_name = serializers.CharField(source='subcategory.name', read_only=True)

    class Meta:
        model = CashFlowRecord
        fields = (
            'id',
            'created_at',
            'status',
            'status_name',
            'transaction_type',
            'transaction_type_name',
            'category',
            'category_name',
            'subcategory',
            'subcategory_name',
            'amount',
            'comment',
        )

    def validate(self, attrs):
        transaction_type = attrs.get(
            'transaction_type',
            getattr(self.instance, 'transaction_type', None),
        )
        category = attrs.get('category', getattr(self.instance, 'category', None))
        subcategory = attrs.get(
            'subcategory',
            getattr(self.instance, 'subcategory', None),
        )
        amount = attrs.get('amount', getattr(self.instance, 'amount', None))

        if category and transaction_type:
            if category.transaction_type_id != transaction_type.id:
                raise serializers.ValidationError(
                    {'category': 'Категория должна относиться к выбранному типу.'}
                )

        if subcategory and category:
            if subcategory.category_id != category.id:
                raise serializers.ValidationError(
                    {'subcategory': 'Подкатегория должна относиться к выбранной категории.'}
                )

        if amount is not None and amount <= 0:
            raise serializers.ValidationError({'amount': 'Сумма должна быть больше нуля.'})

        return attrs


class CategoryOptionsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name', 'transaction_type')


class SubcategoryOptionsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subcategory
        fields = ('id', 'name', 'category')
