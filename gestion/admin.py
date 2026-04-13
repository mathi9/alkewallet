from django.contrib import admin
from .models import Cliente, Cuenta, Transaccion


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'telefono', 'direccion', 'fecha_registro')
    search_fields = ('usuario__username', 'usuario__email', 'telefono')
    list_filter = ('fecha_registro',)


@admin.register(Cuenta)
class CuentaAdmin(admin.ModelAdmin):
    list_display = ('numero_cuenta', 'cliente', 'tipo', 'saldo', 'activa', 'fecha_creacion')
    search_fields = ('numero_cuenta', 'cliente__usuario__username')
    list_filter = ('tipo', 'activa', 'fecha_creacion')


@admin.register(Transaccion)
class TransaccionAdmin(admin.ModelAdmin):
    list_display = ('tipo', 'cuenta_origen', 'cuenta_destino', 'monto', 'fecha')
    search_fields = ('cuenta_origen__numero_cuenta', 'descripcion')
    list_filter = ('tipo', 'fecha')