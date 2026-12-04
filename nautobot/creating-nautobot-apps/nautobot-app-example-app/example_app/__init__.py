"""App declaration for example_app."""

# Metadata is inherited from Nautobot. If not including Nautobot in the environment, this should be added
from importlib import metadata

from nautobot.apps import NautobotAppConfig

__version__ = metadata.version(__name__)


class ExampleAppConfig(NautobotAppConfig):
    """App configuration for the example_app app."""

    name = "example_app"
    verbose_name = "Example App"
    version = __version__
    author = "Network to Code, LLC"
    description = "Example App."
    base_url = "example-app"
    required_settings = []
    default_settings = {}
    docs_view_name = "plugins:example_app:docs"
    searchable_models = ["exampleappexamplemodel"]


config = ExampleAppConfig  # pylint:disable=invalid-name
