
DATASET_SCHEMAS = {
    "stations": {
        "required": [
            "code",
            "name",
            "division_code",
        ],
        "optional": [
            "city",
        ],
    },

    "railway_sections": {
        "required": [
            "section_code",
            "from_station_code",
            "to_station_code",
            "division_code",
        ],
        "optional": [
            "distance_km",
            "track_count",
            "status",
        ],
    },

    "tracks": {
        "required": [
            "section_code",
            "track_code",
        ],
        "optional": [
            "track_type",
        ],
    },

    "trains": {
        "required": [
            "train_number",
            "train_name",
        ],
        "optional": [
            "category",
            "is_active",
        ],
    },

    "timetable_versions": {
        "required": [
            "version_code",
            "source_name",
            "effective_from",
        ],
        "optional": [
            "effective_to",
            "status",
        ],
    },

    "train_movements": {
        "required": [
            "timetable_version_code",
            "train_number",
            "section_code",
            "sequence_no",
            "planned_entry_at",
            "planned_exit_at",
        ],
        "optional": [
            "track_code",
            "direction",
        ],
    },

    "maintenance_requests": {
        "required": [
            "request_code",
            "department_code",
            "work_category",
            "required_duration_minutes",
            "section_code",
            "earliest_start_at",
            "latest_start_at",
        ],
        "optional": [
            "preferred_start_at",
            "description",
            "priority",
            "source_reference",
        ],
    }
}