from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),

    # Dashboard
    path('clientes/', views.DashboardView.as_view(), name='cliente_dashboard'),

    # Cuentas
    path('cuentas/nueva/', views.CuentaCreateView.as_view(), name='cuenta_create'),
    path('cuentas/<int:pk>/eliminar/', views.CuentaDeleteView.as_view(), name='cuenta_delete'),

    # Transacciones
    path('transacciones/', views.TransaccionListView.as_view(), name='transaccion_list'),
    path('transacciones/nueva/', views.TransaccionCreateView.as_view(), name='transaccion_create'),
]