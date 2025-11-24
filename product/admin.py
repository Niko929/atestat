from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Count
from .models import NetworkNode, Product


class CityFilter(admin.SimpleListFilter):
    """
    Фильтр по названию города
    """
    title = 'Город'
    parameter_name = 'city'

    def lookups(self, request, model_admin):
        # Получаем список всех городов, которые используются в сети
        cities = NetworkNode.objects.values_list('city', flat=True).distinct().order_by('city')
        return [(city, city) for city in cities if city]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(city=self.value())
        return queryset


class ProductInline(admin.TabularInline):
    model = Product
    extra = 1
    fields = ['name', 'model', 'release_date', 'years_on_market_display']
    readonly_fields = ['years_on_market_display']

    def years_on_market_display(self, obj):
        return obj.years_on_market

    years_on_market_display.short_description = 'Лет на рынке'


@admin.register(NetworkNode)
class NetworkNodeAdmin(admin.ModelAdmin):
    # Настройка вывода списка объектов
    list_display = [
        'name',
        'node_type_display',
        'hierarchy_level_display',
        'email',
        'city',
        'country',
        'debt_display',
        'supplier_link',
        'products_count',
        'created_at_formatted'
    ]

    # Фильтры в списке объектов
    list_filter = [
        CityFilter,  # Кастомный фильтр по городу
        'country',
        'node_type',
        'created_at'
    ]

    # Поиск по полям
    search_fields = [
        'name',
        'email',
        'city',
        'country',
        'street'
    ]

    # Только для чтения поля
    readonly_fields = [
        'created_at',
        'hierarchy_level_display',
        'full_address_display',
        'contact_info_display',
        'supplier_link_detail'  # Ссылка на поставщика на странице объекта
    ]

    # Inline для продуктов
    inlines = [ProductInline]

    # Admin actions
    actions = ['clear_debt_action']

    # Группировка полей на странице редактирования
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'node_type', 'supplier')
        }),
        ('Контактная информация', {
            'fields': ('email', 'country', 'city', 'street', 'house_number')
        }),
        ('Финансовая информация', {
            'fields': ('debt',)
        }),
        ('Дополнительная информация', {
            'fields': (
                'supplier_link_detail',
                'created_at',
                'hierarchy_level_display',
                'full_address_display',
                'contact_info_display'
            ),
            'classes': ('collapse',)
        }),
    )

    # Оптимизация запросов для списка объектов
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        queryset = queryset.annotate(products_count=Count('products'))
        return queryset

    # Методы для форматирования отображения в списке

    def node_type_display(self, obj):
        return obj.get_node_type_display()

    node_type_display.short_description = 'Тип звена'
    node_type_display.admin_order_field = 'node_type'

    def hierarchy_level_display(self, obj):
        return obj.hierarchy_level

    hierarchy_level_display.short_description = 'Уровень иерархии'

    def debt_display(self, obj):
        return f"{obj.debt:.2f} руб."

    debt_display.short_description = 'Задолженность'
    debt_display.admin_order_field = 'debt'

    def products_count(self, obj):
        # Используем аннотированное значение если есть, иначе считаем
        count = getattr(obj, 'products_count', obj.products.count())
        url = (
                reverse('admin:electronics_network_product_changelist')
                + f'?network_node__id__exact={obj.id}'
        )
        return format_html('<a href="{}">{} продуктов</a>', url, count)

    products_count.short_description = 'Количество продуктов'
    products_count.admin_order_field = 'products_count'

    def created_at_formatted(self, obj):
        return obj.created_at.strftime("%d.%m.%Y %H:%M")

    created_at_formatted.short_description = 'Создан'
    created_at_formatted.admin_order_field = 'created_at'

    # Ссылка на поставщика в списке объектов
    def supplier_link(self, obj):
        if obj.supplier:
            url = reverse('admin:electronics_network_networknode_change', args=[obj.supplier.id])
            return format_html(
                '<a href="{}" style="font-weight: bold;">{}</a>',
                url,
                obj.supplier.name
            )
        return format_html('<span style="color: #999;">—</span>')

    supplier_link.short_description = 'Поставщик'
    supplier_link.admin_order_field = 'supplier'

    # Ссылка на поставщика на странице объекта (детальный просмотр)
    def supplier_link_detail(self, obj):
        if obj.supplier:
            url = reverse('admin:electronics_network_networknode_change', args=[obj.supplier.id])
            return format_html(
                '''
                <div style="padding: 10px; background: #f8f8f8; border-radius: 5px;">
                    <strong>Поставщик:</strong><br>
                    <a href="{}" style="font-size: 14px;">{} ({})</a><br>
                    <span style="font-size: 12px; color: #666;">Email: {}</span><br>
                    <span style="font-size: 12px; color: #666;">Город: {}</span>
                </div>
                ''',
                url,
                obj.supplier.name,
                obj.supplier.get_node_type_display(),
                obj.supplier.email,
                obj.supplier.city
            )
        return format_html(
            '<div style="padding: 10px; background: #f0f0f0; border-radius: 5px;">'
            '<strong>Поставщик:</strong><br>'
            '<span style="color: #999;">Отсутствует (это завод или независимое звено)</span>'
            '</div>'
        )

    supplier_link_detail.short_description = 'Информация о поставщике'

    def full_address_display(self, obj):
        return format_html(
            '<strong>Полный адрес:</strong><br>{}',
            obj.get_full_address()
        )

    full_address_display.short_description = 'Адрес'

    def contact_info_display(self, obj):
        contact_info = obj.get_contact_info()
        return format_html(
            """
            <div style="padding: 8px; background: #f0f8ff; border-radius: 5px;">
                <strong>Контактная информация:</strong><br>
                <strong>Email:</strong> {}<br>
                <strong>Адрес:</strong> {}
            </div>
            """,
            contact_info['email'],
            contact_info['address']
        )

    contact_info_display.short_description = 'Контакты'

    # Admin action для очистки задолженности
    def clear_debt_action(self, request, queryset):
        """
        Admin action для очистки задолженности перед поставщиком у выбранных объектов
        """
        updated_count = queryset.update(debt=0)

        # Формируем сообщение в зависимости от количества обновленных объектов
        if updated_count == 1:
            message = 'Задолженность очищена для 1 объекта'
        else:
            message = f'Задолженность очищена для {updated_count} объектов'

        self.message_user(request, message)

    clear_debt_action.short_description = '✅ Очистить задолженность перед поставщиком'

    # Настройка отображения пустых значений
    empty_value_display = '—'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        'name',
        'model',
        'release_date',
        'years_on_market_display',
        'network_node_link'
    ]

    list_filter = [
        'release_date',
        'network_node',
        'network_node__city',  # Фильтр по городу звена сети
        'network_node__node_type'
    ]

    search_fields = [
        'name',
        'model',
        'network_node__name',
        'network_node__city'
    ]

    date_hierarchy = 'release_date'

    # Фильтр по городу для продуктов
    class NetworkNodeCityFilter(admin.SimpleListFilter):
        title = 'Город звена сети'
        parameter_name = 'network_node_city'

        def lookups(self, request, model_admin):
            cities = NetworkNode.objects.values_list('city', flat=True).distinct().order_by('city')
            return [(city, city) for city in cities if city]

        def queryset(self, request, queryset):
            if self.value():
                return queryset.filter(network_node__city=self.value())
            return queryset

    list_filter.append(NetworkNodeCityFilter)

    def network_node_link(self, obj):
        url = reverse('admin:electronics_network_networknode_change', args=[obj.network_node.id])
        return format_html(
            '<a href="{}"><strong>{}</strong></a><br><small>{}, {}</small>',
            url,
            obj.network_node.name,
            obj.network_node.get_node_type_display(),
            obj.network_node.city
        )

    network_node_link.short_description = 'Звено сети'

    def years_on_market_display(self, obj):
        years = obj.years_on_market
        color = "#28a745" if years <= 2 else "#6c757d"  # Зеленый для новых продуктов, серый для старых
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} лет</span>',
            color, years
        )

    years_on_market_display.short_description = 'Лет на рынке'
    years_on_market_display.admin_order_field = 'release_date'