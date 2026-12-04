# Golden Config lab

This folder is the lab environment for the Network to Code Golden Config course: Nautobot 3.2.9, the course Git
server and five lab devices (backup files only). Lab 01 of the course gives every step with pictures.

## Open the lab environment

1. On this repository, select **Code > Codespaces**.
2. Select **...** > **New with options**.
3. For **Dev container configuration**, select **Golden Config**.
4. Select **Create codespace**.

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

1. When you finish, stop the codespace: **Code > Codespaces > ... > Stop codespace**. GitHub also stops it after
   30 minutes with no activity.
2. To continue, open the same codespace again and run `docker compose up -d --wait`.

**Do not delete your codespace until you finish the course.** Your lab data is in it. GitHub deletes a codespace
that stays stopped for 30 days, and your lab data is then lost. See
[automatic deletion](https://docs.github.com/en/codespaces/setting-your-user-preferences/configuring-automatic-deletion-of-your-codespaces)
and the [timeout period](https://docs.github.com/en/codespaces/setting-your-user-preferences/setting-your-timeout-period-for-github-codespaces).
