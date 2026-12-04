"""Start a Nautobot Job over the REST API, wait for it to finish, and print its log.

Why it exists: Demo 6 and Lab 11. The same Job runs from the UI, a schedule, a Job hook or a script; this is the script.
It POSTs the run, read the job_result id from the reply, then poll the Job result until it is final.

Usage (in the codespace terminal):
    export NAUTOBOT_TOKEN=<your API token>          # NAUTOBOT_URL defaults to http://localhost:8080
    python3 run_job.py "Location name check"
"""

import os
import sys
import time

import requests

URL = os.environ.get("NAUTOBOT_URL", "http://localhost:8080").rstrip("/")
FINAL = {"SUCCESS", "FAILURE", "REVOKED"}


def api(method, path, expect=200, **kwargs):
    """Call the API with the token header; stop with the status and reply text on an unexpected status."""
    headers = {"Authorization": f"Token {os.environ['NAUTOBOT_TOKEN']}", "Accept": "application/json"}
    reply = requests.request(method, URL + path, headers=headers, timeout=30, **kwargs)
    if reply.status_code != expect:
        sys.exit(f"{method} {path}: HTTP {reply.status_code}: {reply.text[:300]}")
    return reply.json()


def main(job_name):
    jobs = api("GET", "/api/extras/jobs/", params={"name": job_name})["results"]
    if not jobs:
        sys.exit(f"No Job named {job_name!r}")
    job = jobs[0]
    if not job["enabled"]:
        sys.exit(f"The Job {job_name!r} is not enabled: Jobs > Jobs, row menu > Edit, select Enabled")

    run = api("POST", f"/api/extras/jobs/{job['id']}/run/", expect=201, json={"data": {}})
    result_id = run["job_result"]["id"]
    print(f"Started {job_name!r}. Job result: {result_id}")

    while True:
        result = api("GET", f"/api/extras/job-results/{result_id}/")
        status = result["status"]["value"]
        if status in FINAL:
            break
        print(f"  status {status}, waiting...")
        time.sleep(2)

    logs = api("GET", "/api/extras/job-logs/", params={"job_result": result_id, "limit": 1000})["results"]
    print(f"Status: {status}. {len(logs)} log lines:")
    for line in logs:
        print(f"  {line['log_level']:<8} {line['message']}  {line['log_object'] or ''}".rstrip())


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Location name check")
