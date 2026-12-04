from django import forms
from .models import Solicitud

class FiltroSolicitudForm(forms.Form):
    estado = forms.ChoiceField(
        required=False,
        label="Estado",
        choices=[("", "Todos")] + list(Solicitud.Estado.choices),
        widget=forms.Select(attrs={"class": "field__input field__native"}),
    )
    desde = forms.DateField(
        required=False,
        label="Desde",
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(
            attrs={"type": "text", "class": "field__input field__native", "autocomplete": "off"},
            format="%Y-%m-%d",
        ),
    )
    hasta = forms.DateField(
        required=False,
        label="Hasta",
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(
            attrs={"type": "text", "class": "field__input field__native", "autocomplete": "off"},
            format="%Y-%m-%d",
        ),
    )
    q = forms.CharField(
        required=False,
        label="Buscar",
        max_length=80,
        strip=True,
        widget=forms.TextInput(
            attrs={
                "class": "field__input",
                "placeholder": "Buscar por título…",
                "autocomplete": "off",
            }
        ),
    )

    def clean(self):
        datos = super().clean()
        desde, hasta = datos.get("desde"), datos.get("hasta")
        if desde and hasta and desde > hasta:
            raise forms.ValidationError("Desde no puede ser posterior a hasta.")
        return datos
