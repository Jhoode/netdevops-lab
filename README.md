# NetDevOps Lab: GitLab CI/CD + GNS3 Network Automation

A hands-on learning project that goes from a first GitLab pipeline to automating a multi-router OSPF/BGP network running in GNS3. Configs are collected by Python and backed up by a GitLab pipeline on a self-hosted runner.

**Author:** Jude Omo-Ojugo

---

## What's in this project

| Lab | Topic | Result |
|---|---|---|
| [Lab 0](docs/lab0-gitlab-cicd-basics.md) | GitLab CI/CD basics | Pipelines with stages, artifacts, rules, automated tests, a live GitLab Pages site, and merge requests |
| [Setup](docs/environment-setup.md) | Lab environment | GNS3 2.2.61 + GNS3 VM on VMware Workstation (Windows 11) |
| [Lab 1](docs/lab1-ospf-bgp.md) | Core network build | 4 × Cisco IOSv: OSPF area 0, iBGP full mesh, eBGP to an ISP |
| [Lab 2](docs/lab2-python-automation.md) | Python automation | Netmiko script that backs up every router and writes a health report |
| [Lab 3](docs/lab3-gitlab-runner.md) | CI/CD for the network | GitLab pipeline runs the backup on a self-hosted runner; configs saved as artifacts |
| [Troubleshooting](docs/troubleshooting.md) | Lessons learned | Every problem hit along the way and how it was fixed |

---

## Network topology

```mermaid
graph TD
    R4["R4 - ISP<br/>AS 65100<br/>Lo1 198.51.100.1/24"]
    R1["R1 - Core/Border<br/>AS 65000<br/>Lo0 1.1.1.1"]
    R2["R2 - Core<br/>AS 65000<br/>Lo0 2.2.2.2"]
    R3["R3 - Core<br/>AS 65000<br/>Lo0 3.3.3.3<br/>Lo1 172.16.3.1/24"]

    R4 ---|"eBGP 192.0.2.0/30<br/>R4 Gi0/1 - R1 Gi0/1"| R1
    R1 ---|"10.0.12.0/30<br/>R1 Gi0/3 - R2 Gi0/1"| R2
    R1 ---|"10.0.13.0/30<br/>R1 Gi0/2 - R3 Gi0/2"| R3
    R2 ---|"10.0.23.0/30<br/>R2 Gi0/2 - R3 Gi0/1"| R3
```

- **OSPF area 0** between R1, R2 and R3 provides loopback reachability.
- **iBGP full mesh** in AS 65000, peering between loopbacks (`update-source Loopback0`); R1 uses `next-hop-self`.
- **eBGP** between R1 (AS 65000) and R4 (AS 65100). The ISP link is deliberately kept out of OSPF.
- **Goal:** the ISP's 198.51.100.0/24 can reach the customer LAN 172.16.3.0/24 on R3.

### IP plan

| Device | Loopback0 | Other | Management (Gi0/0) |
|---|---|---|---|
| R1 | 1.1.1.1/32 | | 192.168.38.11 |
| R2 | 2.2.2.2/32 | | 192.168.38.12 |
| R3 | 3.3.3.3/32 | Lo1 172.16.3.1/24 (customer LAN) | 192.168.38.13 |
| R4 | 4.4.4.4/32 | Lo1 198.51.100.1/24 ("internet") | 192.168.38.14 |

| Link | Subnet |
|---|---|
| R1–R2 | 10.0.12.0/30 |
| R1–R3 | 10.0.13.0/30 |
| R2–R3 | 10.0.23.0/30 |
| R1–R4 | 192.0.2.0/30 |

All addresses are from private or documentation ranges (RFC 1918 / RFC 5737).

---

## Automation architecture

```mermaid
flowchart LR
    subgraph Cloud["GitLab.com"]
        P["Project: netauto<br/>.gitlab-ci.yml<br/>CI/CD variables (masked)"]
        A["Job artifacts<br/>R1-R4.cfg + report.txt"]
    end
    subgraph PC["Windows 11 PC"]
        RUN["GitLab Runner<br/>shell executor<br/>tag: gns3-lab"]
        PY["backup.py<br/>Python + Netmiko"]
    end
    subgraph LAB["GNS3 VM (VMware)"]
        SW["MGMT-SW<br/>192.168.38.0/24"]
        RT["R1 R2 R3 R4"]
    end

    RUN -- "polls for jobs" --> P
    RUN --> PY
    PY -- "Telnet" --> SW --> RT
    RUN -- "uploads" --> A
```

