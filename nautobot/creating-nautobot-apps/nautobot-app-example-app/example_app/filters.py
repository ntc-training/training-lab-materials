"""Filtering for example_app."""

from nautobot.apps.filters import NameSearchFilterSet, NautobotFilterSet

from example_app import models


class ExampleAppExampleModelFilterSet(NameSearchFilterSet, NautobotFilterSet):  # pylint: disable=too-many-ancestors
    """Filter for ExampleAppExampleModel."""

    class Meta:
        """Meta attributes for filter."""

        model = models.ExampleAppExampleModel

        # add any fields from the model that you would like to filter your searches by using those
        fields = "__all__"
