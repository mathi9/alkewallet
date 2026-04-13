from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Cliente, Cuenta, Transaccion
from decimal import Decimal


class ClienteModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            first_name='Ana',
            last_name='García'
        )
        self.cliente = Cliente.objects.create(
            usuario=self.user,
            telefono='123456789',
            direccion='Calle Test 123'
        )

    def test_cliente_creation(self):
        self.assertEqual(self.cliente.telefono, '123456789')
        self.assertEqual(self.cliente.usuario, self.user)

    def test_cliente_str(self):
        self.assertEqual(str(self.cliente), 'Ana García')


class CuentaModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser2',
            password='testpass123'
        )
        self.cliente = Cliente.objects.create(usuario=self.user)
        self.cuenta = Cuenta.objects.create(
            cliente=self.cliente,
            numero_cuenta='1234567890',
            tipo='digital',
            saldo=Decimal('1000.00')
        )

    def test_cuenta_creation(self):
        self.assertEqual(self.cuenta.saldo, Decimal('1000.00'))
        self.assertEqual(self.cuenta.tipo, 'digital')
        self.assertTrue(self.cuenta.activa)

    def test_cuenta_str(self):
        self.assertIn('1234567890', str(self.cuenta))


class TransaccionModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser3',
            password='testpass123'
        )
        self.cliente = Cliente.objects.create(usuario=self.user)
        self.cuenta = Cuenta.objects.create(
            cliente=self.cliente,
            numero_cuenta='9876543210',
            saldo=Decimal('500.00')
        )
        self.transaccion = Transaccion.objects.create(
            cuenta_origen=self.cuenta,
            tipo='deposito',
            monto=Decimal('100.00'),
            descripcion='Depósito test'
        )

    def test_transaccion_creation(self):
        self.assertEqual(self.transaccion.tipo, 'deposito')
        self.assertEqual(self.transaccion.monto, Decimal('100.00'))

    def test_transaccion_str(self):
        self.assertIn('deposito', str(self.transaccion))


class ViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser4',
            password='testpass123'
        )
        self.cliente = Cliente.objects.create(usuario=self.user)

    def test_login_page(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)

    def test_register_page(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('cliente_dashboard'))
        self.assertRedirects(response, '/login/?next=/clientes/')

    def test_dashboard_authenticated(self):
        self.client.login(username='testuser4', password='testpass123')
        response = self.client.get(reverse('cliente_dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_crear_cuenta(self):
        self.client.login(username='testuser4', password='testpass123')
        response = self.client.post(reverse('cuenta_create'), {
            'tipo': 'digital'
        })
        self.assertEqual(Cuenta.objects.filter(cliente=self.cliente).count(), 1)