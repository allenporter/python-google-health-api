"""Tests for Google Health API data model registry, strategies, and helpers."""

from datetime import UTC, date, datetime, time, timedelta, timezone

import pytest
from mashumaro.exceptions import InvalidFieldValue

from google_health_api import model
from google_health_api.model import (
    DATATYPES,
    ActiveMinutes,
    ActiveMinutesActivityLevel,
    ActiveMinutesRollupValue,
    ActivityLevel,
    ActivityLevelRollupValue,
    ActivityLevelType,
    Bmi,
    CivilDateTime,
    DailySleepTemperatureDerivations,
    Date,
    Exercise,
    ExerciseType,
    Height,
    MobilityMetrics,
    ObservationSampleTime,
    SedentaryPeriodRollupValue,
    SleepStage,
    SleepStageType,
    SleepSummary,
    SplitSummary,
    StageSummary,
    Subscriber,
    TimeInHeartRateZoneRollupValue,
    TimeInHeartRateZones,
    TimeOfDay,
    Weight,
)
from google_health_api.model.base import (
    DataPoint,
    ProtobufDurationStrategy,
    ProtobufTimestampStrategy,
)


def test_datatype_mapping() -> None:
    """Test that DATATYPES resolves standard kebab-case keys to DataType objects."""
    assert DATATYPES.get("steps") is model.STEPS
    assert DATATYPES.get("weight") is model.WEIGHT
    assert DATATYPES.get("active-energy-burned") is model.ACTIVE_ENERGY_BURNED


def test_datapoint_from_api_dict_rollup_only_raises() -> None:
    """Test DataPoint.from_api_dict raises TypeError for rollup-only DataType."""
    with pytest.raises(TypeError, match="does not support data points"):
        DataPoint.from_api_dict(model.TOTAL_CALORIES, {"totalCalories": {}})


def test_sleep_in_progress() -> None:
    """Test deserialization and properties of an in-progress sleep session."""
    raw_payload = {
        "interval": {
            "startTime": "2026-08-03T01:00:00Z",
        }
    }
    sleep = model.Sleep.from_dict(raw_payload)
    assert sleep.start_time == datetime(2026, 8, 3, 1, 0, tzinfo=UTC)
    assert sleep.end_time is None
    assert sleep.is_in_progress is True

    # Completed session
    completed_payload = {
        "interval": {
            "startTime": "2026-08-02T23:00:00Z",
            "endTime": "2026-08-03T07:00:00Z",
        }
    }
    completed_sleep = model.Sleep.from_dict(completed_payload)
    assert completed_sleep.end_time == datetime(2026, 8, 3, 7, 0, tzinfo=UTC)
    assert completed_sleep.is_in_progress is False

    # Empty interval
    empty_sleep = model.Sleep()
    assert empty_sleep.start_time is None
    assert empty_sleep.end_time is None
    assert empty_sleep.is_in_progress is False


@pytest.mark.parametrize(
    ("raw", "expected_td", "expected_serialized"),
    [
        ("0s", timedelta(0), "0s"),
        ("3600s", timedelta(hours=1), "3600s"),
        ("-25200s", timedelta(hours=-7), "-25200s"),
        ("0.25s", timedelta(milliseconds=250), "0.250s"),
        ("-0.500s", timedelta(milliseconds=-500), "-0.500s"),
        ("1.0005s", timedelta(seconds=1, microseconds=500), "1.000500s"),
        ("-1.000500s", -timedelta(seconds=1, microseconds=500), "-1.000500s"),
        ("2.000001999s", timedelta(seconds=2, microseconds=1), "2.000001s"),
    ],
)
def test_protobuf_duration_strategy(
    raw: str, expected_td: timedelta, expected_serialized: str
) -> None:
    """Test ProtobufDurationStrategy deserialize and canonical serialize formatting."""
    strategy = ProtobufDurationStrategy()
    parsed = strategy.deserialize(raw)
    assert parsed == expected_td
    assert strategy.serialize(parsed) == expected_serialized


