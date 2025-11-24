from django.urls import path
from . import views

app_name = 'product'
urlpatterns = [
    # NetworkNode URLs
    path('', views.NetworkNodeListView.as_view(), name='network_nodes_list'),
    path('node/<int:pk>/', views.NetworkNodeDetailView.as_view(), name='network_nodes_detail'),
    path('node/create/', views.NetworkNodeCreateView.as_view(), name='network_nodes_create'),
    path('node/<int:pk>/update/', views.NetworkNodeUpdateView.as_view(), name='network_nodes_update'),
    #path('node/<int:pk>/delete/',views.NetworkNodeDeleteView.as_view(), name='network_node_delete'),

    # Product URLs
    path('products/', views.ProductListView.as_view(), name='product_list'),
    #path('products/<int:pk>/', views.ProductDetailView.as_view(), name='product_detail'),
    #path('products/create/', views.ProductCreateView.as_view(), name='product_create'),
   # path('products/<int:pk>/update/', views.ProductUpdateView.as_view(), name='product_update'),
   #path('products/<int:pk>/delete/', views.ProductDeleteView.as_view(), name='product_delete'),
]