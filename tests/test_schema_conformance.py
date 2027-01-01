"""Tests to ensure Python models are conformant with the discovery JSON schema."""

import dataclasses
import json
import os
import types
from datetime import datetime, timedelta
from enum import StrEnum
from typing import Any, Union, get_args, get_origin
from unittest.mock import MagicMock

import aiohttp

from google_health_api.api import (
    DataPointSubApi,
    GoogleHealthApi,
    RollupDataPointSubApi,
)
from google_health_api.model.activity import (
    ActiveEnergyBurned,
    ActiveEnergyBurnedRollupValue,
    ActiveMinutes,
    ActiveMinutesByActivityLevel,
    ActiveMinutesRollupByActivityLevel,
    ActiveMinutesRollupValue,
    ActiveZoneMinutes,
    ActiveZoneMinutesRollupValue,
    ActivityLevel,
    ActivityLevelRollupByActivityLevelType,
    ActivityLevelRollupValue,
    Altitude,
    AltitudeRollupValue,
    BasalEnergyBurned,
    CaloriesInHeartRateZoneRollupValue,
    CaloriesInHeartRateZoneValue,
    Distance,
    DistanceRollupValue,
    Floors,
    FloorsRollupValue,
    ObservationTimeInterval,
    SedentaryPeriod,
    SedentaryPeriodRollupValue,
    Steps,
    StepsRollupValue,
    SwimLengthsData,
    SwimLengthsDataRollupValue,
    TimeInHeartRateZone,
    TimeInHeartRateZoneRollupValue,
    TimeInHeartRateZoneValue,
    TotalCaloriesRollupValue,
)
from google_health_api.model.base import (
    Application,
    DailyRollupDataPoint,
    DataPoint,
    DataSource,
    Device,
    ModelConfig,
    ReconciledDataPoint,
)
from google_health_api.model.device import PairedDevice
from google_health_api.model.exercise import (
    Exercise,
    ExerciseEvent,
    ExerciseMetadata,
    MetricsSummary,
    MobilityMetrics,
    SplitSummary,
    TimeInHeartRateZones,
)
from google_health_api.model.fitness import (
    DailyHeartRateZones,
    DailyVO2Max,
    HeartRateZone,
)
from google_health_api.model.health_metric import (
    BloodGlucose,
    BloodGlucoseRollupValue,
    BodyFat,
    BodyFatRollupValue,
    CoreBodyTemperature,
    CoreBodyTemperatureRollupValue,
    DailyHeartRateVariability,
    DailyOxygenSaturation,
    DailyRestingHeartRate,
    DailyRestingHeartRateMetadata,
    HeartRate,
    HeartRateMetadata,
    HeartRateRollupValue,
    HeartRateVariability,
    HeartRateVariabilityPersonalRangeRollupValue,
    Height,
    ObservationSampleTime,
    OxygenSaturation,
    RestingHeartRatePersonalRangeRollupValue,
    RunVO2Max,
    RunVO2MaxRollupValue,
    VO2Max,
    Weight,
    WeightRollupValue,
)
from google_health_api.model.heart import (
    AlertWindow,
    Electrocardiogram,
    HeartBeat,
    IrregularRhythmNotification,
    MedicalDeviceInfo,
)
from google_health_api.model.hydration import (
    HydrationLog,
    HydrationLogRollupValue,
    VolumeQuantity,
    VolumeQuantityRollup,
)
from google_health_api.model.nutrition import (
    EnergyQuantity,
    EnergyQuantityRollup,
    NutrientQuantity,
    NutrientQuantityRollup,
    NutritionLog,
    NutritionLogRollupValue,
    Serving,
    WeightQuantity,
    WeightQuantityRollup,
)
from google_health_api.model.profile import Date, Identity, IrnProfile, Profile
from google_health_api.model.respiratory import (
    DailyRespiratoryRate,
    RespiratoryRateSleepSummary,
    RespiratoryRateSleepSummaryStatistics,
)
from google_health_api.model.settings import Settings
from google_health_api.model.sleep import (
    CivilDateTime,
    CivilTimeInterval,
    DailyRollUpDataPointsRequest,
    DailySleepTemperatureDerivations,
    OutOfBedSegment,
    SessionTimeInterval,
    Sleep,
    SleepMetadata,
    SleepStage,
    SleepSummary,
    StageSummary,
    TimeOfDay,
)
from google_health_api.model.subscription import (
    EndpointAuthorization,
    Subscriber,
    SubscriberConfig,
    Subscription,
)
from tests.conftest import FakeAuth

