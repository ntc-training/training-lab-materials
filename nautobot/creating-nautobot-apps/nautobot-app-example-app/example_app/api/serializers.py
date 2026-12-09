"""API serializers for example_app."""

from nautobot.apps.api import NautobotModelSerializer, TaggedModelSerializerMixin

from example_app import models


class ExampleAppExampleModelSerializer(NautobotModelSerializer, TaggedModelSerializerMixin):  # pylint: disable=too-many-ancestors
    """ExampleAppExampleModel Serializer."""

    class Meta:
        """Meta attributes."""

        model = models.ExampleAppExampleModel
        fields = "__all__"

        # Option for disabling write for certain fields:
        # read_only_fields = []
