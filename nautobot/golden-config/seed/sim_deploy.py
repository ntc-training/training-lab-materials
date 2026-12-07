# Simulated deploy for the Golden Config lab (D3: the lab codespace has no devices).
# Why it exists: learners cannot run Deploy Selected, because no device answers. This script does what a deploy
# would do to the device, but to the device's backup file: it applies the commands of each Approved config plan,
# pushes the file to the course Git server and sets the plan to Completed. The learner then runs the Compliance
# Job again and sees the feature turn green. The lab text calls it a simulation.
# Runs inside the nautobot container through sim-deploy.sh (nbshell). Prints one line per plan and a last line
# "simulated: N of M". Exits 0 only when every Approved plan (at least one) was applied; sim-deploy.sh checks that.
# A plan becomes Completed only after its backup file is pushed, so a failed push leaves it Approved for a re-run.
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

IDENT = ["-c", "user.name=Simulated deploy", "-c", "user.email=sim@lab"]


def git(*args, cwd=None):
    """Run git; on failure print git's own message and return None."""
    try:
        return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as err:
        print(f"ERROR git {args[0]}: {(err.stderr or err.stdout).strip()}")
        return None


approved = list(
    ConfigPlan.objects.filter(status__name="Approved").select_related("device__platform").order_by("created")
)
if not approved:
    print("ERROR: no config plan has the status Approved. Approve a plan in Golden Config > Config Plans first.")
completed = Status.objects.get(name="Completed")
settings_map = get_device_to_settings_map(queryset=Device.objects.filter(config_plan__in=approved).distinct())
done = 0
with tempfile.TemporaryDirectory() as work:
    repos = {}  # (remote URL, branch) -> {"dir": local clone or None, "plans": plans applied to it}
    for plan in approved:
        device = plan.device
        setting = settings_map.get(device.id)
        if setting is None or setting.backup_repository is None:
            print(f"SKIP {device.name}: no Golden Config setting with a backup repository")
            continue
        backup = setting.backup_repository
        key = (backup.remote_url, backup.branch or "")
        if key not in repos:
            target = os.path.join(work, str(len(repos)))
            branch = ["-b", backup.branch] if backup.branch else []
            # Only the latest commit is needed; a push from a shallow clone works (tested on the course Git server).
            cloned = git("clone", "-q", "--depth", "1", "--single-branch", *branch, backup.remote_url, target)
            repos[key] = {"dir": target if cloned else None, "plans": []}
        repo = repos[key]["dir"]
        if repo is None:
            print(f"SKIP {device.name}: could not clone {backup.remote_url}")
            continue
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
        repos[key]["plans"].append(plan)
    for (url, branch), repo in repos.items():
        if not repo["plans"]:
            continue
        changed = git("status", "--porcelain", cwd=repo["dir"])
        if changed is None:
            continue
        if changed.stdout.strip():
            if not git(*IDENT, "commit", "-qam", "Simulated deploy of approved config plans", cwd=repo["dir"]):
                continue
            if not git("push", "-q", "origin", f"HEAD:{branch}" if branch else "HEAD", cwd=repo["dir"]):
                print(f"ERROR: nothing was pushed to {url}. The plans for it stay Approved; run the script again.")
                continue
            print(f"PUSHED {url}")
        for plan in repo["plans"]:
            plan.status = completed
            plan.validated_save()
            done += 1
            print(f"APPLIED {plan.device.name} ({plan.plan_type} plan): {plan.config_set.strip()}")
print(f"simulated: {done} of {len(approved)}")
raise SystemExit(0 if approved and done == len(approved) else 1)