# Mapping of Python classes to their corresponding schema names in the discovery document.
CLASS_TO_SCHEMA = {
    DailySleepTemperatureDerivations: "DailySleepTemperatureDerivations",
    DailyVO2Max: "DailyVO2Max",
    DailyHeartRateZones: "DailyHeartRateZones",
    HeartRateZone: "HeartRateZone",
    DailyRespiratoryRate: "DailyRespiratoryRate",
    RespiratoryRateSleepSummary: "RespiratoryRateSleepSummary",
    RespiratoryRateSleepSummaryStatistics: "RespiratoryRateSleepSummaryStatistics",
    Electrocardiogram: "Electrocardiogram",
    IrregularRhythmNotification: "IrregularRhythmNotification",
    MedicalDeviceInfo: "MedicalDeviceInfo",
    HeartBeat: "HeartBeat",
    AlertWindow: "AlertWindow",
    Exercise: "Exercise",
    ExerciseMetadata: "ExerciseMetadata",
    TimeInHeartRateZones: "TimeInHeartRateZones",
    MobilityMetrics: "MobilityMetrics",
    MetricsSummary: "MetricsSummary",
    ExerciseEvent: "ExerciseEvent",
    SplitSummary: "SplitSummary",
    Steps: "Steps",
    ObservationTimeInterval: "ObservationTimeInterval",
    HeartRate: "HeartRate",
    ObservationSampleTime: "ObservationSampleTime",
    HeartRateMetadata: "HeartRateMetadata",
    Profile: "Profile",
    Date: "Date",
    Settings: "Settings",
    IrnProfile: "IrnProfile",
    Identity: "Identity",
    PairedDevice: "PairedDevice",
    Subscriber: "Subscriber",
    Subscription: "Subscription",
    EndpointAuthorization: "EndpointAuthorization",
    SubscriberConfig: "SubscriberConfig",
    DataSource: "DataSource",
    Device: "Device",
    Application: "Application",
    DataPoint: "DataPoint",
    ReconciledDataPoint: "ReconciledDataPoint",
    Sleep: "Sleep",
    SessionTimeInterval: "SessionTimeInterval",
    CivilDateTime: "CivilDateTime",
    TimeOfDay: "TimeOfDay",
    SleepStage: "SleepStage",
    OutOfBedSegment: "OutOfBedSegment",
    SleepSummary: "SleepSummary",
    StageSummary: "StageSummary",
    SleepMetadata: "SleepMetadata",
    Distance: "Distance",
    BasalEnergyBurned: "BasalEnergyBurned",
    VO2Max: "VO2Max",
    Weight: "Weight",
    Height: "Height",
    OxygenSaturation: "OxygenSaturation",
    DailyOxygenSaturation: "DailyOxygenSaturation",
    ActiveEnergyBurned: "ActiveEnergyBurned",
    StepsRollupValue: "StepsRollupValue",
    DistanceRollupValue: "DistanceRollupValue",
    ActiveEnergyBurnedRollupValue: "ActiveEnergyBurnedRollupValue",
    TotalCaloriesRollupValue: "TotalCaloriesRollupValue",
    DailyRollupDataPoint: "DailyRollupDataPoint",
    CivilTimeInterval: "CivilTimeInterval",
    DailyRollUpDataPointsRequest: "DailyRollUpDataPointsRequest",
    Floors: "Floors",
    FloorsRollupValue: "FloorsRollupValue",
    VolumeQuantity: "VolumeQuantity",
    VolumeQuantityRollup: "VolumeQuantityRollup",
    HydrationLog: "HydrationLog",
    HydrationLogRollupValue: "HydrationLogRollupValue",
    DailyRestingHeartRate: "DailyRestingHeartRate",
    DailyRestingHeartRateMetadata: "DailyRestingHeartRateMetadata",
    WeightQuantity: "WeightQuantity",
    EnergyQuantity: "EnergyQuantity",
    Serving: "Serving",
    NutrientQuantity: "NutrientQuantity",
    NutritionLog: "NutritionLog",
    WeightQuantityRollup: "WeightQuantityRollup",
    EnergyQuantityRollup: "EnergyQuantityRollup",
    NutrientQuantityRollup: "NutrientQuantityRollup",
    NutritionLogRollupValue: "NutritionLogRollupValue",
    WeightRollupValue: "WeightRollupValue",
    RestingHeartRatePersonalRangeRollupValue: "RestingHeartRatePersonalRangeRollupValue",
    HeartRateRollupValue: "HeartRateRollupValue",
    HeartRateVariability: "HeartRateVariability",
    DailyHeartRateVariability: "DailyHeartRateVariability",
    HeartRateVariabilityPersonalRangeRollupValue: "HeartRateVariabilityPersonalRangeRollupValue",
    BloodGlucose: "BloodGlucose",
    BloodGlucoseRollupValue: "BloodGlucoseRollupValue",
    CoreBodyTemperature: "CoreBodyTemperature",
    CoreBodyTemperatureRollupValue: "CoreBodyTemperatureRollupValue",
    BodyFat: "BodyFat",
    BodyFatRollupValue: "BodyFatRollupValue",
    RunVO2Max: "RunVO2Max",
    RunVO2MaxRollupValue: "RunVO2MaxRollupValue",
    Altitude: "Altitude",
    AltitudeRollupValue: "AltitudeRollupValue",
    ActiveMinutesByActivityLevel: "ActiveMinutesByActivityLevel",
    ActiveMinutesRollupByActivityLevel: "ActiveMinutesRollupByActivityLevel",
    ActiveMinutes: "ActiveMinutes",
    ActiveMinutesRollupValue: "ActiveMinutesRollupValue",
    ActiveZoneMinutes: "ActiveZoneMinutes",
    ActiveZoneMinutesRollupValue: "ActiveZoneMinutesRollupValue",
    SedentaryPeriod: "SedentaryPeriod",
    SedentaryPeriodRollupValue: "SedentaryPeriodRollupValue",
    SwimLengthsData: "SwimLengthsData",
    SwimLengthsDataRollupValue: "SwimLengthsDataRollupValue",
    ActivityLevelRollupByActivityLevelType: "ActivityLevelRollupByActivityLevelType",
    ActivityLevel: "ActivityLevel",
    ActivityLevelRollupValue: "ActivityLevelRollupValue",
    TimeInHeartRateZoneValue: "TimeInHeartRateZoneValue",
    TimeInHeartRateZoneRollupValue: "TimeInHeartRateZoneRollupValue",
    TimeInHeartRateZone: "TimeInHeartRateZone",
    CaloriesInHeartRateZoneValue: "CaloriesInHeartRateZoneValue",
    CaloriesInHeartRateZoneRollupValue: "CaloriesInHeartRateZoneRollupValue",
}

