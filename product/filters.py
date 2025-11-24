from django_filters import rest_framework as filters
from .models import NetworkNode


class NetworkNodeFilter(filters.FilterSet):
    country = filters.CharFilter(field_name='country', lookup_expr='iexact')
    city = filters.CharFilter(field_name='city', lookup_expr='icontains')
    node_type = filters.ChoiceFilter(choices=NetworkNode.NODE_TYPES)

    # Фильтр по минимальной задолженности
    min_debt = filters.NumberFilter(field_name='debt', lookup_expr='gte')
    max_debt = filters.NumberFilter(field_name='debt', lookup_expr='lte')

    # Фильтр по наличию поставщика
    has_supplier = filters.BooleanFilter(field_name='supplier', lookup_expr='isnull', exclude=True)

    class Meta:
        model = NetworkNode
        fields = ['country', 'city', 'node_type', 'supplier']