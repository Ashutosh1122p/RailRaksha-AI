
# RailRaksha - Railway Data Dictionary

## Purpose
This document defines the canonical CSV import format
used by RailRaksha.

These formats are internal data contracts.
They are not official Indian Railways data standards.

## 1. Stations

Required:
- code
- name
- division_code

Optional:
- city

## 2. Railway Sections

Required:
- section_code
- from_station_code
- to_station_code
- division_code

Optional:
- distance_km
- track_count
- status

## 3. Tracks

Required:
- section_code
- track_code

Optional:
- track_type

## 4. Trains

Required:
- train_number
- train_name

Optional:
- category
- is_active

## 5. Timetable Versions

Required:
- version_code
- source_name
- effective_from

Optional:
- effective_to
- status

## 6. Train Movements

Required:
- timetable_version_code
- train_number
- section_code
- sequence_no
- planned_entry_at
- planned_exit_at

Optional:
- track_code
- direction

## 7. Maintenance Requests

Required:
- request_code
- department_code
- work_category
- required_duration_minutes

Optional:
- description
- priority
- source_reference

## Data Governance

1. Every dataset must have a traceable source.
2. Authorization must be verified before operational import.
3. Original source files must be preserved according to
   the applicable retention policy.
4. No synthetic operational railway records.
5. All timestamps must have a documented timezone.
6. Referential integrity must be validated before import.
7. Safety rules must come from authorized railway documents.
8. Imported data must be versioned and auditable.
