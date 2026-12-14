# Troubleshooting log

Every problem met while building this project, the cause, and the fix.

## GitLab CI/CD

| Symptom | Cause | Fix |
|---|---|---|
| Pipelines page shows "Get started"; no pipeline | Pipeline file never committed | Commit `.gitlab-ci.yml` to `main` (the **Commit changes** button is below the editor) |
| No pipeline even though the file is in the repo | File named `gitlab-ci.yml`, without the leading dot (Windows drops it on download) | Rename to **`.gitlab-ci.yml`** in GitLab (Edit → change the file name) |
| `pages` job fails: `cp: cannot stat 'index.html'` | File missing from repo | Add `index.html` to the repo root |
| pytest: `collected 0 items`, **exit code 5** | Test file missing or misnamed | File must be named `test_*.py` and sit in the repo root |
| Website shows "power is not defined" | `pages:deploy` hadn't finished; browser had the old `calculator.js` | Wait for the pipeline on `main` to pass; hard refresh with Ctrl+Shift+R |
| Job pending forever / no job on the runner | No pipeline file, tag mismatch, or runner not running | Check the file name, that the runner tag is `gns3-lab`, and that `gitlab-runner.exe run` is open |
| Login failed / timed out on all routers in CI but not locally | `NET_USER` set as a **File** variable, so it held a file path | Change Type to **Variable** |
| Can't mask the password variable | Masked values need 8+ characters | Use a longer password |

## GNS3 / VMware / Windows

| Symptom | Cause | Fix |
|---|---|---|
| OVA documented for VMware only, but it was in VirtualBox | Pack built for VMware | Moved to free VMware Workstation Pro |
| `Could not find VMware vmrun` | GNS3 didn't know the vmrun path | Preferences → VMware → browse to `vmrun.exe` |
| VM stored under OneDrive | Default VMware folder | Moved to `C:\VMs` to avoid cloud sync of disk images |
| "Virtualized AMD-V/RVI is not supported on this platform" | Hyper-V / Memory integrity active | Turn off the Windows features, Memory integrity and `hypervisorlaunchtype`, then restart |
| `bcdedit`: Access is denied | Command Prompt not elevated | Run as administrator |
| GNS3 VM shows red; can't connect | GUI 2.2.54 vs VM 2.2.61 | Upgrade the GUI to **2.2.61** from the official GNS3 releases |
| "The image c7200-...image is missing" | No dynamips images on the VM (`/opt/gns3/images/IOS/` empty) | Used Cisco IOSv (QEMU) instead |
| IOSv appliance shows "Missing files" | Bundled file's name/checksum differs from the official one | "Create a new version" with exact filenames, or a manual QEMU template |
| Node rename reverts to the old name | Hidden leftover node already named R1 | Open another project, then reopen this one; the leftover was cleared |
| "Save project as" opens New project | GNS3 2.2 autosaves; *Save as* makes a copy | Cancel. Nothing to save |
| Links turn red | Nodes stopped | Start all nodes (green ▶) |

## Routers

| Symptom | Cause | Fix |
|---|---|---|
| `hostname R2` → Invalid input | Typed in privileged mode (`R#`) | Use `configure terminal` first |
| `show ...` → Invalid input in config mode | Show commands are exec-mode | Prefix with `do` |
| Wrong router's config pasted | Wrong console window | `write erase`, `reload` (answer **no** to save), paste the correct config |
| SSH "Connection refused" | Router reachable but no SSH service | Network path confirmed working |
| `crypto key generate rsa` / `ip ssh` → Invalid input | IOSv build has no crypto | Use Telnet in the lab (`transport input telnet`, `device_type: cisco_ios_telnet`) |

## Python / Windows

| Symptom | Cause | Fix |
|---|---|---|
| `python` opens Microsoft Store | Windows app execution alias | Install from python.org with "Add to PATH"; turn off aliases |
| Runner file `gitlab-runner.exe.exe` | Windows hides extensions when renaming | Show extensions; rename |
| Old `R3.cfg` still present after a failed run | Script only overwrites reachable devices | Use pipeline artifacts (fresh per run) as the source of truth |

## General lessons

1. Read the exact error message first. Most fixes were obvious once the real message was visible (job log, console panel, `systeminfo`).
2. Check the basics in order: power → link → IP → reachability (ping) → service (Telnet/SSH) → credentials.
3. "Connection refused" ≠ "timed out". Refused means you reached the device but nothing is listening; timed out means you didn't reach it (or a Telnet login silently failed).
4. Versions must match (GNS3 GUI ↔ VM).
5. Break things on purpose (stop a router, fail a test) to prove the monitoring works.
