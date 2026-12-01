# HMI applet loader inventory and LFS access boundary

Date: 2026-12-01  
Branch: `research/mgu22-resource-id-joins`  
Scope: inspect the complete recursive repository tree for the HMI applet registry, plugin manifest and Hmi8 executable, and verify whether GitHub file retrieval exposes their payloads.

## Research summary

The filesystem tree contains 99 XML descriptors in `/usr/lib/hmi/applet/`, including `car_climate.xml`, and a separate `plugins.txt` in the same directory. It also contains the Hmi8 executable at `/usr/bin/Hmi8`. All three critical files are committed as Git LFS objects. The GitHub file API returns LFS pointer text rather than the underlying bytes.

This identifies the next concrete artifact to inspect: `plugins.txt`. It is only 1,909 bytes, substantially smaller than Hmi8, and is likely to clarify the HMI plugin loading/registration inventory. Its exact contents have not been read in this pass, so no plugin-to-library mapping is claimed.

## Exact LFS pointer metadata

| Path | Git blob SHA | LFS object SHA-256 | Payload size |
|---|---|---|---:|
| `MGU22_filesystem/extracted/ivi_fs/rootfs/usr/bin/Hmi8` | `8fb1d12c339a07908a026190bf7c25cf2398adf8` | `9913ca569bfc78eb2b6174d0660855dc324a7b261667e0b9d20bc9352308062c` | 276,330,896 bytes |
| `MGU22_filesystem/extracted/ivi_fs/rootfs/usr/lib/hmi/applet/plugins.txt` | `90294e23621ed5ff36ce6ba2c46cdd37ce8671f3` | `cfdaa4a6bb7dd46092390bec89e37c20fb7386963aef9aebc9debcc6099dce1e` | 1,909 bytes |
| `MGU22_filesystem/extracted/ivi_fs/rootfs/usr/lib/hmi/applet/car_climate.xml` | `859c01e75cb1a3b0d516c9f26a68cbee60145813` | `888c8a2121a3ab5ac816fc97fb681c4b3514107c5d29d03e79c74f3b018b9171` | 1,404 bytes |

The `car_climate.xml` LFS object SHA-256 matches the hash recorded in the earlier analysis of the user-supplied climate archive. This is a useful identity cross-check between the extracted filesystem object and the previously analyzed XML.

## Applet registry inventory

- Total XML descriptors under `ivi_fs/rootfs/usr/lib/hmi/applet/`: **99**.
- Car-prefixed descriptors: **36**, including `car_climate.xml`.
- `plugins.txt` is a sibling of the applet XML descriptors, not part of the climate resource bundle.
- The recursive path inventory contains no directory entries or shared-object paths under `usr/lib/hmi/`; the visible HMI applet directory consists of XML descriptors and `plugins.txt`.
- A wider shared-object path scan shows many generic system libraries, but no climate-named HMI plugin shared object was identified. This remains a path-name observation, not proof that the implementation is absent: the plugin may be statically linked into Hmi8 or loaded from a generically named library.

## Retrieval limitation

The GitHub repository connector correctly identifies these files as LFS pointers. The returned pointer includes the object SHA-256 and exact byte count, but not the payload. An attempted fetch from the GitHub media host is outside the connector's allowed host set. Therefore this pass did not parse `plugins.txt`, inspect `car_climate.xml` bytes anew, or disassemble Hmi8.

Do not mistake the pointer text (roughly 130 bytes) for the actual source file. Do not report the Hmi8 binary as missing: the repository records a 276,330,896-byte LFS object with a concrete SHA-256.

## Conclusions and next actions

1. **Confirmed:** the HMI applet directory contains 99 XML descriptors, plus a separate plugin manifest file.
2. **Confirmed:** the exact Hmi8, plugin manifest and climate applet XML LFS object identities and sizes are known.
3. **Confirmed:** the climate XML object's SHA-256 matches the earlier uploaded-source analysis.
4. **Unresolved:** the contents of `plugins.txt`, plugin class-to-library resolution, and whether ClimateApplet implementation code is in Hmi8 or another library.
5. Next, retrieve the LFS payload for `plugins.txt` using an environment that has Git LFS access, then parse its library/plugin inventory. Use its entries to narrow the Hmi8 dependency and class-resolution investigation. After that, inspect the Hmi8 constructor range `0x7c660e4..0x7c66ec0`.

## Research summary for continuation

The most actionable new finding is not a guessed library name: it is the discovery and exact identification of the small HMI plugin manifest `plugins.txt`. Recovering that one LFS object should be the next low-cost step before another binary-wide scan.