@pytest.mark.parametrize("bad_value", ["3600", "+00:00", "10ms", "", 123])
def test_protobuf_duration_strategy_invalid(bad_value: object) -> None:
    """Test ProtobufDurationStrategy rejects malformed duration values."""
    strategy = ProtobufDurationStrategy()
    with pytest.raises(ValueError, match="Invalid protobuf duration"):
        strategy.deserialize(bad_value)


@pytest.mark.parametrize(
    ("raw", "expected_dt", "expected_serialized"),
    [
        (
            "2026-06-22T08:00:00Z",
            datetime(2026, 6, 22, 8, 0, tzinfo=UTC),
            "2026-06-22T08:00:00Z",
        ),
        (
            "2026-06-22T03:00:00-05:00",
            datetime(2026, 6, 22, 8, 0, tzinfo=UTC),
            "2026-06-22T08:00:00Z",
        ),
        (
            "2026-06-22T08:00:00.25Z",
            datetime(2026, 6, 22, 8, 0, 0, 250_000, tzinfo=UTC),
            "2026-06-22T08:00:00.250Z",
        ),
        (
            "2026-06-22T08:00:00.0005Z",
            datetime(2026, 6, 22, 8, 0, 0, 500, tzinfo=UTC),
            "2026-06-22T08:00:00.000500Z",
        ),
    ],
)
def test_protobuf_timestamp_strategy(
    raw: str, expected_dt: datetime, expected_serialized: str
) -> None:
    """Test ProtobufTimestampStrategy RFC 3339 parsing and Z-normalized formatting."""
    strategy = ProtobufTimestampStrategy()
    parsed = strategy.deserialize(raw)
    assert parsed == expected_dt
    assert parsed.tzinfo == UTC
    assert strategy.serialize(parsed) == expected_serialized


def test_protobuf_timestamp_strategy_naive_and_invalid_rejected() -> None:
    """Test naive datetime serialization and invalid string deserialization rejection."""
    strategy = ProtobufTimestampStrategy()
    with pytest.raises(ValueError, match="Protobuf timestamp must be timezone-aware"):
        strategy.serialize(datetime(2026, 6, 22, 8, 0))

    with pytest.raises(ValueError, match="Protobuf timestamp missing timezone offset"):
        strategy.deserialize("2026-06-22T08:00:00")

    with pytest.raises(ValueError, match="Invalid protobuf timestamp"):
        strategy.deserialize("2026-06-22")

    with pytest.raises(ValueError, match="Invalid protobuf timestamp"):
        strategy.deserialize(12345)


