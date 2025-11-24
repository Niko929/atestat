from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db.models import Count, Q
from django.contrib import messages
from .models import NetworkNode, Product


class NetworkNodeListView(ListView):
    model = NetworkNode
    template_name = 'network_nodes/list.html'
    context_object_name = 'network_nodes'
    paginate_by = 12

    def get_queryset(self):
        queryset = NetworkNode.objects.select_related('supplier').prefetch_related('products')

        # Фильтрация
        search = self.request.GET.get('search')
        city = self.request.GET.get('city')
        country = self.request.GET.get('country')
        node_type = self.request.GET.get('node_type')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(email__icontains=search) |
                Q(city__icontains=search) |
                Q(country__icontains=search)
            )

        if city:
            queryset = queryset.filter(city__iexact=city)

        if country:
            queryset = queryset.filter(country__iexact=country)

        if node_type:
            queryset = queryset.filter(node_type=node_type)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Статистика
        context['stats'] = {
            'total_nodes': NetworkNode.objects.count(),
            'factories': NetworkNode.objects.filter(node_type='factory').count(),
            'retail_chains': NetworkNode.objects.filter(node_type='retail').count(),
            'entrepreneurs': NetworkNode.objects.filter(node_type='entrepreneur').count(),
        }

        # Данные для фильтров
        context['cities'] = NetworkNode.objects.values_list('city', flat=True).distinct().order_by('city')
        context['countries'] = NetworkNode.objects.values_list('country', flat=True).distinct().order_by('country')

        return context


class NetworkNodeDetailView(DetailView):
    model = NetworkNode
    template_name = 'network_nodes/detail.html'
    context_object_name = 'network_node'

    def get_queryset(self):
        return NetworkNode.objects.select_related('supplier').prefetch_related('products', 'clients')


class NetworkNodeCreateView(CreateView):
    model = NetworkNode
    template_name = 'network_nodes/form.html'
    fields = [
        'name', 'node_type', 'email', 'country', 'city',
        'street', 'house_number', 'supplier', 'debt'
    ]
    success_url = reverse_lazy('network_nodes_list')

    def form_valid(self, form):
        messages.success(self.request, 'Звено сети успешно создано!')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['network_nodes'] = NetworkNode.objects.all()
        return context


class NetworkNodeUpdateView(UpdateView):
    model = NetworkNode
    template_name = 'network_nodes/form.html'
    fields = [
        'name', 'node_type', 'email', 'country', 'city',
        'street', 'house_number', 'supplier', 'debt'
    ]

    def get_success_url(self):
        return reverse_lazy('network_nodes/detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Изменения успешно сохранены!')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['network_nodes'] = NetworkNode.objects.exclude(id=self.object.id)
        return context


class ProductListView(ListView):
    model = Product
    template_name = 'products/list.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        queryset = Product.objects.select_related('network_node')

        # Фильтрация
        network_node = self.request.GET.get('network_node')
        release_year = self.request.GET.get('release_year')

        if network_node:
            queryset = queryset.filter(network_node_id=network_node)

        if release_year:
            queryset = queryset.filter(release_date__year=release_year)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['network_nodes'] = NetworkNode.objects.all()
        context['release_years'] = Product.objects.dates('release_date', 'year', order='DESC')
        return context

# Добавьте аналогичные представления для Product (DetailView, CreateView, UpdateView, DeleteView)