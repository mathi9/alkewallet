from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Cliente, Cuenta, Transaccion
import random


class RegistroForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=True, label='Nombre')
    last_name = forms.CharField(max_length=50, required=True, label='Apellido')
    telefono = forms.CharField(max_length=20, required=False, label='Teléfono')
    direccion = forms.CharField(max_length=200, required=False, label='Dirección')

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')


class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ('telefono', 'direccion')


class CuentaForm(forms.ModelForm):
    class Meta:
        model = Cuenta
        fields = ('tipo',)

    def save(self, commit=True):
        cuenta = super().save(commit=False)
        # Genera número de cuenta automáticamente
        cuenta.numero_cuenta = str(random.randint(1000000000, 9999999999))
        if commit:
            cuenta.save()
        return cuenta


class TransaccionForm(forms.ModelForm):
    class Meta:
        model = Transaccion
        fields = ('cuenta_origen', 'cuenta_destino', 'tipo', 'monto', 'descripcion')

    def clean(self):
        cleaned_data = super().clean()
        tipo = cleaned_data.get('tipo')
        monto = cleaned_data.get('monto')
        cuenta_origen = cleaned_data.get('cuenta_origen')
        cuenta_destino = cleaned_data.get('cuenta_destino')

        if cuenta_origen and monto:
            if tipo in ('retiro', 'transferencia') and cuenta_origen.saldo < monto:
                raise forms.ValidationError('Saldo insuficiente para esta operación.')

        if tipo == 'transferencia' and not cuenta_destino:
            raise forms.ValidationError('Las transferencias requieren una cuenta destino.')

        return cleaned_data