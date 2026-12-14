# Lab 2: Python automation with Netmiko

Goal: reach every router from the PC over a dedicated management network and back up all configs with one command.

## Management network

```
Windows PC (192.168.38.1, VMware VMnet1)
        |
   Cloud (GNS3 VM eth1)
        |
     MGMT-SW (GNS3 Ethernet switch)
    /   |    |   \
 Gi0/0 on R1  R2  R3  R4  →  192.168.38.11 – .14
```

- The **Cloud** node runs on the GNS3 VM and is bound to **eth1**, the VM's host-only interface on the same subnet as the PC's VMnet1 adapter.
- Management IPs (.11–.14) sit below VMware's DHCP range (.128+).
- The management subnet is not in OSPF or BGP, which keeps it separate from the data plane.

Per-router config (R1 shown):
```
interface GigabitEthernet0/0
 description MGMT
 ip address 192.168.38.11 255.255.255.0
 no shutdown
username admin privilege 15 secret <PASSWORD>
line vty 0 4
 login local
 transport input telnet
```

### Why Telnet, not SSH

`crypto key generate rsa`, `ip ssh version 2` and `show ip ssh` were all rejected as *Invalid input*, so this IOSv build has no crypto/SSH. Telnet is used **on the isolated lab network only**. To use SSH on a capable image, set `device_type: cisco_ios` in the inventory.

## Code

[`automation/inventory.yaml`](../automation/inventory.yaml) lists the devices:
```yaml
devices:
  - name: R1
    host: 192.168.38.11
    device_type: cisco_ios_telnet
  # ... R2-R4
```

[`automation/backup.py`](../automation/backup.py):
- reads the inventory;
- gets credentials from `NET_USER` / `NET_PASSWORD`, or asks for them (password hidden with `getpass`);
- for each router, saves `show running-config` to `backups/<name>.cfg`;
- adds `show ip interface brief`, `show ip ospf neighbor` and `show ip bgp summary` to `backups/report.txt`;
- **keeps going if a router fails**, then exits with code **1** if any failed (so CI shows red).

## Running it

```bat
pip install -r requirements.txt
cd automation
python backup.py
```

Expected output:
```
Backing up R1 (192.168.38.11)... OK
Backing up R2 (192.168.38.12)... OK
Backing up R3 (192.168.38.13)... OK
Backing up R4 (192.168.38.14)... OK

Saved to C:\netauto\backups
All devices backed up.
```

## Failure test

With R3 stopped:
```
Backing up R3 (192.168.38.13)... FAILED: timed out
...
Failed: R3
```
`echo %errorlevel%` gave `1`. The report for R1/R2 showed the effect: one fewer OSPF neighbor and the 3.3.3.3 BGP session down.

Observation: `backups/R3.cfg` from the **previous** run stayed in the folder, which looks current but isn't. Lab 3 fixes this, because each pipeline run has its own artifacts.

## Windows tips

- Tick **"Add python.exe to PATH"** when installing Python. If `python` opens the Microsoft Store, turn off the App execution aliases.
- Show file extensions in Explorer to catch `backup.py.txt`.
- Nothing appears on screen while typing the password. That's normal.
