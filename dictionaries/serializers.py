from rest_framework import serializers

from .models import Category, Status, Subcategory, TransactionType


class StatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Status
        fields = ('id', 'name')


class TransactionTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransactionType
        fields = ('id', 'name')


class CategorySerializer(serializers.ModelSerializer):
    transaction_type_name = serializers.CharField(
        source='transaction_type.name',
        read_only=True,
    )

    class Meta:
        model = Category
        fields = ('id', 'name', 'transaction_type', 'transaction_type_name')


class SubcategorySerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Subcategory
        fields = ('id', 'name', 'category', 'category_name')