def test_rollup_and_exercise_duration_models() -> None:
    """Test rollup and exercise models deserialize/serialize durations as timedelta."""
    sedentary = SedentaryPeriodRollupValue.from_dict({"durationSum": "5400s"})
    assert sedentary.duration_sum == timedelta(minutes=90)
    assert sedentary.to_dict() == {"durationSum": "5400s"}

    activity_rollup = ActivityLevelRollupValue.from_dict(
        {
            "activityLevelRollupsByActivityLevelType": [
                {"activityLevelType": "SEDENTARY", "totalDuration": "3600s"},
                {"activityLevelType": "MODERATELY_ACTIVE", "totalDuration": "1800s"},
            ]
        }
    )
    assert len(activity_rollup.activity_level_rollups_by_activity_level_type) == 2
    assert activity_rollup.activity_level_rollups_by_activity_level_type[
        0
    ].total_duration == timedelta(hours=1)

    hr_zone_rollup = TimeInHeartRateZoneRollupValue.from_dict(
        {
            "timeInHeartRateZones": [
                {"heartRateZone": "VIGOROUS", "duration": "900s"},
            ]
        }
    )
    assert hr_zone_rollup.time_in_heart_rate_zones[0].duration == timedelta(minutes=15)

    zones = TimeInHeartRateZones.from_dict(
        {
            "lightTime": "600s",
            "moderateTime": "1200s",
            "vigorousTime": "300s",
            "peakTime": "60s",
        }
    )
    assert zones.light_time == timedelta(minutes=10)
    assert zones.moderate_time == timedelta(minutes=20)
    assert zones.vigorous_time == timedelta(minutes=5)
    assert zones.peak_time == timedelta(minutes=1)

    mobility = MobilityMetrics.from_dict({"avgGroundContactTimeDuration": "0.245s"})
    assert mobility.avg_ground_contact_time_duration == timedelta(milliseconds=245)
    assert mobility.to_dict()["avgGroundContactTimeDuration"] == "0.245s"

    split = SplitSummary.from_dict(
        {
            "startTime": "2026-06-22T08:00:00Z",
            "endTime": "2026-06-22T08:05:00Z",
            "startUtcOffset": "-25200s",
            "endUtcOffset": "-25200s",
            "activeDuration": "295s",
            "splitType": "MANUAL",
            "metricsSummary": {},
        }
    )
    assert split.start_time == datetime(2026, 6, 22, 8, 0, tzinfo=UTC)
    assert split.start_utc_offset == timedelta(hours=-7)
    assert split.active_duration == timedelta(seconds=295)

    subscriber = Subscriber.from_dict(
        {
            "name": "projects/p/subscribers/s",
            "endpointUri": "https://example.com/webhook",
            "endpointAuthorization": {"secretSet": True},
            "createTime": "2026-06-22T08:00:00Z",
            "updateTime": "2026-06-22T09:30:00Z",
        }
    )
    assert subscriber.create_time == datetime(2026, 6, 22, 8, 0, tzinfo=UTC)
    assert subscriber.update_time == datetime(2026, 6, 22, 9, 30, tzinfo=UTC)

    with pytest.raises(InvalidFieldValue):
        SedentaryPeriodRollupValue.from_dict({"durationSum": "not-a-duration"})


def test_date_time_and_civil_datetime_helpers() -> None:
    """Test stdlib conversion helpers on Date, TimeOfDay, and CivilDateTime."""
    # Date
    d = Date.from_date(date(2026, 6, 22))
    assert d == Date(year=2026, month=6, day=22)
    assert d.to_date() == date(2026, 6, 22)
    assert Date(year=2026, month=6, day=None).to_date() is None
    assert Date(year=0, month=6, day=22).to_date() is None
    assert Date(year=2026, month=6, day=0).to_date() is None

    # TimeOfDay
    tod = TimeOfDay.from_time(time(14, 30, 15, 250_000))
    assert tod == TimeOfDay(hours=14, minutes=30, seconds=15, nanos=250_000_000)
    assert tod.to_time() == time(14, 30, 15, 250_000)
    assert TimeOfDay(hours=8).to_time() == time(8, 0, 0)
    assert TimeOfDay().to_time() == time(0, 0, 0)

    # CivilDateTime from/to date
    civil_date_only = CivilDateTime.from_date(date(2026, 6, 22))
    assert civil_date_only.to_date() == date(2026, 6, 22)
    assert civil_date_only.to_datetime() == datetime(2026, 6, 22, 0, 0)
    assert civil_date_only.to_datetime(tzinfo=UTC) == datetime(
        2026, 6, 22, 0, 0, tzinfo=UTC
    )

    # CivilDateTime from/to datetime
    tz_minus_5 = timezone(timedelta(hours=-5))
    civil_dt = CivilDateTime.from_datetime(
        datetime(2026, 6, 22, 14, 30, 15, 500, tzinfo=tz_minus_5)
    )
    assert civil_dt.to_date() == date(2026, 6, 22)
    assert civil_dt.to_datetime() == datetime(2026, 6, 22, 14, 30, 15, 500)
    assert civil_dt.to_datetime(tzinfo=tz_minus_5) == datetime(
        2026, 6, 22, 14, 30, 15, 500, tzinfo=tz_minus_5
    )

    # Partial/empty CivilDateTime
    assert CivilDateTime().to_date() is None
    assert CivilDateTime().to_datetime() is None


