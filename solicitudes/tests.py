import os
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import FiltroSolicitudForm
from .models import Solicitud
from .selectors import aplicar_filtros, solicitudes_autorizadas

class PruebasIniciales(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ana = get_user_model().objects.create_user(username="ana")
        cls.bruno = get_user_model().objects.create_user(username="bruno")
        cls.propia = Solicitud.objects.create(titulo="Propia", propietario=cls.ana)
        cls.ajena = Solicitud.objects.create(titulo="Ajena", propietario=cls.bruno)

    def test_listado_exige_login(self):
        self.assertEqual(self.client.get(reverse("listado")).status_code, 302)

    def test_listado_solo_propias(self):
        self.client.force_login(self.ana)
        respuesta = self.client.get(reverse("listado"))
        self.assertContains(respuesta, "Propia")
        self.assertNotContains(respuesta, "Ajena")

    def test_rango_invertido(self):
        form = FiltroSolicitudForm({"desde": "2026-12-02", "hasta": "2026-12-01"})
        self.assertFalse(form.is_valid())

    def test_fecha_normalizada(self):
        form = FiltroSolicitudForm({"desde": "2026-12-01"})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["desde"], date(2026, 12, 1))


class PruebasPlanCA01(TestCase):
    """TP-CA01-02, TP-CA01-03"""

    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="ana")
        cls.solicitud = Solicitud.objects.create(titulo="Una", propietario=cls.user)

    def test_detalle_exige_login(self):
        self.assertEqual(
            self.client.get(reverse("detalle", args=[self.solicitud.pk])).status_code,
            302,
        )

    def test_cerrar_exige_login(self):
        self.assertEqual(
            self.client.get(reverse("cerrar", args=[self.solicitud.pk])).status_code,
            302,
        )


class PruebasPlanCA02(TestCase):
    """TP-CA02-02"""

    @classmethod
    def setUpTestData(cls):
        cls.ana = get_user_model().objects.create_user(username="ana")
        base = timezone.localdate()
        for i in range(11):
            Solicitud.objects.create(
                titulo=f"Item {i + 1}",
                propietario=cls.ana,
                fecha=base - timedelta(days=i),
            )

    def test_paginacion_diez_por_pagina(self):
        self.client.force_login(self.ana)
        p1 = self.client.get(reverse("listado"))
        p2 = self.client.get(reverse("listado"), {"page": "2"})
        self.assertEqual(p1.context["page_obj"].paginator.per_page, 10)
        self.assertEqual(len(p1.context["page_obj"]), 10)
        self.assertEqual(len(p2.context["page_obj"]), 1)


class PruebasPlanCA03(TestCase):
    """TP-CA03-01, TP-CA03-02"""

    def test_formulario_vacio_valido(self):
        form = FiltroSolicitudForm({})
        self.assertTrue(form.is_valid())

    def test_solo_estado_valido(self):
        form = FiltroSolicitudForm({"estado": "abierta"})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["estado"], "abierta")


class PruebasPlanCA04(TestCase):
    """TP-CA04-02, TP-CA04-03"""

    @classmethod
    def setUpTestData(cls):
        cls.ana = get_user_model().objects.create_user(username="ana")
        d = date(2026, 6, 15)
        cls.en_borde = Solicitud.objects.create(
            titulo="Borde", propietario=cls.ana, fecha=d, estado="abierta"
        )
        cls.otra = Solicitud.objects.create(
            titulo="Otra",
            propietario=cls.ana,
            fecha=date(2026, 5, 1),
            estado="cerrada",
        )

    def test_fechas_inclusivas_en_bordes(self):
        qs = solicitudes_autorizadas(self.ana)
        filtrado = aplicar_filtros(
            qs, {"desde": date(2026, 6, 15), "hasta": date(2026, 6, 15)}
        )
        self.assertEqual(list(filtrado), [self.en_borde])

    def test_filtros_combinados_and(self):
        qs = solicitudes_autorizadas(self.ana)
        filtrado = aplicar_filtros(
            qs,
            {
                "estado": "abierta",
                "desde": date(2026, 6, 1),
                "hasta": date(2026, 6, 30),
            },
        )
        self.assertEqual(list(filtrado), [self.en_borde])


class PruebasPlanCA05(TestCase):
    """TP-CA05-01, TP-CA05-02"""

    @classmethod
    def setUpTestData(cls):
        cls.ana = get_user_model().objects.create_user(username="ana")
        Solicitud.objects.create(titulo="Una", propietario=cls.ana)

    def test_rango_invalido_sin_resultados(self):
        self.client.force_login(self.ana)
        r = self.client.get(
            reverse("listado"),
            {"desde": "2026-12-02", "hasta": "2026-12-01"},
        )
        self.assertFalse(r.context["form"].is_valid())
        self.assertEqual(len(r.context["page_obj"]), 0)

    def test_fecha_malformada_sin_resultados(self):
        self.client.force_login(self.ana)
        r = self.client.get(reverse("listado"), {"desde": "no-es-fecha"})
        self.assertFalse(r.context["form"].is_valid())
        self.assertEqual(len(r.context["page_obj"]), 0)


