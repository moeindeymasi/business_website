from uuid import uuid4


class CorrelationIdMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        request.correlation_id = str(uuid4())

        response = self.get_response(request)

        response["X-Correlation-ID"] = request.correlation_id

        return response
