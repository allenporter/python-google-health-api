"""Sleep data models for Google Health API."""

import datetime as dt
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Self

from mashumaro import DataClassDictMixin, field_options
from mashumaro.config import BaseConfig

from ..const import HealthApiScope
from .base import DataType, ModelConfig
from .profile import Date


@dataclass
class TimeOfDay(DataClassDictMixin):
    """Represents a time of day."""

    hours: int | None = None
    minutes: int | None = None
    seconds: int | None = None
    nanos: int | None = None

    @classmethod
    def from_time(cls, value: dt.time) -> Self:
        """Create a TimeOfDay from a standard library time object."""
        return cls(
            hours=value.hour,
            minutes=value.minute,
            seconds=value.second,
            nanos=value.microsecond * 1000,
        )

    def to_time(self) -> dt.time:
        """Convert to a standard library time object (omitted fields default to 0)."""
        return dt.time(
            hour=self.hours or 0,
            minute=self.minutes or 0,
            second=self.seconds or 0,
            microsecond=(self.nanos or 0) // 1000,
        )

    class Config(BaseConfig):
        serialize_by_alias = True


@dataclass
class CivilDateTime(DataClassDictMixin):
    """Civil time representation similar to google.type.DateTime."""

    date: Date | None = None
    time: TimeOfDay | None = None

    def __post_init__(self) -> None:
        """Clear time if it contains only nulls."""
        if self.time and (
            self.time.hours is None
            and self.time.minutes is None
            and self.time.seconds is None
            and self.time.nanos is None
        ):
            self.time = None

    @classmethod
    def from_date(cls, value: dt.date) -> Self:
        """Create a date-only CivilDateTime from a standard library date object."""
        return cls(date=Date.from_date(value))

    @classmethod
    def from_datetime(cls, value: dt.datetime) -> Self:
        """Create a CivilDateTime from a standard library datetime object."""
        return cls(
            date=Date.from_date(value.date()),
            time=TimeOfDay.from_time(value.time()),
        )

    def to_date(self) -> dt.date | None:
        """Return the calendar date portion as a standard library date."""
        return self.date.to_date() if self.date else None

    def to_datetime(self, tzinfo: dt.tzinfo | None = None) -> dt.datetime | None:
        """Convert to a standard library datetime (defaults time to midnight if omitted)."""
        if self.date is None or (d := self.date.to_date()) is None:
            return None
        t = self.time.to_time() if self.time else dt.time()
        return dt.datetime.combine(d, t, tzinfo=tzinfo)

    class Config(BaseConfig):
        serialize_by_alias = True
        omit_none = True


@dataclass
class CivilTimeInterval(DataClassDictMixin):
    """Counterpart of google.type.Interval, but using CivilDateTime."""

    start: CivilDateTime
    end: CivilDateTime

    class Config(BaseConfig):
        serialize_by_alias = True


@dataclass
class DailyRollUpDataPointsRequest(DataClassDictMixin):
    """Request to roll up data points by civil time intervals."""

    range: CivilTimeInterval
    window_size_days: int | None = field(
        metadata=field_options(alias="windowSizeDays"), default=None
    )
    page_size: int | None = field(
        metadata=field_options(alias="pageSize"), default=None
    )
    data_source_family: str | None = field(
        metadata=field_options(alias="dataSourceFamily"), default=None
    )
    page_token: str | None = field(
        metadata=field_options(alias="pageToken"), default=None
    )

    class Config(BaseConfig):
        serialize_by_alias = True


@dataclass
class SessionTimeInterval(DataClassDictMixin):
    """Represents a time interval of session data point."""

    start_time: dt.datetime = field(metadata=field_options(alias="startTime"))
    end_time: dt.datetime | None = field(
        metadata=field_options(alias="endTime"), default=None
    )
    start_utc_offset: dt.timedelta | None = field(
        metadata=field_options(alias="startUtcOffset"), default=None
    )
    end_utc_offset: dt.timedelta | None = field(
        metadata=field_options(alias="endUtcOffset"), default=None
    )
    civil_start_time: CivilDateTime | None = field(
        metadata=field_options(alias="civilStartTime"), default=None
    )
    civil_end_time: CivilDateTime | None = field(
        metadata=field_options(alias="civilEndTime"), default=None
    )

    class Config(ModelConfig):
        pass


