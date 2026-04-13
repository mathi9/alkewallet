from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.db import connection
from django.db.models import Sum, Count
from .models import Cliente, Cuenta, Transaccion
from .forms import RegistroForm, CuentaForm, TransaccionForm
import decimal


# Auth Views
class RegisterView(View):
    def get(self, request):
        form = RegistroForm()
        return render(request, 'gestion/register.html', {'form': form})

    def post(self, request):
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            Cliente.objects.create(
                usuario=user,
                telefono=form.cleaned_data.get('telefono'),
                direccion=form.cleaned_data.get('direccion')
            )
            login(request, user)
            return redirect('cliente_dashboard')
        return render(request, 'gestion/register.html', {'form': form})


class LoginView(View):
    def get(self, request):
        return render(request, 'gestion/login.html')

    def post(self, request):
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('cliente_dashboard')
        return render(request, 'gestion/login.html', {'error': 'Credenciales incorrectas'})


class LogoutView(View):
    def post(self, request):
        logout(request)
        return redirect('login')


# Dashboard
class DashboardView(LoginRequiredMixin, View):
    def get(self, request):
        try:
            cliente = request.user.cliente
        except Cliente.DoesNotExist:
            cliente = Cliente.objects.create(usuario=request.user)

        cuentas = Cuenta.objects.filter(cliente=cliente)

        # Consulta personalizada con ORM
        resumen = cuentas.aggregate(
            total_saldo=Sum('saldo'),
            total_cuentas=Count('id')
        )

        # Consulta con raw SQL
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*) FROM gestion_transaccion t
                INNER JOIN gestion_cuenta c ON t.cuenta_origen_id = c.id
                WHERE c.cliente_id = %s
            """, [cliente.id])
            total_transacciones = cursor.fetchone()[0]

        transacciones = Transaccion.objects.filter(
            cuenta_origen__cliente=cliente
        ).order_by('-fecha')[:5]

        return render(request, 'gestion/dashboard.html', {
            'cliente': cliente,
            'cuentas': cuentas,
            'resumen': resumen,
            'total_transacciones': total_transacciones,
            'transacciones': transacciones,
        })


# Cuenta Views
class CuentaCreateView(LoginRequiredMixin, View):
    def get(self, request):
        form = CuentaForm()
        return render(request, 'gestion/cuenta_form.html', {'form': form})

    def post(self, request):
        form = CuentaForm(request.POST)
        if form.is_valid():
            cuenta = form.save(commit=False)
            cuenta.cliente = request.user.cliente
            cuenta.save()
            return redirect('cliente_dashboard')
        return render(request, 'gestion/cuenta_form.html', {'form': form})


class CuentaDeleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        cuenta = get_object_or_404(Cuenta, pk=pk, cliente=request.user.cliente)
        cuenta.delete()
        return redirect('cliente_dashboard')


# Transaccion Views
class TransaccionCreateView(LoginRequiredMixin, View):
    def get(self, request):
        form = TransaccionForm()
        form.fields['cuenta_origen'].queryset = Cuenta.objects.filter(
            cliente=request.user.cliente
        )
        return render(request, 'gestion/transaccion_form.html', {'form': form})

    def post(self, request):
        form = TransaccionForm(request.POST)
        form.fields['cuenta_origen'].queryset = Cuenta.objects.filter(
            cliente=request.user.cliente
        )
        if form.is_valid():
            transaccion = form.save(commit=False)
            cuenta = transaccion.cuenta_origen
            monto = transaccion.monto

            # Actualizar saldo según tipo
            if transaccion.tipo == 'deposito':
                cuenta.saldo += monto
            elif transaccion.tipo in ('retiro', 'transferencia'):
                cuenta.saldo -= monto
                if transaccion.tipo == 'transferencia' and transaccion.cuenta_destino:
                    destino = transaccion.cuenta_destino
                    destino.saldo += monto
                    destino.save()

            cuenta.save()
            transaccion.save()
            return redirect('cliente_dashboard')
        return render(request, 'gestion/transaccion_form.html', {'form': form})


class TransaccionListView(LoginRequiredMixin, View):
    def get(self, request):
        # Filtros avanzados con ORM
        transacciones = Transaccion.objects.filter(
            cuenta_origen__cliente=request.user.cliente
        ).select_related('cuenta_origen', 'cuenta_destino').order_by('-fecha')

        # Filtro por tipo si se pasa como parámetro
        tipo = request.GET.get('tipo')
        if tipo:
            transacciones = transacciones.filter(tipo=tipo)

        return render(request, 'gestion/transaccion_list.html', {
            'transacciones': transacciones,
            'tipo_actual': tipo,
        })