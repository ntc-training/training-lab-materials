"""Menu items."""

from nautobot.apps.ui import NavMenuAddButton, NavMenuGroup, NavMenuItem, NavMenuTab

items = (
    NavMenuItem(
        link="plugins:example_app:exampleappexamplemodel_list",
        name="Example App",
        permissions=["example_app.view_exampleappexamplemodel"],
        buttons=(
            NavMenuAddButton(
                link="plugins:example_app:exampleappexamplemodel_add",
                permissions=["example_app.add_exampleappexamplemodel"],
            ),
        ),
    ),
)

menu_items = (
    NavMenuTab(
        name="Apps",
        groups=(NavMenuGroup(name="Example App", items=tuple(items)),),
    ),
)
