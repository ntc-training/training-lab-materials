# Optional network devices (containerlab)

**Why it exists:** the course labs need no network devices; their devices are Nautobot records. This folder lets a
learner, an instructor or a partner add real device containers beside the lab stack, for an optional exercise or a
later course. Nothing here runs unless you start it. It follows the public `nautobot/100-days-of-nautobot` pattern.

| File | What it does |
|---|---|
| `install.sh` | Installs containerlab 0.82.0 from its release package after a SHA-256 check. Linux amd64 only |
| `lab.sh up\|down srlinux\|ceos` | Starts or stops a topology. It stops with a clear message if containerlab, the lab stack or the image is missing |
| `srlinux.clab.yml` | 2 Nokia SR Linux nodes (`ghcr.io/nokia/srlinux:26.7.2`), 1 link. **No account and no license needed** |
| `ceos.clab.yml` | 2 Arista cEOS-lab nodes, 1 link, image `ceos:lab`. **Each learner brings the image** (below). Tested 2026-12-02 with 4.34.2F |

## Steps

```bash
cd containerlab
./install.sh               # once
./lab.sh up srlinux        # 3.2 GB download the first time, then about 2 minutes
./lab.sh down srlinux      # ALWAYS before "docker compose down" (see the table below)
```

The nodes use the lab's own Docker network (`extensibility-lab_default`). Nautobot and the worker reach each node by its
short name (`srl1`), its container name (`clab-srl-srl1`) or its IP address. SR Linux default login: `admin` /
`NokiaSrl1!`.

## Arista cEOS: the learner brings the image

NTC does not provide cEOS. The Arista EULA does not let NTC distribute or host the software for a third party.

1. Register at arista.com. Registration is free; it needs a business email address.
2. **Support > Software Download**: download the cEOS-lab file for x86_64, for example `cEOS64-lab-4.34.2F.tar.xz` (615 MB). On an Arm Mac, use the `cEOSarm-lab` file.
3. Drag the file into the codespace Explorer. In the terminal: `xz -d cEOS64-lab-*.tar.xz` (only for a `.xz` file),
   then `docker import cEOS64-lab-*.tar ceos:lab`.
4. `./lab.sh up ceos`.

The nodes use the containerlab default login `admin` / `admin`, with SSH and eAPI (HTTPS) on. The worker already
has netmiko, NAPALM and pyeapi: they come with the Nautobot image.

Other vendor images (Cisco, Juniper) need the learner's own license and a containerlab "kind" for them. They are not
in this kit.

### Example output: what you see with your own cEOS image

These pictures are the real output of the steps above in a lab codespace, on 2 December 2026 (picture 6 on 7 December 2026, with the current 7-service kit). You get the same
result when you run them with your own cEOS image from Arista. Serial numbers, checksums and a folder path are
blurred. The red box marks the result to look for.

| Step | Picture |
|---|---|
| 1. Check, unpack and import the image | ![Checksum OK, docker import, ceos:lab in the image list](ceos-example/CE-01-import.png) |
| 2. `./lab.sh up ceos`: two nodes running | ![clab-ceos-ceos1 and clab-ceos-ceos2 running on the lab network](ceos-example/CE-02-up.png) |
| 3. LLDP: each node sees the other | ![show lldp neighbors on ceos1: ceos2 on Ethernet1](ceos-example/CE-03-lldp.png) |
| 4. netmiko from the Nautobot worker | ![show version over SSH from the worker: 4.34.2F](ceos-example/CE-04-netmiko.png) |
| 5. NAPALM from the Nautobot worker | ![get_facts from ceos2: vendor Arista, os_version 4.34.2F](ceos-example/CE-05-napalm.png) |
| 6. The lab stays healthy with the nodes up | ![all lab containers up, Nautobot health 200](ceos-example/CE-06-health.png) |
| 7. `./lab.sh down ceos` | ![both nodes removed](ceos-example/CE-07-down.png) |

## Test run — 2026-12-01 (private test codespace, 2 cores, 8 GB, the lab stack running)

| Check | Result |
|---|---|
| `lab.sh up srlinux` with no containerlab | Stops: "containerlab is not installed. Run ./install.sh first." |
| `install.sh` | Pass: 0.82.0, checksum matched. A second run: "installed already" |
| `lab.sh up srlinux` | Pass: 203 s including the 3.2 GB pull (106 s without it). The nodes got `172.18.0.10` and `.11` on the lab network; LLDP shows each node as the other's neighbor |
| Reach port 22 from `nautobot` and `worker` | Pass from both, by `srl1`, `clab-srl-srl1` and the IP. Pass again after `docker compose up -d --force-recreate worker` |
| Memory and CPU | 2.5 GB before, 6.0 GB with 2 nodes: about 1.8 GB for each node. Load 7.5 while the nodes started, 4.0 one minute later. Nautobot stayed healthy |
| `lab.sh up ceos` with no image | Stops and prints the 3 import steps |
| `docker compose down` with the nodes running | **Trap:** the network stays ("Resource is still in use"), and the command still exits 0. Run `./lab.sh down srlinux` first |
| `lab.sh down srlinux` | Pass in 2 s; then `docker compose down` removed the network, and the stack started again healthy |

**Size:** 2 SR Linux nodes is the limit on 2 cores. Use a 4-core codespace for devices. A Golden Config backup or
onboarding lab with 4 cEOS nodes needs 16 GB or more (`nautobot/100-days-of-nautobot`, Golden Config README).

## Test run — 2026-12-02 (the same codespace, cEOS-lab 4.34.2F x86_64, the lab stack running)

A learner downloads their own copy, with the steps above.

| Check | Result |
|---|---|
| Checksum | Pass: the SHA-256 from Arista's `.json` file matched before and after the upload |
| containerlab and images from 2026-12-01 | **Gone** at the start of this run: containerlab and the SR Linux image. Cause not found. `install.sh` installed containerlab again in seconds |
| A codespace stop and start (to `Shutdown`, then start) | Pass: `ceos:lab` and containerlab are still there. The learner imports the image once |
| `xz -d`, then `docker import ... ceos:lab` | Pass: 47 s and 154 s. The `.tar` is 2.6 GB; the image uses 3.6 GB of disk. Delete the `.tar` after the import |
| `lab.sh up ceos` | Pass: 148 s. `show version` answered at 149 s: `4.34.2F`. LLDP on `ceos1` shows `ceos2` on Ethernet1 |
| Reach from `worker` | Pass: `ceos1`, `ceos2` and `clab-ceos-ceos1` resolve; ports 22 and 443 open |
| Log in from `worker` | Pass: netmiko `arista_eos` over SSH (`show hostname`); NAPALM `eos` `get_facts`; eAPI `show version` over HTTPS |
| Memory and CPU | 2.5 GB before, 5.1 GB with 2 nodes: about 1.3 to 1.5 GB for each node. Load 28 during the boot, 8 two minutes later. Nautobot stayed healthy (`/health/` 200) |
| `lab.sh down ceos` | Pass in 4 s; memory back to 2.5 GB; the 8 lab containers stayed on the lab network |

A second run of the learner steps (import to `lab.sh down`) passed the same day.

**Size:** 2 cEOS nodes run on 2 cores and 8 GB, with a slow boot. Use a 4-core codespace for more nodes.
