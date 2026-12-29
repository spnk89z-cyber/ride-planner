# Charging station data

These files are an adapted copy of the **EV Charge India dataset** (ev.reclaim.city, compiled 1 December 2026) by Reclaim Chennai:
https://github.com/reclaimchennai/india-ev-charging-dataset

It incorporates data from MG eHUB, BESCOM EV Mithra, ChargeZone, Kia/Numocity, Ather Grid, chargeMOD, Electriva, Relux Electric, Bolt.Earth, OpenChargeMap, OpenStreetMap contributors and MeeTicket.

**Licence:** [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/). This adapted copy is offered under the same licence.

**Changes:** chargers marked as private or restricted are removed, only the fields the app needs are kept, and the rows are split into 1-degree squares. Regenerate with `source/make_stations.py`.

This is a snapshot. It has no live status, and plug types are missing for about half of the stations.