@dataclass
class OutOfBedSegment(DataClassDictMixin):
    """A time interval to represent an out-of-bed segment."""

    start_time: dt.datetime = field(metadata=field_options(alias="startTime"))
    end_time: dt.datetime | None = field(
        metadata=field_options(alias="endTime"), default=None
    )
    start_utc_offset: dt.timedelta | None = field(
        metadata=field_options(alias="startUtcOffset"), default=None
    )
    end_utc_offset: dt.timedelta | None = field(
        metadata=field_options(alias="endUtcOffset"), default=None
    )

    class Config(ModelConfig):
        pass


class SleepStageType(StrEnum):
    """Sleep stage classification types."""

    SLEEP_STAGE_TYPE_UNSPECIFIED = "SLEEP_STAGE_TYPE_UNSPECIFIED"
    AWAKE = "AWAKE"
    LIGHT = "LIGHT"
    DEEP = "DEEP"
    REM = "REM"
    ASLEEP = "ASLEEP"
    RESTLESS = "RESTLESS"


@dataclass
class StageSummary(DataClassDictMixin):
    """Total duration and segment count for a stage."""

    type: SleepStageType | str | None = None
    minutes: int | None = None
    count: int | None = None

    class Config(BaseConfig):
        serialize_by_alias = True


@dataclass
class SleepSummary(DataClassDictMixin):
    """Sleep summary: metrics and stages summary."""

    minutes_to_fall_asleep: int | None = field(
        metadata=field_options(alias="minutesToFallAsleep"), default=None
    )
    minutes_after_wake_up: int | None = field(
        metadata=field_options(alias="minutesAfterWakeUp"), default=None
    )
    minutes_asleep: int | None = field(
        metadata=field_options(alias="minutesAsleep"), default=None
    )
    minutes_in_sleep_period: int | None = field(
        metadata=field_options(alias="minutesInSleepPeriod"), default=None
    )
    minutes_awake: int | None = field(
        metadata=field_options(alias="minutesAwake"), default=None
    )
    stages_summary: list[StageSummary] | None = field(
        metadata=field_options(alias="stagesSummary"), default=None
    )

    def stage_summary(self, stage_type: SleepStageType | str) -> StageSummary | None:
        """Return the StageSummary entry for a specific sleep stage type."""
        if not self.stages_summary:
            return None
        for stage in self.stages_summary:
            if stage.type == stage_type:
                return stage
        return None

    @property
    def awake_count(self) -> int | None:
        """Return the number of awake segments from stages_summary.

        Returns 0 when stages_summary is populated without an AWAKE entry (or
        with an omitted proto3 zero count), and None when stages_summary is
        absent or empty.
        """
        if not self.stages_summary:
            return None
        if (awake := self.stage_summary(SleepStageType.AWAKE)) is not None:
            return awake.count or 0
        return 0

    @property
    def efficiency(self) -> int | None:
        """Return computed sleep efficiency percentage (0-100).

        Computed as round((minutes_asleep / minutes_in_sleep_period) * 100),
        clamped to [0, 100]. Returns None if either value is missing or invalid.
        """
        if (
            self.minutes_asleep is None
            or self.minutes_asleep < 0
            or self.minutes_in_sleep_period is None
            or self.minutes_in_sleep_period <= 0
        ):
            return None
        return min(
            100, round((self.minutes_asleep / self.minutes_in_sleep_period) * 100)
        )

    class Config(BaseConfig):
        serialize_by_alias = True


