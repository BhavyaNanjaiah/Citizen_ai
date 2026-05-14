# Facility Data

`facilities.json` is the local facility lookup dataset used by Module 1 hospital navigation.

Current seed coverage:

- Tamil Nadu: Karur PHCs from Karur district administration hospital directory
- Tamil Nadu: Kallakurichi government/taluk hospitals from Kallakurichi district administration hospital directory
- Karnataka: Ballari CHCs, government hospitals, and district hospital from Ballari district administration hospital directory
- Karnataka: Kodagu PHCs from Kodagu district administration PHC list

Fields:

- `name`
- `type`
- `subtype`
- `state`
- `district`
- `taluk`
- `village`
- `address`
- `pincode`
- `phone`
- `email`
- `distance_km`
- `hours`
- `source`
- `source_url`

Important:

- `distance_km` is `null` unless a verified distance is available.
- `hours` is `null` unless the source explicitly provides operating hours.
- The UI does not invent missing distance or operating hours.
