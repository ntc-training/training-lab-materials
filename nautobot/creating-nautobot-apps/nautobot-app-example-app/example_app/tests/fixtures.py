"""Create fixtures for tests."""

from example_app.models import ExampleAppExampleModel


def create_exampleappexamplemodel():
    """Fixture to create necessary number of ExampleAppExampleModel for tests."""
    ExampleAppExampleModel.objects.create(name="Test One")
    ExampleAppExampleModel.objects.create(name="Test Two")
    ExampleAppExampleModel.objects.create(name="Test Three")
