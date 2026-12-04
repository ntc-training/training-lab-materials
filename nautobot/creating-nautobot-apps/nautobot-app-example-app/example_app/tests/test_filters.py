"""Test ExampleAppExampleModel Filter."""

from nautobot.apps.testing import FilterTestCases

from example_app import filters, models
from example_app.tests import fixtures


class ExampleAppExampleModelFilterTestCase(FilterTestCases.FilterTestCase):  # pylint: disable=too-many-ancestors
    """ExampleAppExampleModel Filter Test Case."""

    queryset = models.ExampleAppExampleModel.objects.all()
    filterset = filters.ExampleAppExampleModelFilterSet
    generic_filter_tests = (
        ("id",),
        ("created",),
        ("last_updated",),
        ("name",),
    )

    @classmethod
    def setUpTestData(cls):
        """Setup test data for ExampleAppExampleModel Model."""
        fixtures.create_exampleappexamplemodel()

    def test_q_search_name(self):
        """Test using Q search with name of ExampleAppExampleModel."""
        params = {"q": "Test One"}
        self.assertEqual(self.filterset(params, self.queryset).qs.count(), 1)

    def test_q_invalid(self):
        """Test using invalid Q search for ExampleAppExampleModel."""
        params = {"q": "test-five"}
        self.assertEqual(self.filterset(params, self.queryset).qs.count(), 0)
