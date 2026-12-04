"""Data-quality Jobs for the Lab Jobs repository (Demos 4 and 5, Labs 6 and 7).

Why it exists: Demo 4 turns an nbshell test into a Job, ships it from Git, and adds a Job hook that runs the same
check when a device changes. The file goes in the repository as jobs/data_quality.py.
"""

from nautobot.apps.jobs import Job, JobHookReceiver, ObjectVar, register_jobs
from nautobot.dcim.models import Location

name = "Data Quality"


class LocationNameCheck(Job):
    """Report Locations whose name is not upper case."""

    location = ObjectVar(model=Location, required=False)

    class Meta:
        name = "Location name check"

    def run(self, location=None):
        locations = [location] if location else Location.objects.all()
        for loc in locations:
            if loc.name != loc.name.upper():
                self.logger.warning("Name is not upper case", extra={"object": loc})


class DeviceLocationNameCheck(JobHookReceiver):
    """When a device changes, check the name of its Location."""

    class Meta:
        name = "Device location name check"

    def receive_job_hook(self, change, action, changed_object):
        if changed_object is None:  # the device was deleted
            self.logger.info("The device was deleted: nothing to check")
            return
        loc = changed_object.location
        if loc is None:
            self.logger.warning("The device has no Location", extra={"object": changed_object})
            return
        if loc.name != loc.name.upper():
            self.logger.warning("Location name is not upper case", extra={"object": loc})
        else:
            self.logger.info("Location name is upper case", extra={"object": loc})


register_jobs(LocationNameCheck, DeviceLocationNameCheck)
