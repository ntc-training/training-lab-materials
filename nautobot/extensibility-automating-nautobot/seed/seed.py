# Loads the course start data: the Nautobot Fundamentals stadium data, as Fundamentals Labs 04-07 and 12 leave it.
# Why it exists: the course labs extend the Fundamentals labs, so a new codespace starts with that data
# instead of an empty Nautobot. The CSV files are the Fundamentals lab files; the REST API imports them with the same
# CSV import that the learner uses in the UI. The objects that the Fundamentals labs make by hand are made here.
# Not loaded: the Lab 06 primary IP and VLAN edits, the Lab 07 termination and cable at HOU01, and the Lab 08-11 objects (validation rules, custom fields,
# dynamic groups, saved query, tokens). No course lab uses them.
# Run it with ./seed.sh, never by hand twice: it stops when the data exists.
import time
import urllib.request

from django.contrib.contenttypes.models import ContentType
import requests
import yaml

from nautobot.circuits.models import Circuit, CircuitType, Provider
from nautobot.dcim.models import (
    ConsolePortTemplate, Device, DeviceType, InterfaceTemplate, Location, LocationType, Manufacturer, Platform, Rack,
)
from nautobot.extras.models import Role, Status
from nautobot.tenancy.models import Tenant
from nautobot.users.models import Token

TENANT = "Nautobot Football Stadiums"
CSV_DIR = "/opt/nautobot/csv"
API = "http://localhost:8080/api"
LIBRARY = "https://raw.githubusercontent.com/nautobot/devicetype-library/f626aeb1d9a9a8ffb89c813802d95e5737925a17/device-types"
DEVICE_TYPES = {  # library file: the model name that 07_devices.csv uses (Fundamentals Lab 05 Step 1-6)
    "Arista/DCS-7280CR2-60-F": "DCS-7280CR2-60",
    "Arista/DCS-7150S-24-CL-F": "DCS-7150S-24",
    "Cisco/WS-C6509-E": "Catalyst 6509-E",
    "Cisco/ASR1001-X": "ASR1001-X",
}
started = time.time()


def ct(label):
    app_label, model = label.split(".")
    return ContentType.objects.get(app_label=app_label, model=model)


def import_csv(endpoint, filename):
    """Imports one Fundamentals CSV file through the REST API. Stops on any error, so no partial seed looks done."""
    with open(f"{CSV_DIR}/{filename}", "rb") as f:
        data = f.read()
    r = requests.post(f"{API}/{endpoint}/", data=data, timeout=300, headers={
        "Authorization": f"Token {TOKEN.key}", "Content-Type": "text/csv", "Accept": "application/json"})
    if r.status_code != 201:
        raise SystemExit(f"FAILED {filename}: HTTP {r.status_code} {r.text[:600]}")
    rows = data.decode().strip().count("\n")
    made = len(r.json()) if isinstance(r.json(), list) else 1
    if made != rows:
        raise SystemExit(f"FAILED {filename}: {rows} rows, {made} objects")
    print(f"{filename}: {made} objects")


if Rack.objects.filter(name="hou01-103").exists():  # the last object the seed makes
    print("The start data exists already. Nothing to do.")
    raise SystemExit(0)
if Tenant.objects.filter(name=TENANT).exists():
    raise SystemExit("A seed run stopped before its end. Run: docker compose down -v, docker compose up -d --wait, "
                     "then ./seed.sh again.")

active, planned = Status.objects.get(name="Active"), Status.objects.get(name="Planned")
TOKEN = Token.objects.filter(user__is_superuser=True).first()
if TOKEN is None:
    raise SystemExit("No API token for the admin user. Check NAUTOBOT_SUPERUSER_API_TOKEN in .env.")
# Download the device types before the first write, so a network error cannot leave a partial seed.
SPECS = {}
for path in DEVICE_TYPES:
    with urllib.request.urlopen(f"{LIBRARY}/{path}.yaml", timeout=60) as resp:  # noqa: S310 - fixed https URL
        SPECS[path] = yaml.safe_load(resp.read())

# Lab 04: location types, tenant, locations, racks. Lab 07 Step 4-1 adds circuit terminations to Site.
region = LocationType.objects.create(name="Region")
site = LocationType.objects.create(name="Site", parent=region)
site.content_types.set([ct(x) for x in ("dcim.device", "dcim.rack", "ipam.prefix", "ipam.vlan")]
                       + [ct("circuits.circuittermination")])
