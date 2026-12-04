"""Unit tests for views."""

from nautobot.apps.testing import ViewTestCases

from example_app import models
from example_app.tests import fixtures


class ExampleAppExampleModelViewTest(ViewTestCases.PrimaryObjectViewTestCase):
    # pylint: disable=too-many-ancestors
    """Test the ExampleAppExampleModel views."""

    model = models.ExampleAppExampleModel
    bulk_edit_data = {"description": "Bulk edit views"}
    form_data = {
        "name": "Test 1",
        "description": "Initial model",
    }

    update_data = {
        "name": "Test 2",
        "description": "Updated model",
    }

    @classmethod
    def setUpTestData(cls):
        fixtures.create_exampleappexamplemodel()
