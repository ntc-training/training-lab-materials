"""Seed the learner start state for the Golden Config labs: 5 devices at NYC01, platforms with no network driver.

Why it exists: the source pods shipped this data before Lab 01. Device names come from the Lab 03 Step 7-1 picture.
Role and device type names are not in the source; they are placeholders. Safe to run again.
Run: ./seed.sh (the lab kit mounts this folder at /opt/nautobot/seed).
"""

from django.contrib.contenttypes.models import ContentType

from nautobot.dcim.models import Device, DeviceType, Location, LocationType, Manufacturer, Platform
from nautobot.extras.models import Role, Status

active = Status.objects.get(name="Active")
device_ct = ContentType.objects.get_for_model(Device)

region, _ = LocationType.objects.get_or_create(name="Region", defaults={"nestable": True})
site, _ = LocationType.objects.get_or_create(name="Site", defaults={"parent": region})
site.content_types.add(device_ct)

us, _ = Location.objects.get_or_create(name="United States", location_type=region, defaults={"status": active})
ny, _ = Location.objects.get_or_create(name="New York", location_type=region, parent=us, defaults={"status": active})
nyc01, _ = Location.objects.get_or_create(name="NYC01", location_type=site, parent=ny, defaults={"status": active})

role, _ = Role.objects.get_or_create(name="network")
role.content_types.add(device_ct)

DEVICES = {
    "Cisco": ("Cisco IOS", "CSR1000v", ["csr1", "csr2", "csr3"]),
    "Arista": ("Arista EOS", "vEOS", ["eos-leaf1", "eos-leaf2"]),
}
for maker, (platform_name, model, names) in DEVICES.items():
    manufacturer, _ = Manufacturer.objects.get_or_create(name=maker)
    platform, _ = Platform.objects.get_or_create(name=platform_name, defaults={"manufacturer": manufacturer})
    device_type, _ = DeviceType.objects.get_or_create(model=model, manufacturer=manufacturer)
    for name in names:
        Device.objects.get_or_create(
            name=name,
            defaults={
                "location": nyc01,
                "role": role,
                "device_type": device_type,
                "platform": platform,
                "status": active,
            },
        )

print("devices:", sorted(Device.objects.values_list("name", flat=True)))
print("platform drivers:", list(Platform.objects.values_list("name", "network_driver")))
