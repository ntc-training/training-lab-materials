# Nautobot Fundamentals: lab environment

This lab environment is for learners of the **Nautobot Fundamentals** course from Network to Code. The step-by-step
lab instructions are in the course. To enroll, see [Network to Code training](https://learning.networktocode.com/).

This folder runs Nautobot in your own GitHub codespace.

![The lab environment: your browser, your codespace, and the five Nautobot containers](diagrams/lab-topology.png)

Everything runs in your own codespace. Your browser opens Nautobot through the private port 8080 address.
The diagram is also in `diagrams/lab-topology.drawio`, which you can open in [draw.io](https://app.diagrams.net/).

## Create or open your codespace

1. Open the course link: [Nautobot Fundamentals codespace](https://codespaces.new/ntc-training/training-lab-materials?quickstart=1&devcontainer_path=.devcontainer/nautobot-fundamentals/devcontainer.json).
2. The first time, select **Create new codespace**. After that, select **Resume this codespace**.
3. The first time, give the codespace the course name: open https://github.com/codespaces, select **...** >
   **Rename** on the new codespace, enter `Nautobot Fundamentals`, then select **Save**.

Do not select a green **Create codespace on main** or **New codespace** button. It creates a codespace with no lab files.

The terminal opens in this folder. The folder `csv` holds the data files for Labs 04-07.

## Start Nautobot

```bash
./setup.sh                    # once: creates .env (your passwords) and nautobot_config.py
docker compose up -d --wait   # starts Nautobot
```

The first start takes about 15 minutes, once. Then open the **Ports** tab and select the address of port 8080
(**Nautobot**). Do not use `localhost` in your browser. The user name is `admin`. To see the password, run
`grep SUPERUSER_PASSWORD .env | cut -d= -f2`.

## Stop and continue

- When you finish, stop your codespace: open https://github.com/codespaces, then select **...** > **Stop codespace**
  on **Nautobot Fundamentals**. A codespace also stops itself after 30 minutes without activity. Your data stays.
- To continue, open the course link and select **Resume this codespace**. Nautobot starts by itself in about 5 minutes.
  If `docker compose ps` shows no service as `Up`, run `docker compose up -d --wait` in this folder.

**Do not delete your codespace until you finish the course.** GitHub deletes a codespace that stays stopped for 30 days. Your lab data is then
lost, and the first start takes the full time again. See
[Configuring automatic deletion of your codespaces](https://docs.github.com/en/codespaces/setting-your-user-preferences/configuring-automatic-deletion-of-your-codespaces).

## Commands

| Command | Does |
|---|---|
| `docker compose stop` | Stops the lab. Your data stays. The lab stays stopped until you start it |
| `docker compose up -d --wait` | Starts the lab, or applies a change to the `Dockerfile` after `docker compose build` |
| `docker compose down -v` | **Deletes** the lab and all its data |

## If something goes wrong

| You see | Do this |
|---|---|
| The codespace build fails | Open the Command Palette (F1) and run **Codespaces: Rebuild Container**. Or delete the codespace, then open the course link and select **Create new codespace** |
| `Permission denied` when you run `./setup.sh` | Run `bash setup.sh` |
| Nautobot shows an error just after the start | Wait one minute, then reload the page |
| The login page shows `CSRF verification failed` | Run `./setup.sh` again, then `docker compose up -d --wait` |
| Nautobot cannot connect to its database after you deleted `.env` | The database keeps the old password. Run `docker compose down -v`, delete `.env`, then run `./setup.sh` |

## What was tested

A 2-core GitHub codespace created from this repository layout, on 2 December 2026: setup, first start, a CSV import
from `csv`, and stop and continue with the data kept. On 4 December 2026: create from the course link, the name
**Nautobot Fundamentals**, and stop, then **Resume this codespace** from the course link.

## Versions

Nautobot 3.2.2 (a course lab upgrades it to 3.2.9) on Python 3.12, PostgreSQL 15 and Redis 7, in a codespace with
Ubuntu 24.04. To change the Nautobot version, change `NAUTOBOT_VERSION` in the `Dockerfile`.

For learning and testing only. Do not use this environment in production. To install Nautobot on your own server,
follow the [Nautobot installation documentation](https://docs.nautobot.com/projects/core/en/stable/user-guide/administration/installation/).