def test_bmi_from_measurements() -> None:
    """Test Bmi.from_measurements computes BMI and preserves sample time."""
    sample_time = ObservationSampleTime(
        physical_time=datetime(2026, 7, 18, 12, 0, tzinfo=UTC)
    )
    weight = Weight(weight_grams=82400.0, sample_time=sample_time)
    height = Height(
        height_millimeters=1850,
        sample_time=ObservationSampleTime(
            physical_time=datetime(2025, 12, 14, 0, 0, tzinfo=UTC)
        ),
    )

    bmi = Bmi.from_measurements(weight, height)
    assert bmi.bmi == 24.08
    assert bmi.weight_grams == 82400.0
    assert bmi.height_millimeters == 1850
    assert bmi.sample_time == sample_time
    assert bmi.start_time == datetime(2026, 7, 18, 12, 0, tzinfo=UTC)
    assert bmi.end_time == datetime(2026, 7, 18, 12, 0, tzinfo=UTC)

    with pytest.raises(ValueError, match="height_millimeters must be positive"):
        Bmi.from_measurements(
            weight,
            Height(height_millimeters=0, sample_time=sample_time),
        )


@pytest.mark.parametrize(
    ("nightly", "baseline", "expected"),
    [
        (36.2, 36.0, 0.2),
        (35.7, 36.0, -0.3),
        (36.0, 36.0, 0.0),
        (36.2, 0.0, 36.2),
        (36.2, None, None),
    ],
)
def test_daily_sleep_temperature_variation(
    nightly: float, baseline: float | None, expected: float | None
) -> None:
    """Test nightly_temperature_variation_celsius handles variation and missing baseline."""
    derivations = DailySleepTemperatureDerivations(
        date=Date(year=2026, month=6, day=22),
        nightly_temperature_celsius=nightly,
        baseline_temperature_celsius=baseline,
    )
    assert derivations.nightly_temperature_variation_celsius == expected


def test_activity_level_enums_and_rollup_helpers() -> None:
    """Test ActiveMinutesActivityLevel, ActivityLevelType, and rollup accessors."""
    active_minutes = ActiveMinutes.from_dict(
        {
            "interval": {
                "startTime": "2026-06-22T08:00:00Z",
                "endTime": "2026-06-22T08:15:00Z",
            },
            "activeMinutesByActivityLevel": [
                {"activityLevel": "LIGHT", "activeMinutes": 10},
                {"activityLevel": "FUTURE_LEVEL", "activeMinutes": 5},
            ],
        }
    )
    assert (
        active_minutes.active_minutes_by_activity_level[0].activity_level
        is ActiveMinutesActivityLevel.LIGHT
    )
    assert (
        active_minutes.active_minutes_by_activity_level[1].activity_level
        == "FUTURE_LEVEL"
    )

    am_rollup = ActiveMinutesRollupValue.from_dict(
        {
            "activeMinutesRollupByActivityLevel": [
                {"activityLevel": "LIGHT", "activeMinutesSum": "42"},
                {"activityLevel": "MODERATE", "activeMinutesSum": "18"},
            ]
        }
    )
    assert (
        am_rollup.active_minutes_rollup_by_activity_level[0].activity_level
        is ActiveMinutesActivityLevel.LIGHT
    )
    assert am_rollup.to_dict() == {
        "activeMinutesRollupByActivityLevel": [
            {"activityLevel": "LIGHT", "activeMinutesSum": 42},
            {"activityLevel": "MODERATE", "activeMinutesSum": 18},
        ]
    }
    assert am_rollup.light_minutes == 42
    assert am_rollup.moderate_minutes == 18
    assert am_rollup.vigorous_minutes is None
    assert am_rollup.active_minutes_for_level(ActiveMinutesActivityLevel.LIGHT) == 42
    assert am_rollup.active_minutes_for_level("MODERATE") == 18

    activity_level = ActivityLevel.from_dict(
        {
            "interval": {
                "startTime": "2026-06-22T08:00:00Z",
                "endTime": "2026-06-22T08:01:00Z",
            },
            "activityLevelType": "VERY_ACTIVE",
        }
    )
    assert activity_level.activity_level_type is ActivityLevelType.VERY_ACTIVE
    assert activity_level.to_dict()["activityLevelType"] == "VERY_ACTIVE"

    al_rollup = ActivityLevelRollupValue.from_dict(
        {
            "activityLevelRollupsByActivityLevelType": [
                {"activityLevelType": "SEDENTARY", "totalDuration": "3600s"},
                {"activityLevelType": "LIGHTLY_ACTIVE", "totalDuration": "1800s"},
                {"activityLevelType": "MODERATELY_ACTIVE", "totalDuration": "900s"},
                {"activityLevelType": "FUTURE_TYPE", "totalDuration": "60s"},
            ]
        }
    )
    assert (
        al_rollup.activity_level_rollups_by_activity_level_type[0].activity_level_type
        is ActivityLevelType.SEDENTARY
    )
    assert (
        al_rollup.activity_level_rollups_by_activity_level_type[3].activity_level_type
        == "FUTURE_TYPE"
    )
    assert al_rollup.sedentary_duration == timedelta(hours=1)
    assert al_rollup.lightly_active_duration == timedelta(minutes=30)
    assert al_rollup.moderately_active_duration == timedelta(minutes=15)
    assert al_rollup.very_active_duration is None
    assert al_rollup.duration_for_type(ActivityLevelType.SEDENTARY) == timedelta(
        hours=1
    )
    assert al_rollup.duration_for_type("FUTURE_TYPE") == timedelta(minutes=1)