class PruebasPlanCA06(TestCase):
    """TP-CA06-01, TP-CA06-02"""

    @classmethod
    def setUpTestData(cls):
        cls.ana = get_user_model().objects.create_user(username="ana")
        cls.bruno = get_user_model().objects.create_user(username="bruno")
        cls.ajena = Solicitud.objects.create(
            titulo="Ajena", propietario=cls.bruno, estado="abierta"
        )

    def test_detalle_solicitud_ajena_404(self):
        self.client.force_login(self.ana)
        respuesta = self.client.get(reverse("detalle", args=[self.ajena.pk]))
        self.assertEqual(respuesta.status_code, 404)
        self.assertContains(respuesta, "Página no encontrada", status_code=404)

    def test_cerrar_solicitud_ajena_404(self):
        self.client.force_login(self.ana)
        self.assertEqual(
            self.client.post(reverse("cerrar", args=[self.ajena.pk])).status_code,
            404,
        )


class PruebasPlanCA07(TestCase):
    """TP-CA07-01, TP-CA07-02"""

    @classmethod
    def setUpTestData(cls):
        cls.ana = get_user_model().objects.create_user(username="ana")
        cls.propia = Solicitud.objects.create(
            titulo="Propia", propietario=cls.ana, estado="abierta"
        )

    def test_cerrar_no_acepta_get(self):
        self.client.force_login(self.ana)
        self.client.get(reverse("cerrar", args=[self.propia.pk]))
        self.propia.refresh_from_db()
        self.assertEqual(self.propia.estado, Solicitud.Estado.ABIERTA)

    def test_cerrar_post_persiste(self):
        self.client.force_login(self.ana)
        self.client.post(reverse("cerrar", args=[self.propia.pk]))
        self.propia.refresh_from_db()
        self.assertEqual(self.propia.estado, Solicitud.Estado.CERRADA)


class PruebasPlanCA08(TestCase):
    """TP-CA08-01, TP-CA08-02"""

    @classmethod
    def setUpTestData(cls):
        cls.ana = get_user_model().objects.create_user(username="ana")
        cls.propia = Solicitud.objects.create(
            titulo="Propia", propietario=cls.ana, estado="abierta"
        )

    def test_post_cerrar_sin_csrf_rechazado(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.ana)
        self.assertEqual(
            cliente.post(reverse("cerrar", args=[self.propia.pk])).status_code,
            403,
        )

    def test_post_logout_sin_csrf_rechazado(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.ana)
        self.assertEqual(cliente.post(reverse("logout")).status_code, 403)


class PruebasPlanCA09(TestCase):
    """TP-CA09-01, TP-CA09-02"""

    @classmethod
    def setUpTestData(cls):
        cls.ana = get_user_model().objects.create_user(username="ana")
        cls.propia = Solicitud.objects.create(
            titulo="Propia", propietario=cls.ana, estado="abierta"
        )

    def test_cierre_idempotente(self):
        self.client.force_login(self.ana)
        self.client.post(reverse("cerrar", args=[self.propia.pk]))
        self.propia.refresh_from_db()
        self.assertEqual(self.propia.estado, Solicitud.Estado.CERRADA)
        self.client.post(reverse("cerrar", args=[self.propia.pk]))
        self.propia.refresh_from_db()
        self.assertEqual(self.propia.estado, Solicitud.Estado.CERRADA)


class PruebasPlanCA10(TestCase):
    """TP-CA10-01"""

    @classmethod
    def setUpTestData(cls):
        cls.ana = get_user_model().objects.create_user(username="ana")
        cls.xss = Solicitud.objects.create(
            titulo="XSS",
            propietario=cls.ana,
            descripcion="<script>alert(1)</script>",
        )

    def test_descripcion_escapada(self):
        self.client.force_login(self.ana)
        r = self.client.get(reverse("detalle", args=[self.xss.pk]))
        self.assertContains(r, "&lt;script&gt;alert(1)&lt;/script&gt;", html=True)


class PruebasPlanCA11(TestCase):
    """TP-CA11-01, TP-CA11-02"""

    @classmethod
    def setUpTestData(cls):
        cls.ana = get_user_model().objects.create_user(username="ana")
        base = timezone.localdate()
        for i in range(11):
            Solicitud.objects.create(
                titulo=f"P{i}",
                propietario=cls.ana,
                fecha=base - timedelta(days=i),
                estado="abierta",
            )

    def test_paginacion_conserva_filtros(self):
        self.client.force_login(self.ana)
        r = self.client.get(reverse("listado"), {"estado": "abierta", "page": "1"})
        self.assertContains(r, "estado=abierta")
        self.assertContains(r, "page=2")

    def test_filtros_sin_duplicar_page_en_base(self):
        self.client.force_login(self.ana)
        r = self.client.get(reverse("listado"), {"estado": "abierta", "page": "2"})
        body = r.content.decode()
        self.assertEqual(body.count('name="page"'), 0)


