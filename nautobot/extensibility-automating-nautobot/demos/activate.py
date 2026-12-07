"""Demo 4: a Job that changes data, with a dry run. Goes in the jobs repository as jobs/activate.py.

Why it exists: Demo 4 shows a dry run first, then the real run. It makes the Planned devices of one Location
Active with validated_save(), so the data validation rules apply.
"""
from nautobot.apps.jobs import DryRunVar, Job, ObjectVar, register_jobs
from nautobot.dcim.models import Device, Location
from nautobot.extras.models import Status

class ActivatePlannedDevices(Job):
    location = ObjectVar(model=Location)
    dryrun = DryRunVar()
    def run(self, location, dryrun):
        active = Status.objects.get(name="Active")
        for device in Device.objects.filter(location=location, status__name="Planned"):
            self.logger.info("Planned to Active", extra={"object": device})
            if not dryrun:
                device.status = active
                device.validated_save()


register_jobs(ActivatePlannedDevices)