The runner on the PC asks GitLab for jobs (outbound only, no inbound firewall ports). It runs `backup.py`, which logs in to each router over the management network, then uploads the results as pipeline artifacts.

---

## Tech stack

| Area | Tools |
|---|---|
| Network emulation | GNS3 2.2.61, GNS3 VM, VMware Workstation Pro, Cisco IOSv 15.9(3)M2 |
| Routing | OSPFv2, BGP-4 (iBGP + eBGP) |
| Automation | Python 3, Netmiko, PyYAML |
| CI/CD | GitLab CI/CD, self-hosted GitLab Runner (Windows, shell executor), GitLab Pages |
| Testing | pytest, Node.js built-in test runner, JUnit XML reports |

---

## Repository layout

```
.
├── README.md                     # this file
├── docs/
│   ├── lab0-gitlab-cicd-basics.md
│   ├── environment-setup.md
│   ├── lab1-ospf-bgp.md
│   ├── lab2-python-automation.md
│   ├── lab3-gitlab-runner.md
│   └── troubleshooting.md
├── configs/                      # router configs (passwords removed)
│   ├── R1.cfg … R4.cfg
│   └── README.md
├── automation/                   # Labs 2 & 3: the netauto project
│   ├── backup.py
│   ├── inventory.yaml
│   ├── requirements.txt
│   ├── .gitlab-ci.yml
│   └── .gitignore
├── gitlab-cicd-basics/           # Lab 0: first pipelines
│   ├── web-calculator/           # JS calculator + tests + Pages deploy
│   └── python-calculator/        # Python calculator + pytest
└── images/                       # screenshots (add your own)
```

---

## Quick start

> Prerequisites: the lab from [environment-setup.md](docs/environment-setup.md) and [Lab 1](docs/lab1-ospf-bgp.md) running, with management IPs reachable from your PC.

```bash
cd automation
pip install -r requirements.txt
python backup.py          # asks for username/password
```

Or set credentials through environment variables (this is how the pipeline does it):

```bat
set NET_USER=admin
set NET_PASSWORD=<your password>
python backup.py
```

Output appears in `automation/backups/`: one `.cfg` per router plus `report.txt` (interfaces, OSPF neighbors, BGP summary).

---

## Verification results

From the passing pipeline and manual checks:

- OSPF: R1, R2 and R3 each have 2 neighbors in **FULL** state.
- BGP on R1: 3 sessions established. Prefixes received: 2.2.2.2 → 0, 3.3.3.3 → 1, 192.0.2.2 → 1.
- End to end: `ping 172.16.3.1 source 198.51.100.1` from R4 gives **100% success**.
- Failure test: stopping R3 produces `FAILED: timed out` for R3, the other routers are still backed up, and the job exits with code 1 (red pipeline).
- Pipeline `backup-configs` passed in **30 seconds** on the self-hosted runner.

---

## Security notes

- No real passwords are stored in this repository. Router configs use `<PASSWORD>` placeholders.
- In GitLab, credentials live in **CI/CD variables**: `NET_USER` (Variable type) and `NET_PASSWORD` (Variable type, **masked**; masking needs 8+ characters).
- The IOSv image used has **no SSH support** (no crypto commands), so the lab uses **Telnet**, which is acceptable on an isolated lab network only. The automation switches to SSH by changing `device_type: cisco_ios` in `inventory.yaml`.
- Router images are **not** included. Use properly licensed images (for example through Cisco Modeling Labs).

---

## Roadmap

- [x] Lab 0: GitLab CI/CD fundamentals
- [x] Lab 1: OSPF + BGP core network in GNS3
- [x] Lab 2: Python/Netmiko config backup and health report
- [x] Lab 3: GitLab pipeline on a self-hosted runner
- [ ] **Lab 4: Orchestration engine.** Describe the network in YAML, generate configs with Jinja2 templates, validate in CI, push, then verify OSPF/BGP/ping. Rebuild the network from scratch from the pipeline.
- [ ] Switch to an SSH-capable image (CSR1000v / Cat8000v)
- [ ] Config diffs between pipeline runs
- [ ] Scheduled nightly backups