# Schema properties not yet modeled on the corresponding Python dataclasses.
# Entries must be removed once the field is implemented.
KNOWN_UNMAPPED_FIELDS: dict[str, set[str]] = {
    "Application": {"googleWebClientId", "webClientId"},
    "Exercise": {"createTime", "updateTime"},
    "ObservationSampleTime": {"civilTime"},
    "ObservationTimeInterval": {"civilStartTime", "civilEndTime"},
}

# Wrapper schemas whose union payload fields are stored generically as `data` / `data_point`.
UNION_WRAPPER_SCHEMAS = {"DataPoint", "ReconciledDataPoint", "DailyRollupDataPoint"}

# Discovery DataPoint union properties not yet exposed on GoogleHealthApi.
KNOWN_UNIMPLEMENTED_DATA_TYPES = {"food", "foodMeasurementUnit"}


def _load_discovery_schemas() -> dict[str, Any]:
    """Load the schemas mapping from the discovery JSON document."""
    discovery_path = os.path.join(
        os.path.dirname(__file__), "..", "discovery", "health_v4_discovery.json"
    )
    assert os.path.exists(discovery_path), (
        f"Discovery file not found at {discovery_path}"
    )

    with open(discovery_path, "r") as f:
        discovery_doc = json.load(f)

    schemas: dict[str, Any] = discovery_doc.get("schemas", {})
    assert schemas, "No schemas found in the discovery document"
    return schemas


