# Validated inventory results

| Evidence | All | Original 50 | New 50 |
| --- | ---: | ---: | ---: |
| Manifest episodes | 20,000 | 10,000 | 10,000 |
| Sampled marker positives | 9,998 | 0 | 9,998 |
| Full-scan marker positives | 2 | 0 | 2 |
| Full-scan marker absences | 1 | 1 | 0 |
| Inconclusive sampled misses | 9,998 | 9,998 | 0 |
| No close command, grasp state inconclusive | 1 | 1 | 0 |
| Unsupported raw trajectory layouts | 0 | 0 | 0 |
| Raw trajectories pending | 0 | 0 | 0 |
| Raw trajectories with pending read errors | 0 | 0 | 0 |
| Identified assisted-marker positives | 10,000 | 0 | 10,000 |
| Recording SHA in HDF5 attribute | 0 | 0 | 0 |
| Recording SHA in scene metadata | 10,000 | 10,000 | 0 |
| Full annotations with segment fields | 20,000 | 10,000 | 10,000 |
| Valid annotation frame intervals | 407,063 | 236,214 | 170,849 |
| Annotated pickup skills | 93,092 | 53,395 | 39,697 |
| Annotated placement skills | 95,335 | 54,365 | 40,970 |
| Annotated articulation skills | 29,673 | 16,543 | 13,130 |
| Carry candidates with matching annotation names | 84,788 | 52,711 | 32,077 |
| Carry candidates with an exact instance name | 52,711 | 52,711 | 0 |
| Raw and published lengths equal | 10,000 | 0 | 10,000 |
| One extra raw state row | 9,999 | 9,999 | 0 |
| Annotation end equals published length | 10,287 | 2,324 | 7,963 |
| Raw and published actions matched in spot check | 7 | 5 | 2 |

The cache contains 210,916,774 published frame rows across matched metadata.
Marker absences refer to the serialized block in inspected rows.
Duration comparisons and action checks leave physical-event synchronization open.
Skill statistics describe annotation coverage and intent.

See the per-demo CSV and exact-version table for the underlying evidence.
