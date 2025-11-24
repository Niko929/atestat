from rest_framework import serializers
from .models import NetworkNode, Product


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'name', 'model', 'release_date', 'years_on_market']
        read_only_fields = ['id', 'years_on_market']


class NetworkNodeSerializer(serializers.ModelSerializer):
    products = ProductSerializer(many=True, read_only=True)
    hierarchy_level = serializers.ReadOnlyField()
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)

    class Meta:
        model = NetworkNode
        fields = [
            'id', 'name', 'node_type', 'email', 'country', 'city',
            'street', 'house_number', 'supplier', 'supplier_name',
            'debt', 'created_at', 'products', 'hierarchy_level'
        ]
        read_only_fields = ['id', 'created_at', 'hierarchy_level', 'supplier_name']


class NetworkNodeUpdateSerializer(serializers.ModelSerializer):
    """
    Сериализатор для обновления с запретом изменения поля debt
    """
    products = ProductSerializer(many=True, read_only=True)
    hierarchy_level = serializers.ReadOnlyField()
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)

    class Meta:
        model = NetworkNode
        fields = [
            'id', 'name', 'node_type', 'email', 'country', 'city',
            'street', 'house_number', 'supplier', 'supplier_name',
            'debt', 'created_at', 'products', 'hierarchy_level'
        ]
        read_only_fields = [
            'id', 'created_at', 'hierarchy_level',
            'supplier_name', 'debt'  # Задолженность нельзя обновлять через API
        ]