def unwrap_type(t: Any) -> Any:
    """Unwrap Union types and retrieve the primary type (ignores None/NoneType)."""
    origin = get_origin(t)
    if origin is Union or origin is types.UnionType:
        args = get_args(t)
        non_none_args = [a for a in args if a is not type(None)]
        if len(non_none_args) == 1:
            return unwrap_type(non_none_args[0])
        return non_none_args
    return t


def get_field_alias(f: dataclasses.Field) -> str:
    """Get the serialization alias of a field, falling back to camelCase of the name."""
    if "alias" in f.metadata:
        return f.metadata["alias"]
    parts = f.name.split("_")
    return parts[0] + "".join(p.capitalize() for p in parts[1:])


def test_schema_conformance() -> None:
    """Verify that every field on our dataclasses matches the discovery schema properties and types."""
    schemas = _load_discovery_schemas()

    for cls, schema_name in CLASS_TO_SCHEMA.items():
        assert schema_name in schemas, (
            f"Schema {schema_name} not found in discovery document"
        )
        schema_def = schemas[schema_name]
        properties = schema_def.get("properties", {})
        has_temporal_field = False
        mapped_aliases: set[str] = set()

        # Ensure every field in the python class exists in the schema properties
        for field in dataclasses.fields(cls):
            if cls is DataPoint and field.name == "data":
                continue
            if cls is ReconciledDataPoint and field.name == "data_point":
                continue
            if cls is DailyRollupDataPoint and field.name == "data":
                continue

            alias = get_field_alias(field)
            mapped_aliases.add(alias)
            assert alias in properties, (
                f"Field '{field.name}' (alias: '{alias}') on class {cls.__name__} "
                f"does not exist in schema '{schema_name}' properties: {list(properties.keys())}"
            )

            prop_def = properties[alias]
            field_type = unwrap_type(field.type)
            origin = get_origin(field_type)

            if origin is list:
                # Field is list[T]
                item_type = unwrap_type(get_args(field_type)[0])
                assert prop_def.get("type") == "array", (
                    f"Field '{field.name}' on {cls.__name__} is list, "
                    f"but schema property '{alias}' is not an array (type: {prop_def.get('type')})"
                )
                items_def = prop_def.get("items", {})

                if item_type in CLASS_TO_SCHEMA:
                    expected_ref = CLASS_TO_SCHEMA[item_type]
                    assert items_def.get("$ref") == expected_ref, (
                        f"Field '{field.name}' on {cls.__name__} has items of type {item_type.__name__}, "
                        f"but schema items $ref is {items_def.get('$ref')} (expected: {expected_ref})"
                    )
                else:
                    # Primitive array (e.g. list[str])
                    if item_type is str:
                        expected_type = "string"
                    elif item_type is int:
                        expected_type = "integer"
                    else:
                        expected_type = None
                    assert items_def.get("type") == expected_type, (
                        f"Field '{field.name}' on {cls.__name__} has primitive items of type {item_type.__name__}, "
                        f"but schema items type is {items_def.get('type')} (expected: {expected_type})"
                    )
            elif not isinstance(field_type, list) and field_type in CLASS_TO_SCHEMA:
                # Field is another nested dataclass
                expected_ref = CLASS_TO_SCHEMA[field_type]
                assert prop_def.get("$ref") == expected_ref, (
                    f"Field '{field.name}' on {cls.__name__} is nested class {field_type.__name__}, "
                    f"but schema property $ref is {prop_def.get('$ref')} (expected: {expected_ref})"
                )
            else:
                # Primitive or stdlib temporal type
                schema_type = prop_def.get("type")
                schema_format = prop_def.get("format")
                if field_type is datetime:
                    has_temporal_field = True
                    assert (
                        schema_type == "string" and schema_format == "google-datetime"
                    ), (
                        f"Field '{field.name}' on {cls.__name__} is datetime, "
                        f"but schema property is type={schema_type}, format={schema_format}"
                    )
                elif field_type is timedelta:
                    has_temporal_field = True
                    assert (
                        schema_type == "string" and schema_format == "google-duration"
                    ), (
                        f"Field '{field.name}' on {cls.__name__} is timedelta, "
                        f"but schema property is type={schema_type}, format={schema_format}"
                    )
                elif (
                    isinstance(field_type, list)
                    and len(field_type) == 2
                    and any(
                        isinstance(t, type) and issubclass(t, StrEnum)
                        for t in field_type
                    )
                    and str in field_type
                ) or (isinstance(field_type, type) and issubclass(field_type, StrEnum)):
                    assert schema_type == "string", (
                        f"Field '{field.name}' on {cls.__name__} is StrEnum, "
                        f"but schema property type is {schema_type}"
                    )
                    enum_cls = (
                        next(
                            t
                            for t in field_type
                            if isinstance(t, type) and issubclass(t, StrEnum)
                        )
                        if isinstance(field_type, list)
                        else field_type
                    )
                    expected_enum = prop_def.get("enum")
                    assert expected_enum is not None, (
                        f"Field '{field.name}' on {cls.__name__} uses StrEnum "
                        f"{enum_cls.__name__}, but schema '{schema_name}.{alias}' has no enum"
                    )
                    assert {e.value for e in enum_cls} == set(expected_enum), (
                        f"Enum {enum_cls.__name__} values {[e.value for e in enum_cls]} "
                        f"do not match schema '{schema_name}.{alias}' enum {expected_enum}"
                    )
                elif field_type is str:
                    assert schema_type == "string", (
                        f"Field '{field.name}' on {cls.__name__} is str, "
                        f"but schema property type is {schema_type}"
                    )
                    assert schema_format not in (
                        "google-datetime",
                        "google-duration",
                    ), (
                        f"Field '{field.name}' on {cls.__name__} is raw str, "
                        f"but schema format is '{schema_format}' (expected datetime/timedelta)"
                    )
                elif field_type is int:
                    # In discovery docs, large ints (int64) are often mapped as type: string, format: int64
                    assert schema_type in ("integer", "string"), (
                        f"Field '{field.name}' on {cls.__name__} is int, "
                        f"but schema property type is {schema_type}"
                    )
                elif field_type is float:
                    assert schema_type in ("number", "string"), (
                        f"Field '{field.name}' on {cls.__name__} is float, "
                        f"but schema property type is {schema_type}"
                    )
                elif field_type is bool:
                    assert schema_type == "boolean", (
                        f"Field '{field.name}' on {cls.__name__} is bool, "
                        f"but schema property type is {schema_type}"
                    )

        cfg = getattr(cls, "Config", None)
        uses_model_config = cfg is not None and issubclass(cfg, ModelConfig)
        assert uses_model_config == has_temporal_field, (
            f"Class {cls.__name__}: uses_model_config={uses_model_config} "
            f"must match has_temporal_field={has_temporal_field}"
        )

        # Reverse check: ensure discovery schema properties are modeled unless allowlisted
        if schema_name not in UNION_WRAPPER_SCHEMAS:
            known_missing = KNOWN_UNMAPPED_FIELDS.get(schema_name, set())
            actual_missing = set(properties) - mapped_aliases
            unexpected_missing = actual_missing - known_missing
            assert not unexpected_missing, (
                f"Schema '{schema_name}' has unmapped properties not on {cls.__name__}: "
                f"{sorted(unexpected_missing)}"
            )
            stale_allowlist = known_missing - actual_missing
            assert not stale_allowlist, (
                f"KNOWN_UNMAPPED_FIELDS['{schema_name}'] has stale entries now implemented "
                f"or removed from discovery: {sorted(stale_allowlist)}"
            )


