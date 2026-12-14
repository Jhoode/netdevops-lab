"""
Lab 2: back up every router's running config over SSH.

Usage:
    python backup.py

Reads the router list from inventory.yaml and saves each config to
backups/<name>.cfg, plus a short health report in backups/report.txt.

Credentials come from environment variables NET_USER / NET_PASSWORD
(that's how GitLab CI will pass them later). If they're not set,
the script asks for them.
"""

import os
import sys
import getpass
from datetime import datetime
from pathlib import Path

import yaml
from netmiko import ConnectHandler

HERE = Path(__file__).parent
BACKUP_DIR = HERE / "backups"

# Commands whose output goes into the health report
CHECKS = [
    "show ip interface brief",
    "show ip ospf neighbor",
    "show ip bgp summary",
]


def load_inventory():
    with open(HERE / "inventory.yaml") as f:
        return yaml.safe_load(f)["devices"]


def get_credentials():
    user = os.environ.get("NET_USER") or input("Username: ")
    password = os.environ.get("NET_PASSWORD") or getpass.getpass("Password: ")
    return user, password


def backup_device(device, user, password):
    """Connect to one router, save its config, and return its health output."""
    conn = ConnectHandler(
        # "cisco_ios" = SSH, "cisco_ios_telnet" = Telnet (set per device in inventory.yaml)
        device_type=device.get("device_type", "cisco_ios"),
        host=device["host"],
        username=user,
        password=password,
        timeout=20,
    )
    try:
        config = conn.send_command("show running-config")
        (BACKUP_DIR / f"{device['name']}.cfg").write_text(config)

        report = []
        for cmd in CHECKS:
            report.append(f"--- {cmd} ---\n{conn.send_command(cmd)}\n")
        return "\n".join(report)
    finally:
        conn.disconnect()


def main():
    BACKUP_DIR.mkdir(exist_ok=True)
    devices = load_inventory()
    user, password = get_credentials()

    report_lines = [f"Backup run: {datetime.now():%Y-%m-%d %H:%M:%S}\n"]
    failed = []

    for device in devices:
        print(f"Backing up {device['name']} ({device['host']})...", end=" ", flush=True)
        try:
            health = backup_device(device, user, password)
            print("OK")
            report_lines.append(f"========== {device['name']} ==========\n{health}")
        except Exception as err:  # keep going if one router is down
            print(f"FAILED: {err}")
            failed.append(device["name"])
            report_lines.append(f"========== {device['name']} ==========\nFAILED: {err}\n")

    (BACKUP_DIR / "report.txt").write_text("\n".join(report_lines))

    print(f"\nSaved to {BACKUP_DIR}")
    if failed:
        print(f"Failed: {', '.join(failed)}")
        sys.exit(1)  # non-zero exit = the GitLab job will show as failed
    print("All devices backed up.")


if __name__ == "__main__":
    main()
