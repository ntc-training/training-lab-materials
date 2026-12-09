"""Django API urlpatterns declaration for example_app app."""

from nautobot.apps.api import OrderedDefaultRouter

from example_app.api import views

router = OrderedDefaultRouter()
# add the name of your api endpoint, usually hyphenated model name in plural, e.g. "my-model-classes"
router.register("example-app-example-models", views.ExampleAppExampleModelViewSet)

app_name = "example_app-api"
urlpatterns = router.urls