def test_sub_api_conformance() -> None:
    """Verify GoogleHealthApi sub-APIs match DataPoint and rollup schemas in discovery."""
    schemas = _load_discovery_schemas()

    dp_props = {
        k: v
        for k, v in schemas["DataPoint"]["properties"].items()
        if k not in {"name", "dataSource"}
    }
    daily_rollup_props = {
        k: v
        for k, v in schemas["DailyRollupDataPoint"]["properties"].items()
        if k not in {"civilStartTime", "civilEndTime"}
    }
    rollup_props = {
        k: v
        for k, v in schemas["RollupDataPoint"]["properties"].items()
        if k not in {"startTime", "endTime"}
    }
    all_rollup_props = {**rollup_props, **daily_rollup_props}
    all_rollup_refs = {
        prop["$ref"] for prop in all_rollup_props.values() if "$ref" in prop
    }

    mock_client = MagicMock(spec=aiohttp.ClientSession)
    api = GoogleHealthApi(FakeAuth(mock_client))

    exposed_field_names: set[str] = set()
    for attr_name, sub_api in vars(api).items():
        if not isinstance(sub_api, DataPointSubApi):
            continue

        data_type = sub_api._data_type
        field_name = data_type.field_name
        exposed_field_names.add(field_name)

        is_rollup_api = isinstance(sub_api, RollupDataPointSubApi)
        has_rollup_cls = data_type.rollup_cls is not None
        assert is_rollup_api == has_rollup_cls, (
            f"api.{attr_name} is {type(sub_api).__name__} but "
            f"{data_type.key}.rollup_cls is {data_type.rollup_cls}"
        )

        # Verify DataPoint payload mapping
        if data_type.payload_cls is not None:
            assert field_name in dp_props, (
                f"api.{attr_name} ({field_name}) defines payload_cls "
                f"{data_type.payload_cls.__name__}, but '{field_name}' is not in DataPoint"
            )
            expected_schema = CLASS_TO_SCHEMA[data_type.payload_cls]
            assert dp_props[field_name].get("$ref") == expected_schema, (
                f"api.{attr_name} ({field_name}) payload_cls maps to '{expected_schema}', "
                f"but DataPoint.{field_name} references '{dp_props[field_name].get('$ref')}'"
            )
        else:
            assert field_name not in dp_props, (
                f"api.{attr_name} ({field_name}) has payload_cls=None, "
                f"but '{field_name}' exists in DataPoint"
            )

        # Verify RollupDataPoint / DailyRollupDataPoint mapping
        if data_type.rollup_cls is not None:
            expected_rollup_schema = CLASS_TO_SCHEMA[data_type.rollup_cls]
            if field_name in all_rollup_props:
                assert (
                    all_rollup_props[field_name].get("$ref") == expected_rollup_schema
                ), (
                    f"api.{attr_name} ({field_name}) rollup_cls maps to '{expected_rollup_schema}', "
                    f"but discovery rollup references '{all_rollup_props[field_name].get('$ref')}'"
                )
            else:
                # Some daily data types (e.g. dailyRestingHeartRate, dailyHeartRateVariability)
                # roll up into a separately named personal-range field.
                assert expected_rollup_schema in all_rollup_refs, (
                    f"api.{attr_name} ({field_name}) rollup_cls maps to '{expected_rollup_schema}', "
                    f"which is not referenced by RollupDataPoint or DailyRollupDataPoint"
                )
        else:
            assert field_name not in all_rollup_props, (
                f"api.{attr_name} ({field_name}) is not a RollupDataPointSubApi, "
                f"but '{field_name}' is supported in discovery rollup schemas"
            )

    # Verify all discovery DataPoint types are exposed on GoogleHealthApi (unless allowlisted)
    missing_data_types = set(dp_props) - exposed_field_names
    unexpected_missing_types = missing_data_types - KNOWN_UNIMPLEMENTED_DATA_TYPES
    assert not unexpected_missing_types, (
        f"Discovery DataPoint types not exposed on GoogleHealthApi: "
        f"{sorted(unexpected_missing_types)}"
    )
    stale_unimplemented = KNOWN_UNIMPLEMENTED_DATA_TYPES - missing_data_types
    assert not stale_unimplemented, (
        f"KNOWN_UNIMPLEMENTED_DATA_TYPES has stale entries: {sorted(stale_unimplemented)}"
    )