@dataclass
class SleepStage(DataClassDictMixin):
    """A sleep stage segment."""

    start_time: dt.datetime = field(metadata=field_options(alias="startTime"))
    start_utc_offset: dt.timedelta = field(
        metadata=field_options(alias="startUtcOffset")
    )
    end_utc_offset: dt.timedelta = field(metadata=field_options(alias="endUtcOffset"))
    type: SleepStageType | str = field(metadata=field_options(alias="type"))
    end_time: dt.datetime | None = field(
        metadata=field_options(alias="endTime"), default=None
    )
    create_time: dt.datetime | None = field(
        metadata=field_options(alias="createTime"), default=None
    )
    update_time: dt.datetime | None = field(
        metadata=field_options(alias="updateTime"), default=None
    )

    class Config(ModelConfig):
        pass


@dataclass
class SleepMetadata(DataClassDictMixin):
    """Additional information about how the sleep was processed."""

    nap: bool | None = None
    external_id: str | None = field(
        metadata=field_options(alias="externalId"), default=None
    )
    stages_status: str | None = field(
        metadata=field_options(alias="stagesStatus"), default=None
    )
    manually_edited: bool | None = field(
        metadata=field_options(alias="manuallyEdited"), default=None
    )
    processed: bool | None = None

    class Config(BaseConfig):
        serialize_by_alias = True


@dataclass
class Sleep(DataClassDictMixin):
    """A sleep session possibly including stages."""

    interval: SessionTimeInterval | None = None
    create_time: dt.datetime | None = field(
        metadata=field_options(alias="createTime"), default=None
    )
    out_of_bed_segments: list[OutOfBedSegment] | None = field(
        metadata=field_options(alias="outOfBedSegments"), default=None
    )
    summary: SleepSummary | None = None
    update_time: dt.datetime | None = field(
        metadata=field_options(alias="updateTime"), default=None
    )
    stages: list[SleepStage] | None = None
    type: str | None = None
    metadata: SleepMetadata | None = None

    @property
    def start_time(self) -> dt.datetime | None:
        """Return the start time of the interval."""
        return self.interval.start_time if self.interval else None

    @property
    def end_time(self) -> dt.datetime | None:
        """Return the end time of the interval."""
        return self.interval.end_time if self.interval else None

    @property
    def is_in_progress(self) -> bool:
        """Return True if the sleep session is currently active (in progress)."""
        return self.interval is not None and self.interval.end_time is None

    class Config(ModelConfig):
        pass


SLEEP = DataType(
    "sleep",
    "sleep",
    Sleep,
    "sleep.interval.start_time",
    read_scopes=[HealthApiScope.SLEEP_READ],
    write_scopes=[HealthApiScope.SLEEP_WRITE],
)


@dataclass
class DailySleepTemperatureDerivations(DataClassDictMixin):
    """Provides derived sleep temperature values."""

    date: Date
    nightly_temperature_celsius: float = field(
        metadata=field_options(alias="nightlyTemperatureCelsius")
    )
    baseline_temperature_celsius: float | None = field(
        metadata=field_options(alias="baselineTemperatureCelsius"), default=None
    )
    relative_nightly_stddev_30d_celsius: float | None = field(
        metadata=field_options(alias="relativeNightlyStddev30dCelsius"), default=None
    )

    @property
    def nightly_temperature_variation_celsius(self) -> float | None:
        """Return the nightly temperature variation from baseline in Celsius."""
        if self.baseline_temperature_celsius is None:
            return None
        return round(
            self.nightly_temperature_celsius - self.baseline_temperature_celsius, 4
        )

    class Config(BaseConfig):
        serialize_by_alias = True


DAILY_SLEEP_TEMPERATURE_DERIVATIONS = DataType(
    "daily-sleep-temperature-derivations",
    "dailySleepTemperatureDerivations",
    DailySleepTemperatureDerivations,
    "daily_sleep_temperature_derivations.date",
    read_scopes=[HealthApiScope.SLEEP_READ],
    write_scopes=[HealthApiScope.SLEEP_WRITE],
)
