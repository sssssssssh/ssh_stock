# Independent physical fallback verification

**PASS: independently mapped candidate and bounded read-back.** This does not
configure the formal supervisor or prove a future launch's fresh capacity.

Read-only Windows Get-Disk/Get-Partition/Get-Volume mapping found:

| Volumes | Physical disk | Type | Disk identity SHA256 |
|---|---|---|---|
| S (VHDX and primary evidence), C | Disk 1 | NVMe / GPT | e95c6ee612bfea7c1b7a2b8feeb968bf2b60e708f9469d4220d9ce60631ff961 |
| D | Disk 0 | SATA / GPT | 6d1a1333f4ffc0f7116d0526b379f8a4b2fa930d9f88349a6b58e4e3bf5377b1 |

Disk hashes are SHA256 of the observed physical UniqueId; disk numbers/letters
alone were not the independence proof. The actual configured VHDX and primary
evidence remain on S. C is a different volume on the same physical disk and is
not accepted as independent fallback. D is an online writable healthy fixed NTFS
volume on a different physical device, not a newly created virtual disk.

At 2026-12-04T09:08:35Z the D candidate had 2,112,909,459,456 bytes free.
Existing host_preflight and ResourceGuard require fallback free >=1GiB, primary
evidence >=8GiB, plus unchanged scale-specific host disk floors. These thresholds
remain unchanged. Existing supervisor checks only distinct volume identities;
the new sidecar additionally requires distinct physical-disk identities.

One unique task-owned directory was created on the independently verified D
candidate. A single **65-byte** CreateNew file was flushed, read back and matched;
SHA256=bfc300248e9c2d14f1c8bf114f99f3146c0567d4480e944964826d9a28f5ee2d.
Disk UniqueId and drive mapping were checked again before exact file removal.
No recursive or wildcard removal was used. Only that owned file was removed;
the empty owned directory remains. The command's human-readable progress label
mistakenly said 63 bytes; recorded actual bytes and hash above are authoritative.

Evidence: physical-mapping.local.json and fallback-probe.local.json under the
new task's LOCAL_ONLY evidence root. Raw hardware identity/path stays local.
No original evidence was copied to D and no historical resource was touched.

Before a future authorized run, bind an owned writable fallback directory on
this physical device, refresh mapping/capacity/permissions and preserve that
identity through the existing failure persistence path. A stale probe is not a
fresh launch observation. Negatives reject absent or same-physical-device fallback.
