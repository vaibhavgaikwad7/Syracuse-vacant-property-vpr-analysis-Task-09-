# Data Dictionary

## Source Fields (from Syracuse Open Data Portal)

| Portal Column | Cleaned Name | Type | Description |
|---|---|---|---|
| `SBL` | `sbl` | string | Section-Block-Lot tax parcel identifier |
| `PropertyAddress` | `address` | string | Street address of the vacant property |
| `Zip` | `zip_code` | string | 5-digit Syracuse ZIP code |
| `Owner` | `owner` | string | Name of the property owner |
| `OwnerAddress` | `owner_address` | string | Mailing address of the owner |
| `Vacant` | `property_type` | string | Building classification: Residential or Commercial |
| `neighborhood` | `neighborhood` | string | City-designated neighbourhood name |
| `VPR_result` | `vpr_result` | string | Vacant Property Registration result (see below) |
| `completion_date` | `completion_date` | datetime | Date the VPR certification was issued |
| `completion_type_name` | `vpr_plan` | string | VPR plan type: Plan A, B, or C |
| `valid_until` | `vpr_valid_until` | datetime | Expiration date of the current VPR |
| `VPR_valid` | `vpr_valid` | string | Y/N — is the VPR currently valid? |
| `Latitude` | `latitude` | float | WGS 84 latitude |
| `Longitude` | `longitude` | float | WGS 84 longitude |
| `ObjectId` | `object_id` | integer | ArcGIS internal record ID |

**Dropped during cleaning:** `x`, `y` (projected coordinates — redundant with lat/lon).

## Derived Fields (Added During Cleaning)

| Field | Type | Derivation | Description |
|---|---|---|---|
| `has_vpr` | boolean | `vpr_result` is not null | Whether property has any VPR on file |
| `vpr_status` | string | See logic below | Three-level compliance status |
| `vpr_tier` | string | Mapped from `vpr_result` | Year 1 / Year 2 / Year 3 / Year 4+ / Terminated / Due / None |
| `completion_year` | integer | Year from `completion_date` | Year the VPR was certified |
| `completion_month` | string | YYYY-MM from `completion_date` | Month of VPR certification |

## VPR Status Logic

| Condition | `vpr_status` Value |
|---|---|
| `vpr_valid` = "Y" | **Valid** — current, active registration |
| `vpr_valid` = "N" | **Expired** — had a VPR but it lapsed |
| `vpr_result` is null | **Unregistered** — no VPR on file at all |

## VPR Result Values

| Value | Meaning |
|---|---|
| `VPR - Valid / Year 1` | Registered, first year |
| `VPR - Valid / Year 2` | Registered, second year |
| `VPR - Valid / Year 3` | Registered, third year |
| `VPR - Valid / Year 4+` | Registered, four or more years |
| `VPR - Terminated` | Registration was terminated |
| `VPR - Due` | Registration is due (pending) |

## VPR Plan Types

| Value | Description |
|---|---|
| `VPR Cert Issued - Plan A` | Standard maintenance plan |
| `VPR Cert Issued - Plan B` | Enhanced maintenance plan |
| `VPR Cert Issued - Plan C` | Comprehensive rehabilitation plan |

## Geographic Validation Bounds

| Bound | Value |
|---|---|
| Latitude min | 42.96 |
| Latitude max | 43.12 |
| Longitude min | -76.22 |
| Longitude max | -76.06 |
