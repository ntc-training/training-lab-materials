"""Test ExampleAppExampleModel."""

from nautobot.apps.testing import ModelTestCases

from example_app import models
from example_app.tests import fixtures


class TestExampleAppExampleModel(ModelTestCases.BaseModelTestCase):
    """Test ExampleAppExampleModel."""

    model = models.ExampleAppExampleModel

    @classmethod
    def setUpTestData(cls):
        """Create test data for ExampleAppExampleModel Model."""
        super().setUpTestData()
        # Create 3 objects for the model test cases.
        fixtures.create_exampleappexamplemodel()

    def test_create_exampleappexamplemodel_only_required(self):
        """Create with only required fields, and validate null description and __str__."""
        exampleappexamplemodel = models.ExampleAppExampleModel.objects.create(name="Development")
        self.assertEqual(exampleappexamplemodel.name, "Development")
        self.assertEqual(exampleappexamplemodel.description, "")
        self.assertEqual(str(exampleappexamplemodel), "Development")

    def test_create_exampleappexamplemodel_all_fields_success(self):
        """Create ExampleAppExampleModel with all fields."""
        exampleappexamplemodel = models.ExampleAppExampleModel.objects.create(name="Development", description="Development Test")
        self.assertEqual(exampleappexamplemodel.name, "Development")
        self.assertEqual(exampleappexamplemodel.description, "Development Test")
