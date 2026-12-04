| Device | Role | Platform | Location |
|---|---|---|---|
{% for device in queryset -%}
| {{ device.name }} | {{ device.role }} | {{ device.platform or "-" }} | {{ device.location }} |
{% endfor %}
