"""API views for example_app."""

from nautobot.apps.api import NautobotModelViewSet

from example_app import filters, models
from example_app.api import serializers


class ExampleAppExampleModelViewSet(NautobotModelViewSet):  # pylint: disable=too-many-ancestors
    """ExampleAppExampleModel viewset."""

    queryset = models.ExampleAppExampleModel.objects.all()
    serializer_class = serializers.ExampleAppExampleModelSerializer
    filterset_class = filters.ExampleAppExampleModelFilterSet

    # Option for modifying the default HTTP methods:
    # http_method_names = ["get", "post", "put", "patch", "delete", "head", "options", "trace"]
