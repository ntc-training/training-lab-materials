# Extensibility and Automating Nautobot: lab environment

This lab environment is for learners of the **Extensibility and Automating Nautobot** course from Network to Code.
The step-by-step lab instructions are in the course. To enroll, see
[Network to Code training](https://learning.networktocode.com/).

This folder runs Nautobot 3.2.9 and the lab services in your own GitHub codespace.

![The lab environment: your browser, your codespace, Nautobot and the two lab services](diagrams/lab-topology.png)

Everything runs in your own codespace. Your browser opens Nautobot through the private port 8080 address.
The diagram is also in `diagrams/lab-topology.drawio`, which you can open in [draw.io](https://app.diagrams.net/).

## Create your codespace

Open the course link: [Extensibility and Automating Nautobot codespace](https://codespaces.new/ntc-training/training-lab-materials?quickstart=1&devcontainer_path=.devcontainer%2Fextensibility-automating-nautobot%2Fdevcontainer.json), then select **Create new codespace**.
Do not select a green **Create codespace on main** or **New codespace** button: they create a codespace with the
wrong lab files. Then rename the codespace to `Extensibility and Automating Nautobot` on
https://github.com/codespaces (**...** > **Rename**).

The terminal opens in this folder.

## Start the lab services

```bash
./setup.sh                    # once: creates .env (your passwords) and the configuration
docker compose up -d --wait   # starts Nautobot and the lab services
./seed.sh                     # once: loads the stadium start data
```

The first start takes about 20 minutes, once. Then open the **Ports** tab and select the address of port 8080
(**Nautobot**). Do not use `localhost` in your browser. The user name is `admin`. To see the password, run
`grep SUPERUSER_PASSWORD .env | cut -d= -f2`.

The start data comes from `../files-nbfund-csv`, the same data as the Nautobot Fundamentals course. The lab reads
it and does not change it.

## Stop and continue

- When you finish, stop your codespace: **Code > Codespaces**, then **...** > **Stop codespace**. A codespace also
  stops itself after 30 minutes without activity. Your data stays.
- To continue, open the course link again and select **Resume this codespace**, then run `docker compose up -d --wait` in this
  folder. This takes about 7 minutes.

**Do not delete your codespace until you finish the course.** GitHub deletes a codespace that stays stopped for 30 days. Your lab data is then
lost, and the first start takes the full time again. See
[Configuring automatic deletion of your codespaces](https://docs.github.com/en/codespaces/setting-your-user-preferences/configuring-automatic-deletion-of-your-codespaces).

## Lab services

| Service | Address in Nautobot | Address for you |
|---|---|---|
| Nautobot | - | Ports tab, port 8080 |
| Webhook receiver | `http://receiver.lab:8000/` | Ports tab, port 8001 |
| Git server | `http://git.lab:8000/<name>.git` | `http://localhost:8002/<name>.git` in the terminal |

The Python scripts for the labs are in `demos/`. Their packages are installed when the codespace is created.

The finished files of each lab are in `solutions/`, one folder per lab. Compare your own file with them when a step
does not work. Each file is the same as the code block in the lab.

`containerlab/` can add network devices: SR Linux, or Arista cEOS if you download your own cEOS image from Arista.
No lab needs a device. See `containerlab/README.md`.

## Commands

| Command | Does |
|---|---|
| `docker compose stop` | Stops the lab. Your data stays. The lab stays stopped until you start it |
| `docker compose up -d --wait` | Starts the lab, or applies a change to the `Dockerfile` after `docker compose build` |
| `docker compose down -v` | **Deletes** the lab and all its data. Then run `./seed.sh` again after the next start |

## If something goes wrong

| You see | Do this |
|---|---|
| The codespace build fails | Open the Command Palette (F1) and run **Codespaces: Rebuild Container**. Or delete the codespace and create it again |
| `Permission denied` when you run `./setup.sh` | Run `bash setup.sh` |
| Nautobot shows an error just after the start | Wait one minute, then reload the page |
| The login page shows `CSRF verification failed` | Run `./setup.sh` again, then `docker compose up -d --wait` |
| Nautobot cannot connect to its database after you deleted `.env` | The database keeps the old password. Run `./setup.sh`, `docker compose down -v`, `docker compose up -d --wait`, then `./seed.sh` |

## What was tested

A 2-core GitHub codespace created from this repository layout, on 2 December 2026: setup, first start, the start
data, the course demos, and stop and continue with the data kept.

## Versions

Nautobot 3.2.9 on Python 3.12, PostgreSQL 15 and Redis 7, with the apps in `local_requirements.txt`, in a codespace
with Ubuntu 24.04. To change the Nautobot version, change `NAUTOBOT_VERSION` in the `Dockerfile`.

For learning and testing only. Do not use this environment in production. To install Nautobot on your own server,
follow the [Nautobot installation documentation](https://docs.nautobot.com/projects/core/en/stable/user-guide/administration/installation/).
