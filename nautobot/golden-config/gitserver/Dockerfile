# The course Git server (decision D2): smart HTTP, clone and push, no authentication, inside the codespace only.
# Why it exists: the labs need backups, intended and templates repositories with no GitHub account or token.
# The templates repository is the public NTC repo at a fixed commit, so every learner gets the same templates.
FROM python:3.12-alpine
RUN apk add --no-cache git git-daemon
ARG TEMPLATES_REPO=https://github.com/ntc-training/GC-Workshop-Templates.git
ARG TEMPLATES_COMMIT=8c3c258f9b5b448c4b63e51354444506fd60a776
COPY seed /seed
RUN git clone -q "$TEMPLATES_REPO" /tmp/tpl && git -C /tmp/tpl checkout -q "$TEMPLATES_COMMIT" \
    && rm -rf /tmp/tpl/.git && mv /tmp/tpl /seed/templates
COPY server.py /srv/server.py
CMD ["python","-u","/srv/server.py"]
