# Golden Config lab

This folder is the lab environment for the Network to Code Golden Config course: Nautobot 3.2.9, the course Git
server and five lab devices (backup files only). Lab 01 of the course gives every step with pictures.

![The lab environment: your browser, your codespace, the six containers and the course Git server](diagrams/lab-topology.png)

Everything runs in your own codespace. Golden Config keeps its backups, intended configurations and templates in
the course Git server. The diagram is also in `diagrams/lab-topology.drawio`, which you can open in
[draw.io](https://app.diagrams.net/).

## Create or open your codespace

1. Open the course link: [Golden Config codespace](https://codespaces.new/ntc-training/training-lab-materials?quickstart=1&devcontainer_path=.devcontainer%2Fgolden-config%2Fdevcontainer.json).
2. The first time, select **Create new codespace**. After that, select **Resume this codespace**.

Do not select a green **Create codespace on main** or **New codespace** button. It creates a codespace with no lab files.

The terminal opens in this folder.

## Start Nautobot

```bash
./setup.sh                    # once: your passwords (.env) and nautobot_config.py
docker compose up -d --wait   # Nautobot, worker, beat, PostgreSQL, Redis and the course Git server
./seed.sh                     # once: location NYC01 and the five lab devices
```

Open Nautobot from the **Ports** tab, port 8080. Your admin password:

```bash
grep SUPERUSER_PASSWORD .env | cut -d= -f2
```

## Simulated deploy (Lab 06)

Your codespace has no devices, so **Deploy Selected** cannot reach one. After you approve a config plan, run:

```bash
./sim-deploy.sh
```

The script applies the commands of each Approved plan to the device's backup file and sets the plan to Completed.
Then run the Perform Configuration Compliance Job again. This is a simulation: a real deploy sends the commands to the
device.

## Stop and continue

1. When you finish, stop the codespace: open https://github.com/codespaces, select **...** on your codespace, then
   **Stop codespace**. GitHub also stops it after 30 minutes with no activity.
2. To continue, open the course link and select **Resume this codespace**. The lab starts again by itself. Run
   `docker compose ps`: all six services show **Up**. If no service shows **Up** (for example, you stopped the lab
   with `docker compose stop`), run `docker compose up -d --wait`.

**Do not delete your codespace until you finish the course.** Your lab data is in it. GitHub deletes a codespace
that stays stopped for 30 days, and your lab data is then lost. See
[automatic deletion](https://docs.github.com/en/codespaces/setting-your-user-preferences/configuring-automatic-deletion-of-your-codespaces)
and the [timeout period](https://docs.github.com/en/codespaces/setting-your-user-preferences/setting-your-timeout-period-for-github-codespaces).
