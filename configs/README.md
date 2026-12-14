# Router configurations

Intended configs for the four lab routers (Cisco IOSv 15.9(3)M2).

| File | Role |
|---|---|
| `R1.cfg` | Core + border router (OSPF, iBGP, eBGP to ISP) |
| `R2.cfg` | Core router (OSPF, iBGP) |
| `R3.cfg` | Core router with customer LAN 172.16.3.0/24 |
| `R4.cfg` | ISP router, AS 65100 |

`<PASSWORD>` is a placeholder. Set the real password on the routers and in GitLab CI/CD variables, never in Git.

> Tip: replace these with the real backups from a passing pipeline run (`backups/R*.cfg` artifacts) to keep a record of exactly what was running. Remove `username ... secret` lines first: even hashed secrets shouldn't be published.
