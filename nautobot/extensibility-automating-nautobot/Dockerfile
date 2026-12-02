# Nautobot for the Extensibility and Automating Nautobot (WEANPA) labs.
# Why it exists: one small file holds the Nautobot version and the apps. The course starts on 3.2.9.
ARG NAUTOBOT_VERSION=3.2.9
FROM networktocode/nautobot:${NAUTOBOT_VERSION}-py3.12
ARG NAUTOBOT_VERSION

# Apps go in local_requirements.txt. Nautobot core is pinned in the SAME install, so pip
# cannot change the core version to satisfy an app.
COPY local_requirements.txt /opt/nautobot/local_requirements.txt
RUN pip install --no-cache-dir "nautobot==${NAUTOBOT_VERSION}" -r /opt/nautobot/local_requirements.txt

# nautobot_config.py comes from setup.sh (the image's default configuration plus the WEANPA apps block).
COPY nautobot_config.py /opt/nautobot/nautobot_config.py
