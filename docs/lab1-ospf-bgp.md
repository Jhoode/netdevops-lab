# Lab 1: OSPF + BGP core network

Goal: build a small service-provider style network by hand before automating it.

## Design

- **AS 65000** (our network): R1, R2, R3, running OSPF area 0 + an iBGP full mesh.
- **AS 65100** (ISP): R4, with eBGP to R1.
- R3 advertises the customer LAN **172.16.3.0/24**; R4 advertises **198.51.100.0/24**.

See the topology and IP plan in the [main README](../README.md#network-topology). Full configs are in [`configs/`](../configs/).

## Cabling (as built)

| Link | A side | B side |
|---|---|---|
| R1–R4 | R1 Gi0/1 | R4 Gi0/1 |
| R1–R3 | R1 Gi0/2 | R3 Gi0/2 |
| R1–R2 | R1 Gi0/3 | R2 Gi0/1 |
| R2–R3 | R2 Gi0/2 | R3 Gi0/1 |

Gi0/0 on every router is reserved for management (Lab 2).

## Key configuration choices

| Command | Why |
|---|---|
| `neighbor X update-source Loopback0` | iBGP peers use loopbacks, so a session survives a single link failure while OSPF finds another path |
| `neighbor X next-hop-self` (R1 only) | R2/R3 receive ISP routes with next hop 1.1.1.1 (reachable via OSPF) instead of 192.0.2.2 (unknown to them) |
| `network 172.16.3.0 mask 255.255.255.0` | Advertises the customer LAN in BGP. The mask must match the route exactly |
| ISP link not in OSPF | An external party never joins internal routing |
| `no ip domain-lookup`, `logging synchronous` | Quality-of-life: no DNS delay on typos, logs don't break typing |

## Verification

```
show ip interface brief         ! all configured interfaces up/up
show ip ospf neighbor           ! R1/R2/R3: 2 neighbors in FULL
show ip route ospf              ! other routers' loopbacks
show ip bgp summary             ! number (not Idle/Active) in State/PfxRcd
show ip bgp                     ! on R4: 172.16.3.0/24 from AS 65000
ping 172.16.3.1 source 198.51.100.1   ! on R4: !!!!!
```

### Results

- OSPF FULL adjacencies on all core links.
- R1 BGP summary: 2.2.2.2 → 0 prefixes (R2 advertises nothing), 3.3.3.3 → 1, 192.0.2.2 → 1.
- R4 → customer LAN ping: **5/5 success**.

## Experiments

- `show ip bgp` on R3 shows 198.51.100.0/24 with next hop **1.1.1.1**, which is `next-hop-self` in action.
- Shut R1 Gi0/2 (direct link to R3): traffic still flows through R2, and iBGP stays up thanks to the loopback peering.
- Stopping and starting routers in GNS3: configs survived because of `write memory`.

## Tips learned

- Use `do show ...` to run show commands from config mode.
- Check the prompt/window title before pasting (an R4 config pasted into R3 was fixed with `write erase` + `reload`, answering **no** to save).
- GNS3 node names must be unique per project. Renaming failed silently because of a hidden leftover node; reopening the project cleared it.
- GNS3 2.2 saves projects automatically. "Save project as" makes a **copy**.
