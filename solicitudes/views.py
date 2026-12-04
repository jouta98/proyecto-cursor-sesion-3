from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST
from .forms import FiltroSolicitudForm
from .models import Solicitud
from .selectors import aplicar_filtros, solicitudes_autorizadas

@login_required
def inicio(request):
    saludo = f"Bienvenid@, {request.user.username}"
    return render(request, "solicitudes/inicio.html", {
        "saludo": saludo,
        "letras": list(saludo),
    })

@login_required
def listado(request):
    form = FiltroSolicitudForm(request.GET)
    queryset = solicitudes_autorizadas(request.user)
    if form.is_valid():
        queryset = aplicar_filtros(queryset, form.cleaned_data)
    else:
        queryset = queryset.none()
    page_obj = Paginator(queryset, 10).get_page(request.GET.get("page"))
    parametros = request.GET.copy()
    parametros.pop("page", None)
    return render(request, "solicitudes/listado.html", {
        "form": form, "page_obj": page_obj, "filtros": parametros.urlencode(),
    })

@login_required
@require_GET
def sugerencias(request):
    q = (request.GET.get("q") or "").strip()[:80]
    if not q:
        return JsonResponse([], safe=False)
    queryset = (
        solicitudes_autorizadas(request.user)
        .filter(titulo__icontains=q)
        .order_by("-fecha", "-pk")[:8]
    )
    return JsonResponse(
        [
            {
                "pk": solicitud.pk,
                "titulo": solicitud.titulo,
                "fecha": solicitud.fecha.isoformat(),
                "estado": solicitud.estado,
            }
            for solicitud in queryset
        ],
        safe=False,
    )

@login_required
def detalle(request, pk):
    solicitud = get_object_or_404(solicitudes_autorizadas(request.user), pk=pk)
    return render(request, "solicitudes/detalle.html", {"solicitud": solicitud})

@login_required
@require_POST
def cerrar(request, pk):
    solicitud = get_object_or_404(solicitudes_autorizadas(request.user), pk=pk)
    solicitud.estado = Solicitud.Estado.CERRADA
    solicitud.save(update_fields=["estado"])
    messages.success(request, "Solicitud cerrada.")
    return redirect("detalle", pk=pk)
