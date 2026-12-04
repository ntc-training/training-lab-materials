from nautobot.apps.jobs import DryRunVar, Job, ObjectVar, register_jobs
from nautobot.dcim.models import Device, Location

name = "Stadium Data Quality"


class DeviceNameCheck(Job):
    """Find device names that are not lower case, and fix them."""

    location = ObjectVar(model=Location, required=False)
    dryrun = DryRunVar()

    class Meta:
        name = "Device name check"

    def run(self, location=None, dryrun=False):
        devices = Device.objects.all()
        if location:
            devices = devices.filter(location=location)
        bad = [device for device in devices if device.name != device.name.lower()]
        print(f"Checked {devices.count()} devices: {len(bad)} names to fix")
        for device in bad:
            new_name = device.name.lower()
            if dryrun:
                self.logger.info("Dry run: would rename to %s", new_name, extra={"object": device})
            else:
                device.name = new_name
                device.validated_save()
                self.logger.info("Renamed to %s", new_name, extra={"object": device})


register_jobs(DeviceNameCheck)
