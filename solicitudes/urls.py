from django.urls import path
from . import views

urlpatterns = [
    path("", views.listado, name="listado"),
    path("inicio/", views.inicio, name="inicio"),
    path("solicitudes/sugerencias/", views.sugerencias, name="sugerencias"),
    path("solicitudes/<int:pk>/", views.detalle, name="detalle"),
    path("solicitudes/<int:pk>/cerrar/", views.cerrar, name="cerrar"),
]
