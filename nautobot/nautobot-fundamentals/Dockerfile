# Nautobot for the Nautobot Fundamentals do-it-yourself labs.
# Why it exists: one small file holds the Nautobot version and the apps. Lab 03 changes both.
# To upgrade: change NAUTOBOT_VERSION, then run "docker compose build" and "docker compose up -d".
ARG NAUTOBOT_VERSION=3.2.2
FROM networktocode/nautobot:${NAUTOBOT_VERSION}-py3.12
ARG NAUTOBOT_VERSION

# Apps go in local_requirements.txt. Nautobot core is pinned in the SAME install, so pip
# cannot change the core version to satisfy an app.
COPY local_requirements.txt /opt/nautobot/local_requirements.txt
RUN pip install --no-cache-dir "nautobot==${NAUTOBOT_VERSION}" -r /opt/nautobot/local_requirements.txt

# nautobot_config.py comes from setup.sh (a copy of the image's default configuration).
COPY nautobot_config.py /opt/nautobot/nautobot_config.py
