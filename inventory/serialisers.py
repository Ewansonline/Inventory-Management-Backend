from rest_framework import serializers
from .models import Category, Supplier, InventoryItem

class CategorySerialiser(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class SupplierSerialiser(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = '__all__'


class InventoryItemSerialiser(serializers.ModelSerializer):
    # Readonly for full details in GET requests
    category_detail = CategorySerialiser(source='category', read_only=True)
    supplier_detail = SupplierSerialiser(source='supplier', read_only=True)
    
    # Calculated field from model
    is_low_stock = serializers.ReadOnlyField()

    class Meta:
        model = InventoryItem
        fields = [
            'id',
            'name',
            'sku',
            'category',
            'category_detail',
            'supplier',
            'supplier_detail',
            'quantity',
            'unit_price',
            'reorder_level',
            'is_low_stock',
            'created_at',
            'updated_at',
        ]