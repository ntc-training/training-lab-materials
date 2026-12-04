"""Forms for example_app."""

from django import forms
from nautobot.apps.constants import CHARFIELD_MAX_LENGTH
from nautobot.apps.forms import NautobotBulkEditForm, NautobotFilterForm, NautobotModelForm, TagsBulkEditFormMixin

from example_app import models


class ExampleAppExampleModelForm(NautobotModelForm):  # pylint: disable=too-many-ancestors
    """ExampleAppExampleModel creation/edit form."""

    class Meta:
        """Meta attributes."""

        model = models.ExampleAppExampleModel
        fields = "__all__"


class ExampleAppExampleModelBulkEditForm(TagsBulkEditFormMixin, NautobotBulkEditForm):  # pylint: disable=too-many-ancestors
    """ExampleAppExampleModel bulk edit form."""

    pk = forms.ModelMultipleChoiceField(queryset=models.ExampleAppExampleModel.objects.all(), widget=forms.MultipleHiddenInput)
    description = forms.CharField(required=False, max_length=CHARFIELD_MAX_LENGTH)

    class Meta:
        """Meta attributes."""

        nullable_fields = [
            "description",
        ]


class ExampleAppExampleModelFilterForm(NautobotFilterForm):  # pylint: disable=too-many-ancestors
    """Filter form to filter searches."""

    model = models.ExampleAppExampleModel
    field_order = ["q", "name"]

    q = forms.CharField(
        required=False,
        label="Search",
        help_text="Search within Name.",
    )
    name = forms.CharField(required=False, label="Name")