building = LocationType.objects.create(name="Building", parent=site)
building.content_types.set([ct("dcim.device"), ct("dcim.rack")])
floor = LocationType.objects.create(name="Floor", parent=building)
floor.content_types.set([ct("dcim.device"), ct("dcim.rack")])
tenant = Tenant.objects.create(name=TENANT)
import_csv("dcim/locations", "01_locations-region.csv")
import_csv("dcim/locations", "02_locations-site.csv")
hou = Location(location_type=site, parent=Location.objects.get(name="United States"), name="HOU01", status=active,
               facility="Houston Stadium", tenant=tenant)
hou.validated_save()
bldg = Location(location_type=building, parent=hou, name="Building A", status=active, tenant=tenant)
bldg.validated_save()
Location(location_type=floor, parent=bldg, name="Floor 1", status=active, tenant=tenant).validated_save()
import_csv("dcim/racks", "03_racks.csv")
Rack(location=hou, name="hou01-101", status=planned, tenant=tenant, type="4-post-frame", width=19, u_height=48).validated_save()

# Lab 05: device types from the devicetype-library (the Welcome Wizard source), roles, platforms, devices.
import_csv("dcim/manufacturers", "04_manufacturers.csv")
for path, model in DEVICE_TYPES.items():
    spec = SPECS[path]
    dt = DeviceType(manufacturer=Manufacturer.objects.get(name=spec["manufacturer"]), model=model,
                    part_number=spec.get("part_number", ""), u_height=spec.get("u_height", 1),
                    is_full_depth=spec.get("is_full_depth", True))
    dt.validated_save()
    for i in spec.get("interfaces", []):
        InterfaceTemplate.objects.create(device_type=dt, name=i["name"], type=i["type"], mgmt_only=i.get("mgmt_only", False))
    for c in spec.get("console-ports", []):
        ConsolePortTemplate.objects.create(device_type=dt, name=c["name"], type=c.get("type", ""))
c6509 = DeviceType.objects.get(model="Catalyst 6509-E")
for n in range(1, 5):  # Lab 05 Step 4-2
    InterfaceTemplate.objects.create(device_type=c6509, name=f"GigabitEthernet1/{n}", type="1000base-t")
import_csv("dcim/platforms", "05_platforms.csv")
import_csv("extras/roles", "06_device_roles.csv")
import_csv("dcim/devices", "07_devices.csv")
rack = Rack.objects.get(name="hou01-101")
for name, role, dtype, position, platform in [
    ("hou01-dist-01", "distribution", "Catalyst 6509-E", None, None),
    ("hou01-edge-01", "edge", "DCS-7280CR2-60", 40, "Arista EOS"),
    ("hou01-leaf-01", "leaf", "DCS-7150S-24", 44, "Arista EOS"),
]:
    d = Device(name=name, role=Role.objects.get(name=role), device_type=DeviceType.objects.get(model=dtype),
               status=active, location=hou, rack=rack, position=position, face="front" if position else "",
               tenant=tenant)
    if platform:
        d.platform = Platform.objects.get(name=platform)
    d.validated_save()

# Lab 06: IPAM. Lab 07: circuits.
for endpoint, filename in [
    ("extras/roles", "08_ipam_roles.csv"), ("ipam/vlans", "09_VLANs.csv"), ("ipam/prefixes", "10_prefixes.csv"),
    ("ipam/ip-addresses", "11_ip_addresses.csv"), ("ipam/ip-address-to-interface", "12_ip_address_assignments.csv"),
    ("ipam/prefixes", "16_hou01_prefixes.csv"), ("ipam/ip-addresses", "17_hou01_ip_addresses.csv"),
    ("ipam/ip-address-to-interface", "18_hou01_ip_address_assignments.csv"),
    ("circuits/providers", "13_circuit_providers.csv"), ("circuits/circuit-types", "14_circuit_types.csv"),
]:
    import_csv(endpoint, filename)
# Lab 07 makes SampleCo, the type Internet transit and one circuit by hand; 15_circuits.csv uses that type.
sampleco = Provider(name="SampleCo", asn=12345)
sampleco.validated_save()
transit = CircuitType(name="Internet transit")
transit.validated_save()
import_csv("circuits/circuits", "15_circuits.csv")
Circuit(provider=sampleco, cid="sampleco-123456789", circuit_type=transit, status=active, tenant=tenant).validated_save()

# Fundamentals Lab 12: HOU01 and the AUS01 racks are Planned, and the rack hou01-103 exists.
hou.status = planned
hou.validated_save()
for r in Rack.objects.filter(location__name="AUS01"):
    r.status = planned
    r.validated_save()
Rack(location=hou, name="hou01-103", status=planned, tenant=tenant).validated_save()

print(f"Start data loaded in {time.time() - started:.0f} s: {Location.objects.count()} locations, "
      f"{Rack.objects.count()} racks, {Device.objects.count()} devices, {DeviceType.objects.count()} device types.")