class PruebasPlanQ(TestCase):
    """TP-Q-01…TP-Q-05 — búsqueda por título"""

    @classmethod
    def setUpTestData(cls):
        cls.ana = get_user_model().objects.create_user(username="ana")
        cls.bruno = get_user_model().objects.create_user(username="bruno")
        cls.alpha = Solicitud.objects.create(
            titulo="Alpha propia", propietario=cls.ana
        )
        cls.beta = Solicitud.objects.create(titulo="Beta propia", propietario=cls.ana)
        cls.alpha_ajena = Solicitud.objects.create(
            titulo="Alpha ajena", propietario=cls.bruno
        )
        base = timezone.localdate()
        for i in range(11):
            Solicitud.objects.create(
                titulo=f"Busqueda {i}",
                propietario=cls.ana,
                fecha=base - timedelta(days=i),
            )

    def test_form_sin_q_es_valido(self):
        form = FiltroSolicitudForm({})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data.get("q", ""), "")

    def test_q_con_strip(self):
        form = FiltroSolicitudForm({"q": "  Alpha  "})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["q"], "Alpha")

    def test_q_maximo_80_caracteres(self):
        form = FiltroSolicitudForm({"q": "x" * 81})
        self.assertFalse(form.is_valid())

    def test_listado_filtra_titulo_icontains_solo_propias(self):
        self.client.force_login(self.ana)
        r = self.client.get(reverse("listado"), {"q": "alpha"})
        contenido = r.content.decode()
        self.assertIn("Alpha propia", contenido)
        self.assertNotIn("Alpha ajena", contenido)
        self.assertNotIn("Beta propia", contenido)

    def test_paginacion_conserva_q(self):
        self.client.force_login(self.ana)
        r = self.client.get(reverse("listado"), {"q": "Busqueda", "page": "1"})
        self.assertContains(r, "q=Busqueda")
        self.assertContains(r, "page=2")


class PruebasInicio(TestCase):
    def test_anonimo_redirige_a_login(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn("/accounts/login/", respuesta.url)

    def test_autenticado_ve_nombre_y_enlace_al_listado(self):
        from django.conf import settings

        bruno = get_user_model().objects.create_user(username="bruno")
        self.client.force_login(bruno)
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "bruno")
        self.assertContains(respuesta, reverse("listado"))
        self.assertEqual(settings.LOGIN_REDIRECT_URL, "inicio")


class PruebasSugerencias(TestCase):
    """Sugerencias de título: solo propias, tope 8, q vacío y recorte a 80."""

    @classmethod
    def setUpTestData(cls):
        cls.ana = get_user_model().objects.create_user(username="ana")
        cls.bruno = get_user_model().objects.create_user(username="bruno")
        cls.propia = Solicitud.objects.create(titulo="Solicitud propia", propietario=cls.ana)
        cls.ajena = Solicitud.objects.create(titulo="Solicitud ajena", propietario=cls.bruno)
        for i in range(9):
            Solicitud.objects.create(titulo=f"Lote {i}", propietario=cls.ana)
        cls.larga = Solicitud.objects.create(titulo="L" * 80, propietario=cls.ana)

    def test_anonimo_redirige_a_login(self):
        respuesta = self.client.get(reverse("sugerencias"), {"q": "Solicitud"})
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn("/accounts/login/", respuesta.url)

    def test_coincidencia_propia_excluye_ajena(self):
        self.client.force_login(self.ana)
        datos = self.client.get(reverse("sugerencias"), {"q": "Solicitud"}).json()
        titulos = [item["titulo"] for item in datos]
        self.assertIn("Solicitud propia", titulos)
        self.assertNotIn("Solicitud ajena", titulos)
        self.assertEqual(
            set(datos[0].keys()),
            {"pk", "titulo", "fecha", "estado"},
        )

    def test_q_vacio_devuelve_lista_vacia(self):
        self.client.force_login(self.ana)
        self.assertEqual(self.client.get(reverse("sugerencias")).json(), [])
        self.assertEqual(self.client.get(reverse("sugerencias"), {"q": "   "}).json(), [])

    def test_maximo_ocho(self):
        self.client.force_login(self.ana)
        datos = self.client.get(reverse("sugerencias"), {"q": "Lote"}).json()
        self.assertEqual(len(datos), 8)

    def test_q_sobre_80_se_recorta(self):
        self.client.force_login(self.ana)
        datos = self.client.get(reverse("sugerencias"), {"q": "L" * 81}).json()
        self.assertTrue(any(item["titulo"] == "L" * 80 for item in datos))


class PruebasPlanCA12(TestCase):
    """TP-CA12-01 — import settings sin variable"""

    def test_secret_key_requerido_en_entorno(self):
        proyecto = Path(__file__).resolve().parents[1]
        env = os.environ.copy()
        env.pop("DJANGO_SECRET_KEY", None)
        env["DJANGO_SETTINGS_MODULE"] = "config.settings"
        resultado = subprocess.run(
            [
                sys.executable,
                "-c",
                "import django; django.setup()",
            ],
            cwd=proyecto,
            env=env,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn("ImproperlyConfigured", resultado.stderr + resultado.stdout)