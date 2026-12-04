"""Print a Markdown report of the devices in one site, from one GraphQL query with variables.

Why it exists: Demo 6 and Lab 10. Test the query in GraphiQL, then run it from Python with
variables. In 3.2 a related object that the user cannot view comes back null, so the template accepts a null.

Usage (in the codespace terminal):
    export NAUTOBOT_URL=http://localhost:8080 NAUTOBOT_TOKEN=<your API token>
    python3 report.py DEN01 > den01.md
"""

import os
import sys

import jinja2
import pynautobot

QUERY = """
query ($location: [String]) {
  devices(location: $location) {
    name
    role { name }
    platform { name }
    rack { name }
    position
  }
}
"""

TEMPLATE = """# Devices in {{ site }}

| Device | Role | Platform | Rack | Position |
|---|---|---|---|---|
{% for d in devices -%}
| {{ d.name }} | {{ d.role.name if d.role else "-" }} | {{ d.platform.name if d.platform else "-" }} | {{ d.rack.name if d.rack else "-" }} | {{ d.position or "-" }} |
{% endfor %}
{{ devices | length }} devices.
"""


def main(site):
    nb = pynautobot.api(os.environ.get("NAUTOBOT_URL", "http://localhost:8080"), token=os.environ["NAUTOBOT_TOKEN"])
    reply = nb.graphql.query(query=QUERY, variables={"location": [site]}).json
    if reply.get("errors"):
        sys.exit(f"GraphQL errors: {reply['errors']}")
    print(jinja2.Template(TEMPLATE).render(site=site, devices=reply["data"]["devices"]))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "DEN01")
