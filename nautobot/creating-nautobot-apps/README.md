# Creating Nautobot Apps: lab environment

This lab environment is for learners of the **Creating Nautobot Apps** course from Network to Code. The step-by-step
lab instructions are in the course. To enroll, see [Network to Code training](https://learning.networktocode.com/).

This folder runs Nautobot and your Nautobot Apps in your own GitHub codespace.

![The lab environment: your browser, your codespace, the six containers of one App, and the mock API of Lab 11](diagrams/lab-topology.png)

Everything runs in your own codespace. Your browser opens Nautobot through the private port 8080 address.
The diagram is also in `diagrams/lab-topology.drawio`, which you can open in [draw.io](https://app.diagrams.net/).

## What you need

- A GitHub account. A free personal account is enough: https://github.com/signup
- The free GitHub Codespaces quota of your account. GitHub charges nothing inside the free quota.

## Create your codespace

Create and open your codespace only from the course link. Do not select a green **Create codespace on main** or
**New codespace** button: these buttons create a codespace without the course configuration.

1. Open the course link: [Creating Nautobot Apps codespace](https://codespaces.new/ntc-training/training-lab-materials?quickstart=1&devcontainer_path=.devcontainer%2Fcreating-nautobot-apps%2Fdevcontainer.json).
2. The page shows **No codespace to resume**. Select **Create new codespace**.
3. Optional: on https://github.com/codespaces, select **...** > **Rename** and enter `Creating Nautobot Apps`.

The codespace has Docker, Python 3.12, Poetry, Invoke and Cookiecutter. It uses Nautobot 3.2.9.

When the codespace opens, wait until the terminal says that it is finished. Then start an App.

## How long it takes

| When | Time |
|---|---|
| The first time, once | About 17 minutes: the codespace about 7 minutes, `invoke build` about 3 minutes, the first `invoke start` about 7 minutes |
| Each time after that | About 3 minutes: open the codespace, then `invoke start` |

## Stop and continue

1. When you finish, stop the codespace: **Code > Codespaces > ... > Stop codespace**. GitHub also stops it after
   30 minutes with no activity. Your work stays.
2. To continue, open the course link again and select **Resume this codespace**. In the folder of your App, run
   `invoke start`.

**Do not delete your codespace.** Your work is in it. GitHub deletes a codespace that stays stopped for 30 days,
and your work is then lost. See
[automatic deletion](https://docs.github.com/en/codespaces/setting-your-user-preferences/configuring-automatic-deletion-of-your-codespaces)
and the [timeout period](https://docs.github.com/en/codespaces/setting-your-user-preferences/setting-your-timeout-period-for-github-codespaces).

## What is in this folder

| Folder | What it is |
|---|---|
| `nautobot-app-example-app/` | A working example App, made with the Nautobot App template ([cookiecutter-nautobot-app](https://github.com/nautobot/cookiecutter-nautobot-app)). Read its code as a model for your own App |
| Your App | You create it in this folder with Cookiecutter, as the lab guide tells you |
| `mock-api/` | A small device API for the sync lab. The lab guide tells you how to add it to your App |
| `diagrams/` | The lab environment diagram |

## Run one App at a time

Each App has its own Nautobot on port 8080. Before you start a different App, stop the one that runs:

```
invoke stop
```

Run `invoke` in the folder of the App.

## After you create a new App

Run this command once, from the top folder of the repository. It lets you log in through the codespace address:

```
bash .devcontainer/creating-nautobot-apps/csrf-origins.sh
```

The codespace runs it again at each start.

## Commands

Run each command in the folder of the App.

| Command | Does |
|---|---|
| `invoke build` | Builds the Nautobot image of the App. Run it again after you change the App dependencies |
| `invoke start` | Starts Nautobot and the other containers of the App |
| `invoke stop` | Stops the App. Your data stays |
| `invoke restart` | Restarts the App, for example after you add a docs page |
| `invoke makemigrations` | Writes a migration file after you change a model |
| `invoke destroy` | **Deletes** the containers and the database of the App |

## If something goes wrong

| You see | Do this |
|---|---|
| The codespace build fails | Open the Command Palette (F1) and run **Codespaces: Rebuild Container**. Or delete the codespace and create it again |
| The login page shows `CSRF verification failed` | From the top folder, run `bash .devcontainer/creating-nautobot-apps/csrf-origins.sh`. Then run `invoke restart` in the folder of the App |
| `invoke start` fails with `port is already allocated` | Another App runs. Run `invoke stop` in the folder of that App |
| Nautobot shows an error just after the start | Wait one minute, then reload the page |
| A Job still runs your old code after you change it | Run `invoke restart` in the folder of the App. The Celery worker loads the code only when it starts |

## What was tested

A 2-core GitHub codespace created from this repository layout, on 2 December 2026: the configuration list, the
example App and a new App built and started, the login page through the codespace address, and stop and continue.

## Versions

Nautobot 3.2.9 on Python 3.12, PostgreSQL 17 and Redis 6, in a codespace with Ubuntu 24.04. The example App
comes from cookiecutter-nautobot-app v3.1.4.

For learning and testing only. Do not use this environment in production. To install Nautobot on your own server,
follow the [Nautobot installation documentation](https://docs.nautobot.com/projects/core/en/stable/user-guide/administration/installation/).