def test_sleep_stage_type_and_summary_helpers() -> None:
    """Test SleepStageType enum deserialization and SleepSummary helpers."""
    stage = SleepStage.from_dict(
        {
            "startTime": "2026-06-22T01:00:00Z",
            "endTime": "2026-06-22T02:00:00Z",
            "startUtcOffset": "0s",
            "endUtcOffset": "0s",
            "type": "REM",
        }
    )
    assert stage.type is SleepStageType.REM
    assert stage.to_dict()["type"] == "REM"

    unknown_stage = SleepStage.from_dict(
        {
            "startTime": "2026-06-22T02:00:00Z",
            "endTime": "2026-06-22T02:30:00Z",
            "startUtcOffset": "0s",
            "endUtcOffset": "0s",
            "type": "FUTURE_STAGE",
        }
    )
    assert unknown_stage.type == "FUTURE_STAGE"

    summary = SleepSummary.from_dict(
        {
            "minutesAsleep": "420",
            "minutesInSleepPeriod": "450",
            "minutesAwake": "30",
            "stagesSummary": [
                {"type": "AWAKE", "minutes": "30", "count": "3"},
                {"type": "LIGHT", "minutes": "220", "count": "12"},
                {"type": "DEEP", "minutes": "100", "count": "4"},
                {"type": "REM", "minutes": "100", "count": "5"},
            ],
        }
    )
    assert summary.stages_summary is not None
    assert summary.stages_summary[0].type is SleepStageType.AWAKE
    assert summary.stage_summary(SleepStageType.REM) == StageSummary(
        type=SleepStageType.REM, minutes=100, count=5
    )
    assert summary.stage_summary(SleepStageType.RESTLESS) is None
    assert summary.awake_count == 3
    assert summary.efficiency == 93

    # Stages summary present with no AWAKE stage or omitted proto3 zero count yields 0
    no_awake_summary = SleepSummary(
        minutes_asleep=60,
        minutes_in_sleep_period=60,
        stages_summary=[StageSummary(type=SleepStageType.ASLEEP, minutes=60, count=1)],
    )
    assert no_awake_summary.awake_count == 0
    assert no_awake_summary.efficiency == 100

    omitted_count_summary = SleepSummary(
        stages_summary=[StageSummary(type=SleepStageType.AWAKE, minutes=0, count=None)]
    )
    assert omitted_count_summary.awake_count == 0

    # Zero minutes asleep with positive period yields 0% efficiency
    zero_asleep = SleepSummary(minutes_asleep=0, minutes_in_sleep_period=60)
    assert zero_asleep.efficiency == 0

    # Over-100% ratios are clamped to 100
    assert SleepSummary(minutes_asleep=70, minutes_in_sleep_period=60).efficiency == 100

    # Missing or invalid values return None
    empty_summary = SleepSummary()
    assert empty_summary.stage_summary(SleepStageType.AWAKE) is None
    assert empty_summary.awake_count is None
    assert empty_summary.efficiency is None
    assert SleepSummary(stages_summary=[]).awake_count is None
    assert (
        SleepSummary(minutes_asleep=100, minutes_in_sleep_period=0).efficiency is None
    )
    assert (
        SleepSummary(minutes_asleep=100, minutes_in_sleep_period=-10).efficiency is None
    )
    assert (
        SleepSummary(minutes_asleep=-5, minutes_in_sleep_period=60).efficiency is None
    )


