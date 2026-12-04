from django.shortcuts import render

class Pagina404InstitucionalMiddleware:
    """
    Con DEBUG=True, Django muestra la 404 técnica (amarilla) ante Http404.
    Este middleware reemplaza respuestas 404 HTML por templates/404.html en local.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.status_code != 404:
            return response
        if request.path.startswith("/static/"):
            return response
        accept = request.headers.get("Accept", "")
        if accept and "text/html" not in accept and "*/*" not in accept:
            return response
        return render(request, "404.html", status=404)