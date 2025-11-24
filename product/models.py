from django.db import models
from django.core.validators import MinValueValidator, EmailValidator
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.utils import timezone


class ContactInfo(models.Model):
    """
    Абстрактная модель для контактной информации
    """
    email = models.EmailField(
        verbose_name='Email',
        validators=[EmailValidator()]
    )
    country = models.CharField(max_length=100, verbose_name='Страна')
    city = models.CharField(max_length=100, verbose_name='Город')
    street = models.CharField(max_length=255, verbose_name='Улица')
    house_number = models.CharField(max_length=10, verbose_name='Номер дома')

    class Meta:
        abstract = True


class NetworkNode(ContactInfo):
    FACTORY = 'factory'
    RETAIL = 'retail'
    ENTREPRENEUR = 'entrepreneur'

    NODE_TYPES = [
        (FACTORY, 'Завод'),
        (RETAIL, 'Розничная сеть'),
        (ENTREPRENEUR, 'Индивидуальный предприниматель'),
    ]

    # Название
    name = models.CharField(
        max_length=255,
        verbose_name='Название',
        help_text="Полное название звена сети"
    )

    # Тип звена
    node_type = models.CharField(
        max_length=20,
        choices=NODE_TYPES,
        verbose_name='Тип звена'
    )

    # Поставщик (предыдущий по иерархии объект сети)
    supplier = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Поставщик',
        related_name='clients',
        help_text="Предыдущее звено в цепочке поставок"
    )

    # Задолженность перед поставщиком
    debt = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name='Задолженность перед поставщиком',
        help_text="Задолженность в рублях с точностью до копеек"
    )

    # Время создания
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Время создания'
    )

    class Meta:
        verbose_name = 'Звено сети'
        verbose_name_plural = 'Звенья сети'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['supplier']),
            models.Index(fields=['created_at']),
            models.Index(fields=['city']),
        ]

    def __str__(self):
        return f"{self.get_node_type_display()}: {self.name}"

    def clean(self):
        """Валидация бизнес-правил"""
        super().clean()

        # Завод не может иметь поставщика
        if self.node_type == self.FACTORY and self.supplier:
            raise ValidationError({
                'supplier': 'Завод не может иметь поставщика'
            })

        # Проверка циклических зависимостей
        if self.supplier and self._has_supplier_cycle():
            raise ValidationError({
                'supplier': 'Обнаружена циклическая зависимость в цепочке поставщиков'
            })

        # Валидация email для определенных доменов (опционально)
        if hasattr(self, 'validate_email_domain'):
            self.validate_email_domain()

    def _has_supplier_cycle(self):
        """Проверяет наличие циклических зависимостей в цепочке поставщиков"""
        visited = set()
        current = self.supplier

        while current:
            if current.id == self.id:
                return True
            if current.id in visited:
                return True
            visited.add(current.id)
            current = current.supplier

        return False

    @property
    def hierarchy_level(self):
        """
        Вычисляет уровень иерархии на основе цепочки поставщиков.
        Завод всегда уровень 0.
        """
        if self.node_type == self.FACTORY:
            return 0

        if not self.supplier:
            return 0

        return self.supplier.hierarchy_level + 1

    def get_full_address(self):
        """Возвращает полный адрес"""
        return f"{self.country}, {self.city}, {self.street}, д. {self.house_number}"

    def get_contact_info(self):
        """Возвращает контактную информацию"""
        return {
            'email': self.email,
            'address': self.get_full_address()
        }

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


class Product(models.Model):
    """
    Модель продукта
    """
    # Связь с звеном сети
    network_node = models.ForeignKey(
        NetworkNode,
        on_delete=models.CASCADE,
        related_name='products',
        verbose_name='Звено сети'
    )

    # Название продукта
    name = models.CharField(
        max_length=255,
        verbose_name='Название продукта',
        help_text="Наименование продукта"
    )

    # Модель продукта
    model = models.CharField(
        max_length=255,
        verbose_name='Модель',
        help_text="Модель или артикул продукта"
    )

    # Дата выхода продукта на рынок
    release_date = models.DateField(
        verbose_name='Дата выхода на рынок',
        help_text="Дата когда продукт был выпущен на рынок"
    )

    # Дополнительные поля для лучшей организации
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Время создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Время обновления')

    class Meta:
        verbose_name = 'Продукт'
        verbose_name_plural = 'Продукты'
        ordering = ['-release_date', 'name']
        unique_together = ['network_node', 'name', 'model']
        indexes = [
            models.Index(fields=['name', 'model']),
            models.Index(fields=['release_date']),
        ]

    def __str__(self):
        return f"{self.name} {self.model} ({self.release_date.year})"

    def clean(self):
        """Валидация продукта"""
        super().clean()

        # Дата выхода не может быть в будущем
        if self.release_date and self.release_date > timezone.now().date():
            raise ValidationError({
                'release_date': 'Дата выхода продукта не может быть в будущем'
            })

    @property
    def years_on_market(self):
        """Количество лет на рынке"""
        if not self.release_date:
            return 0
        today = timezone.now().date()
        return today.year - self.release_date.year - (
                (today.month, today.day) < (self.release_date.month, self.release_date.day)
        )