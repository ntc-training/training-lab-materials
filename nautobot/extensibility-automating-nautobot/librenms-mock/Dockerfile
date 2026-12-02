# Mock LibreNMS API for the SSoT lab. It serves the nautobot-app-ssot v4.8.0 test fixtures, so the
# LibreNMS integration syncs the same devices every time, with no real LibreNMS server.
# The fixtures use the locations "City Hall" and "GYM". The build changes both to HOU01, a stadium Site in the start
# data, so the lab maps the devices into the existing stadium tree.
FROM python:3.12-alpine
ARG SSOT_TAG=v4.8.0
ARG BASE=https://raw.githubusercontent.com/nautobot/nautobot-app-ssot/${SSOT_TAG}/nautobot_ssot/tests/librenms/fixtures
RUN mkdir /fixtures && cd /fixtures && for f in get_librenms_devices get_librenms_ports get_librenms_port_detail get_librenms_locations; do \
      wget -q "$BASE/$f.json" || exit 1; done
COPY stadium.py /mock/stadium.py
RUN python /mock/stadium.py /fixtures
COPY server.py /mock/server.py
CMD ["python", "-u", "/mock/server.py"]
