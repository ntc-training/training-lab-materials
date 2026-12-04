FROM python:3.12-alpine
RUN apk add --no-cache git git-daemon
COPY server.py entrypoint.sh /app/
CMD ["/app/entrypoint.sh"]
