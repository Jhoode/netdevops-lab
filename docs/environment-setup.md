# Environment setup

## Final working setup

| Component | Version / detail |
|---|---|
| Host | Windows 11, AMD Ryzen 7 5800U |
| Hypervisor | VMware Workstation Pro (free edition from Broadcom) |
| GNS3 GUI | 2.2.61 on Windows |
| GNS3 VM | 2.2.61 (VM version 0.16.0, Ubuntu focal), 8 GB RAM, 4 vCPU, KVM available |
| Router image | Cisco IOSv 15.9(3)M2 (QEMU), stored in `/opt/gns3/images/QEMU/` |

### VM networking

| VM interface | VMware network | Subnet | Use |
|---|---|---|---|
| eth0 | VMnet8 (NAT) | 192.168.246.0/24 (VM: .128) | GUI ↔ VM, internet |
| eth1 | VMnet1 (host-only) | 192.168.38.0/24 (VM: .128, PC: .1) | **Router management network** |

## Steps

### 1. Turn off Windows features that block nested virtualization

The GNS3 VM needs to pass virtualization to its routers. Hyper-V blocks this, giving "Virtualized AMD-V/RVI (or Intel VT-x/EPT) is not supported on this platform".

1. `optionalfeatures`: untick **Hyper-V**, **Virtual Machine Platform** and **Windows Hypervisor Platform**.
2. Windows Security → Device security → Core isolation → **Memory integrity: Off**.
3. In an **Administrator** Command Prompt:
   ```
   bcdedit /set hypervisorlaunchtype off
   DISM /Online /Disable-Feature /FeatureName:Microsoft-Hyper-V-All /NoRestart
   DISM /Online /Disable-Feature /FeatureName:VirtualMachinePlatform /NoRestart
   DISM /Online /Disable-Feature /FeatureName:HypervisorPlatform /NoRestart
   ```
4. **Restart** (not shut down).

Trade-off: WSL2, Docker Desktop and Windows Sandbox stop working while these are off.

### 2. Import the GNS3 VM into VMware

- File → Open → the GNS3 VM `.ova` → Import.
- Store VMs **outside OneDrive** (e.g. `C:\VMs`).
- Settings: Processors → tick **Virtualize Intel VT-x/EPT or AMD-V/RVI**. Adapter 1 = Host-only, Adapter 2 = NAT. Don't "upgrade" the VM hardware.

### 3. Connect the GNS3 GUI to the VM

- Edit → Preferences → **VMware** → set the path to `vmrun.exe` (under `C:\Program Files (x86)\VMware\VMware Workstation\` or `C:\Program Files\...`).
- Edit → Preferences → **GNS3 VM** → enable, engine **VMware Workstation / Player**, VM name `gns3-full-pack`.
- The **GUI and VM versions must match exactly** (both 2.2.61). Official installers are on the GNS3 GitHub releases page (`GNS3-2.2.61-all-in-one.exe`).
- Success: **GNS3 VM** shows a green dot in Servers Summary, and the VM console shows `KVM support available: True`.

### 4. Create the Cisco IOSv template

The bundled IOSv file didn't match the official checksums, so the appliance wizard showed it as "Missing". Two working options:

- **Appliance wizard:** File → New template → Install an appliance from the GNS3 server → Routers → Cisco IOSv → **Create a new version** → enter the exact filenames `vios-adventerprisek9-m.SPA.159-3.M2.qcow2` and `IOSv_startup_config.img`.
- **Manual QEMU template:** RAM 512 MB, telnet console, disk interface **virtio**, 4 adapters of type **e1000**, name format `Gi0/{0}`.

Useful VM commands (`ssh gns3@<VM IP>`, password `gns3`):
```
ls -l /opt/gns3/images/IOS/
ls /opt/gns3/images/QEMU/
du -sh /opt/gns3/images/*
ip -4 addr
```

## Image notes

- Router images are **not** included in this repository. Cisco images should come from a licensed source such as Cisco Modeling Labs.
- The `IOS` (dynamips) folder was empty, so no c7200. IOL/IOU images need a Cisco license file (`iourc`), so they weren't used.
- Other QEMU images available for later labs: CSR1000v, Cat8000v, XRv9k, Arista vEOS, Juniper vMX/vSRX, Nexus 9000v.
