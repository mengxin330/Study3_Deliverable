# CACTI files in this folder (Study 3)

All runs: CACTI 7.0, 45 nm, scratch-RAM type (`-cache type "ram"`), 1 read-write
port, block size 8 bytes (64-bit word), associativity 1.

| files | temperature | cell type | role |
|---|---|---|---|
| `sram8k_64b_45nm_300K_lstp.cfg` / `.out` / `.official.out` | 300 K | itrs-lstp | **main** 8 KB SRAM (README §1) |
| `rf256B_45nm_300K_lstp.cfg` / `.out` / `.official.out` | 300 K | itrs-lstp | **main** 256 B RF (scratch RAM proxy) |
| `sram8k_64b_45nm_360K_lstp.cfg` / `.out` / `.official.out` | 360 K | itrs-lstp | **sensitivity** 360 K lstp 8 KB SRAM (README §5.2) |
| `rf256B_45nm_360K_lstp.cfg` / `.out` / `.official.out` | 360 K | itrs-lstp | **sensitivity** 360 K lstp 256 B RF |
| `sram8k_64b_45nm_360K.cfg` / `.out` / `.official.out` | 360 K | itrs-hp | reference (hp, not used) |
| `rf256B_45nm_360K.cfg` / `.out` / `.official.out` | 360 K | itrs-hp | reference (hp, not used) |
| `sram8k_64b_45nm_300K.cfg` / `.out` / `.official.out` | 300 K | itrs-hp | reference (hp, not used) |
| `rf256B_45nm_300K.cfg` / `.out` / `.official.out` | 300 K | itrs-hp | reference (hp, not used) |

`.out` = build from the PMSeitzer/cacti mirror; `.official.out` = build from the
HewlettPackard/cacti repository. Both give identical values (checked: same
read/write energy, access time and leakage).