def test_exercise_type_and_helpers() -> None:
    """Test ExerciseType enum, optional fields, is_in_progress, and duration."""
    # Minimal / in-progress session omitting displayName and metricsSummary
    in_progress = Exercise.from_dict(
        {
            "interval": {"startTime": "2026-08-03T08:00:00Z"},
            "exerciseType": "RUNNING",
        }
    )
    assert in_progress.exercise_type is ExerciseType.RUNNING
    assert in_progress.display_name is None
    assert in_progress.metrics_summary is None
    assert in_progress.start_time == datetime(2026, 8, 3, 8, 0, tzinfo=UTC)
    assert in_progress.end_time is None
    assert in_progress.is_in_progress is True
    assert in_progress.duration is None
    assert in_progress.to_dict()["exerciseType"] == "RUNNING"

    # In-progress session with explicit activeDuration
    in_progress_active = Exercise.from_dict(
        {
            "interval": {"startTime": "2026-08-03T08:00:00Z"},
            "exerciseType": "WALKING",
            "activeDuration": "900s",
        }
    )
    assert in_progress_active.is_in_progress is True
    assert in_progress_active.duration == timedelta(minutes=15)

    # Finished session without activeDuration falls back to end_time - start_time
    finished_fallback = Exercise.from_dict(
        {
            "interval": {
                "startTime": "2026-08-03T08:00:00Z",
                "endTime": "2026-08-03T09:00:00Z",
            },
            "exerciseType": "HIKING",
        }
    )
    assert finished_fallback.is_in_progress is False
    assert finished_fallback.duration == timedelta(hours=1)

    # Finished session with activeDuration prefers activeDuration (including 0s)
    finished_active = Exercise.from_dict(
        {
            "interval": {
                "startTime": "2026-08-03T08:00:00Z",
                "endTime": "2026-08-03T09:00:00Z",
            },
            "exerciseType": "BIKING",
            "activeDuration": "2700s",
        }
    )
    assert finished_active.is_in_progress is False
    assert finished_active.duration == timedelta(minutes=45)

    finished_zero_active = Exercise.from_dict(
        {
            "interval": {
                "startTime": "2026-08-03T08:00:00Z",
                "endTime": "2026-08-03T09:00:00Z",
            },
            "exerciseType": "YOGA",
            "activeDuration": "0s",
        }
    )
    assert finished_zero_active.duration == timedelta(0)

    # Unknown future exerciseType maps gracefully to EXERCISE_TYPE_UNSPECIFIED
    unknown = Exercise.from_dict(
        {
            "interval": {
                "startTime": "2026-08-03T08:00:00Z",
                "endTime": "2026-08-03T08:30:00Z",
            },
            "exerciseType": "FUTURE_EXERCISE",
        }
    )
    assert unknown.exercise_type is ExerciseType.EXERCISE_TYPE_UNSPECIFIED
    assert unknown.to_dict()["exerciseType"] == "EXERCISE_TYPE_UNSPECIFIED"
    assert ExerciseType("FUTURE_EXERCISE") is ExerciseType.EXERCISE_TYPE_UNSPECIFIED
    with pytest.raises(ValueError):
        ExerciseType(123)  # type: ignore[arg-type]
