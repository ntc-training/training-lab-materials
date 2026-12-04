# Simulated deploy for the Golden Config lab (D3: the lab codespace has no devices).
# Why it exists: learners cannot run Deploy Selected, because no device answers. This script does what a deploy
# would do to the device, but to the device's backup file: it applies the commands of each Approved config plan,
# pushes the file to the course Git server and sets the plan to Completed. The learner then runs the Compliance
# Job again and sees the feature turn green. The lab text calls it a simulation.
# Runs inside the nautobot container through sim-deploy.sh (nbshell). Prints one line per plan and a last line
# "simulated: N" so the wrapper can check that it finished.
import os
import subprocess
import tempfile

from hier_config import get_hconfig
from hier_config.models import Platform as HierPlatform
from nautobot.core.utils.data import render_jinja2
from nautobot.dcim.models import Device
from nautobot.extras.models import Status
from nautobot_golden_config.models import ConfigPlan
from nautobot_golden_config.utilities.helper import get_device_to_settings_map

approved = ConfigPlan.objects.filter(status__name="Approved").select_related("device__platform").order_by("created")
if not approved.exists():
    print("ERROR: no config plan has the status Approved. Approve a plan in Golden Config > Config Plans first.")
    print("simulated: 0")
else:
    completed = Status.objects.get(name="Completed")
    settings_map = get_device_to_settings_map(queryset=Device.objects.filter(config_plan__in=approved).distinct())
    work = tempfile.mkdtemp()
    clones = {}  # remote URL -> local clone, one clone per backup repository
    done = 0
    for plan in approved:
        device = plan.device
        setting = settings_map.get(device.id)
        if setting is None or setting.backup_repository is None:
            print(f"SKIP {device.name}: no Golden Config setting with a backup repository")
            continue
        url = setting.backup_repository.remote_url
        if url not in clones:
            clones[url] = os.path.join(work, str(len(clones)))
            subprocess.run(["git", "clone", "-q", url, clones[url]], check=True)
        repo = clones[url]
        path = os.path.join(repo, render_jinja2(setting.backup_path_template, {"obj": device}))
        if not os.path.exists(path):
            print(f"SKIP {device.name}: no backup file {os.path.relpath(path, repo)}. Run the backup first.")
            continue
        driver = (device.platform.network_driver or "").upper() if device.platform else ""
        platform = getattr(HierPlatform, driver, HierPlatform.GENERIC)
        with open(path, encoding="utf-8") as handle:
            running = get_hconfig(platform, handle.read())
        future = running.future(get_hconfig(platform, plan.config_set))
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(future.dump_simple()) + "\n")
        plan.status = completed
        plan.validated_save()
        done += 1
        print(f"APPLIED {device.name} ({plan.plan_type} plan): {plan.config_set.strip()}")
    for url, repo in clones.items():
        git = lambda *args: subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True)
        if git("status", "--porcelain").stdout.strip():
            git("-c", "user.name=Simulated deploy", "-c", "user.email=sim@lab", "commit", "-qam",
                "Simulated deploy of approved config plans")
            git("push", "-q", "origin", "HEAD")
            print(f"PUSHED {url}")
    print(f"simulated: {done}")
