# Lab 3: Network backups from a GitLab pipeline

Goal: run the Lab 2 backup from GitLab CI/CD, so every run's configs and health report are stored as artifacts and a router failure turns the pipeline red.

## Why a self-hosted runner

GitLab.com's shared runners live in GitLab's cloud and can't reach 192.168.38.0/24, which only exists on the PC. A **GitLab Runner installed on the PC** asks GitLab for jobs (outbound HTTPS only) and runs them locally, where the lab is reachable.

## Setup

### 1. Project

GitLab project `netauto` containing `backup.py`, `inventory.yaml`, `.gitignore` and `.gitlab-ci.yml` (see [`automation/`](../automation/)).

### 2. CI/CD variables (Settings → CI/CD → Variables)

| Key | Type | Visibility | Protected |
|---|---|---|---|
| `NET_USER` | **Variable** | Visible | No |
| `NET_PASSWORD` | **Variable** | **Masked** | No |

- Masking needs a value of **8+ characters**, so the router password was changed to something longer on all four routers.
- The type must be **Variable**, not **File**. A File variable holds a *path to a temp file*, which caused "Login failed" (see troubleshooting).

### 3. Runner

1. Settings → CI/CD → Runners → **New project runner**, tag **`gns3-lab`** → copy the `glrt-...` token (treat it like a password).
2. Download the Windows runner into `C:\GitLab-Runner\gitlab-runner.exe`.
3. Register:
   ```
   gitlab-runner.exe register --url https://gitlab.com --token glrt-XXXX
   ```
   Executor: **shell**.
4. In `config.toml`, set `shell = "powershell"`, since `pwsh` (PowerShell 7) isn't installed by default.
5. Run it in the foreground:
   ```
   gitlab-runner.exe run
   ```
   The runner page shows a green dot when it's online.

### 4. Pipeline

```yaml
stages:
  - backup

backup-configs:
  stage: backup
  tags:
    - gns3-lab               # routes the job to the self-hosted runner
  script:
    - python --version
    - python -m pip install --quiet netmiko
    - python backup.py       # non-zero exit if any router fails
  artifacts:
    when: always             # keep the report even on failure
    paths:
      - backups/
    expire_in: 30 days
```

## Results

| Run | Result | Cause |
|---|---|---|
| #1 | Failed (1m01s) | `NET_USER` was a **File** variable: R2/R4 gave "Login failed", R1/R3 "timed out" |
| #2 | **Passed (30s)** | After changing `NET_USER` to type Variable |

Artifacts: `backups/R1.cfg`–`R4.cfg` + `report.txt`, browsable or downloadable from the job page.

## Notes

- The runner only works while `gitlab-runner.exe run` is open. It can later be installed as a Windows service, but the service account must be able to find Python.
- The "Long polling issues detected" warning is a performance hint (`request_concurrency`) and doesn't block anything.
- Ideas: **Build → Pipeline schedules** for nightly backups, and comparing artifacts between runs to spot config changes.
