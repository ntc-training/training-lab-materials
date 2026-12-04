"""Labs 6 and 7: a data-quality Job with a dry run, and a Job hook receiver (course-data, jobs/data_quality.py)."""
from nautobot.apps.jobs import DryRunVar, Job, JobHookReceiver, ObjectVar, register_jobs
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



class DeviceNameHook(JobHookReceiver):
    """When a device is created or updated, check its name."""

    class Meta:
        name = "Device name hook"

    def receive_job_hook(self, change, action, changed_object):
        if changed_object is None:  # the device was deleted
            return
        if changed_object.name != changed_object.name.lower():
            self.logger.warning("Name is not lower case: run Device name check", extra={"object": changed_object})
        else:
            self.logger.info("Name is lower case", extra={"object": changed_object})


register_jobs(DeviceNameCheck, DeviceNameHook)
