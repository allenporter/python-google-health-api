"""Exercise data models for Google Health API."""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import StrEnum

from mashumaro import DataClassDictMixin, field_options
from mashumaro.config import BaseConfig

from ..const import HealthApiScope
from .base import DataType, ModelConfig
from .sleep import SessionTimeInterval


@dataclass
class ExerciseMetadata(DataClassDictMixin):
    """Additional exercise metadata."""

    pool_length_millimeters: int | None = field(
        metadata=field_options(alias="poolLengthMillimeters"), default=None
    )
    has_gps: bool | None = field(metadata=field_options(alias="hasGps"), default=None)

    class Config(BaseConfig):
        serialize_by_alias = True


@dataclass
class TimeInHeartRateZones(DataClassDictMixin):
    """Time spent in each heart rate zone."""

    light_time: timedelta | None = field(
        metadata=field_options(alias="lightTime"), default=None
    )
    moderate_time: timedelta | None = field(
        metadata=field_options(alias="moderateTime"), default=None
    )
    vigorous_time: timedelta | None = field(
        metadata=field_options(alias="vigorousTime"), default=None
    )
    peak_time: timedelta | None = field(
        metadata=field_options(alias="peakTime"), default=None
    )

    class Config(ModelConfig):
        pass


@dataclass
class MobilityMetrics(DataClassDictMixin):
    """Mobility workouts specific metrics."""

    avg_ground_contact_time_duration: timedelta | None = field(
        metadata=field_options(alias="avgGroundContactTimeDuration"), default=None
    )
    avg_vertical_ratio: float | None = field(
        metadata=field_options(alias="avgVerticalRatio"), default=None
    )
    avg_cadence_steps_per_minute: float | None = field(
        metadata=field_options(alias="avgCadenceStepsPerMinute"), default=None
    )
    avg_stride_length_millimeters: int | None = field(
        metadata=field_options(alias="avgStrideLengthMillimeters"), default=None
    )
    avg_vertical_oscillation_millimeters: int | None = field(
        metadata=field_options(alias="avgVerticalOscillationMillimeters"), default=None
    )

    class Config(ModelConfig):
        pass


@dataclass
class MetricsSummary(DataClassDictMixin):
    """Summary metrics for an exercise."""

    active_zone_minutes: int | None = field(
        metadata=field_options(alias="activeZoneMinutes"), default=None
    )
    average_heart_rate_beats_per_minute: int | None = field(
        metadata=field_options(alias="averageHeartRateBeatsPerMinute"), default=None
    )
    elevation_gain_millimeters: float | None = field(
        metadata=field_options(alias="elevationGainMillimeters"), default=None
    )
    total_swim_lengths: float | None = field(
        metadata=field_options(alias="totalSwimLengths"), default=None
    )
    average_pace_seconds_per_meter: float | None = field(
        metadata=field_options(alias="averagePaceSecondsPerMeter"), default=None
    )
    distance_millimeters: float | None = field(
        metadata=field_options(alias="distanceMillimeters"), default=None
    )
    steps: int | None = field(default=None)
    calories_kcal: float | None = field(
        metadata=field_options(alias="caloriesKcal"), default=None
    )
    average_speed_millimeters_per_second: float | None = field(
        metadata=field_options(alias="averageSpeedMillimetersPerSecond"), default=None
    )
    run_vo2_max: float | None = field(
        metadata=field_options(alias="runVo2Max"), default=None
    )
    mobility_metrics: MobilityMetrics | None = field(
        metadata=field_options(alias="mobilityMetrics"), default=None
    )
    heart_rate_zone_durations: TimeInHeartRateZones | None = field(
        metadata=field_options(alias="heartRateZoneDurations"), default=None
    )

    class Config(BaseConfig):
        serialize_by_alias = True


@dataclass
class ExerciseEvent(DataClassDictMixin):
    """Represents instantaneous events that happen during an exercise."""

    event_time: datetime = field(metadata=field_options(alias="eventTime"))
    event_utc_offset: timedelta = field(metadata=field_options(alias="eventUtcOffset"))
    exercise_event_type: str = field(metadata=field_options(alias="exerciseEventType"))

    class Config(ModelConfig):
        pass


@dataclass
class SplitSummary(DataClassDictMixin):
    """Represents splits or laps recorded within an exercise."""

    split_type: str = field(metadata=field_options(alias="splitType"))
    end_utc_offset: timedelta = field(metadata=field_options(alias="endUtcOffset"))
    start_time: datetime = field(metadata=field_options(alias="startTime"))
    start_utc_offset: timedelta = field(metadata=field_options(alias="startUtcOffset"))
    end_time: datetime = field(metadata=field_options(alias="endTime"))
    metrics_summary: MetricsSummary = field(
        metadata=field_options(alias="metricsSummary")
    )
    active_duration: timedelta | None = field(
        metadata=field_options(alias="activeDuration"), default=None
    )

    class Config(ModelConfig):
        pass


class ExerciseType(StrEnum):
    """Exercise activity classification types."""

    EXERCISE_TYPE_UNSPECIFIED = "EXERCISE_TYPE_UNSPECIFIED"
    AEROBIC_WORKOUT = "AEROBIC_WORKOUT"
    ARCHERY = "ARCHERY"
    ASSAULT_BIKE = "ASSAULT_BIKE"
    BACKPACKING = "BACKPACKING"
    BADMINTON = "BADMINTON"
    BALLET = "BALLET"
    BALLROOM_DANCE = "BALLROOM_DANCE"
    BARRE_CLASS = "BARRE_CLASS"
    BASEBALL = "BASEBALL"
    BASKETBALL = "BASKETBALL"
    BIKING = "BIKING"
    BILLIARDS = "BILLIARDS"
    BODY_WEIGHT = "BODY_WEIGHT"
    BOOTCAMP = "BOOTCAMP"
    BOWLING = "BOWLING"
    BOXING = "BOXING"
    BREAKDANCING = "BREAKDANCING"
    CALISTHENICS = "CALISTHENICS"
    CANOEING = "CANOEING"
    CARDIO_SCULPT = "CARDIO_SCULPT"
    CARDIO_WORKOUT = "CARDIO_WORKOUT"
    CARPENTRY = "CARPENTRY"
    CHEERLEADING = "CHEERLEADING"
    CIRCUIT_TRAINING = "CIRCUIT_TRAINING"
    CLEANING = "CLEANING"
    CLIMBING = "CLIMBING"
    CORE_TRAINING = "CORE_TRAINING"
    CRICKET = "CRICKET"
    CROQUET = "CROQUET"
    CROSS_COUNTRY_SKI = "CROSS_COUNTRY_SKI"
    CROSS_TRAINING = "CROSS_TRAINING"
    CROSSFIT = "CROSSFIT"
    CURLING = "CURLING"
    DANCING = "DANCING"
    DIVING = "DIVING"
    ELECTRIC_BIKE = "ELECTRIC_BIKE"
    ELECTRIC_SCOOTER = "ELECTRIC_SCOOTER"
    ELLIPTICAL = "ELLIPTICAL"
    EQUESTRIAN_SPORTS = "EQUESTRIAN_SPORTS"
    EXERCISE_CLASS = "EXERCISE_CLASS"
    FENCING = "FENCING"
    FIELD_HOCKEY = "FIELD_HOCKEY"
    FISHING = "FISHING"
    FITNESS_GAMING = "FITNESS_GAMING"
    FOILING = "FOILING"
    FOOTBALL_AMERICAN = "FOOTBALL_AMERICAN"
    FOOTBALL_AUSTRALIAN = "FOOTBALL_AUSTRALIAN"
    FREE_WEIGHTS = "FREE_WEIGHTS"
    FRISBEE_PLAYING_GENERAL = "FRISBEE_PLAYING_GENERAL"
    FUNCTIONAL_STRENGTH_TRAINING = "FUNCTIONAL_STRENGTH_TRAINING"
    GARDENING = "GARDENING"
    GOLF = "GOLF"
    GYMNASTICS = "GYMNASTICS"
    HANDBALL = "HANDBALL"
    HAND_CYCLING = "HAND_CYCLING"
    HIIT = "HIIT"
    HIKING = "HIKING"
    HIP_HOP = "HIP_HOP"
    HOCKEY = "HOCKEY"
    HOEING = "HOEING"
    HOUSEHOLD_CHORES = "HOUSEHOLD_CHORES"
    HUNTING = "HUNTING"
    ICE_SKATING = "ICE_SKATING"
    INCLINE_RUN = "INCLINE_RUN"
    INCLINE_WALK = "INCLINE_WALK"
    INDOOR_CLIMBING = "INDOOR_CLIMBING"
    INTERVAL_WORKOUT = "INTERVAL_WORKOUT"
    JAZZ_DANCE = "JAZZ_DANCE"
    JIU_JITSU = "JIU_JITSU"
    JUMPING_ROPE = "JUMPING_ROPE"
    KARATE = "KARATE"
    KAYAKING = "KAYAKING"
    KICKBOXING = "KICKBOXING"
    KITESURFING = "KITESURFING"
    LACROSSE = "LACROSSE"
    MARTIAL_ARTS = "MARTIAL_ARTS"
    MEDITATE = "MEDITATE"
    MODERN_DANCE = "MODERN_DANCE"
    MOTOCROSS = "MOTOCROSS"
    MOTORCYCLE = "MOTORCYCLE"
    MOUNTAIN_BIKE = "MOUNTAIN_BIKE"
    MOWING_LAWN = "MOWING_LAWN"
    MUAY_THAI = "MUAY_THAI"
    MULTISPORT = "MULTISPORT"
    MUSICAL_PERFORMANCE = "MUSICAL_PERFORMANCE"
    NORDIC_WALKING = "NORDIC_WALKING"
    ORIENTEERING = "ORIENTEERING"
    OTHER = "OTHER"
    OUTDOOR_BIKE = "OUTDOOR_BIKE"
    OUTDOOR_WORKOUT = "OUTDOOR_WORKOUT"
    PADDLEBOARDING = "PADDLEBOARDING"
    PADEL = "PADEL"
    PAINTING = "PAINTING"
    PARAGLIDING = "PARAGLIDING"
    PARKOUR = "PARKOUR"
    PICKELBALL = "PICKELBALL"
    PILATES = "PILATES"
    POLO = "POLO"
    POWERLIFTING = "POWERLIFTING"
    POWER_WALKING = "POWER_WALKING"
    RACKET_SPORTS = "RACKET_SPORTS"
    RACQUETBALL = "RACQUETBALL"
    RESISTANCE_BANDS = "RESISTANCE_BANDS"
    ROCK_CLIMBING = "ROCK_CLIMBING"
    ROLLERBLADING = "ROLLERBLADING"
    ROLLER_SKATING = "ROLLER_SKATING"
    ROWING = "ROWING"
    ROWING_MACHINE = "ROWING_MACHINE"
    RUCKING = "RUCKING"
    RUGBY = "RUGBY"
    RUNNING = "RUNNING"
    SAILING = "SAILING"
    SCOOTERING = "SCOOTERING"
    SCUBA_DIVING = "SCUBA_DIVING"
    SHOOTING = "SHOOTING"
    SHOVELING = "SHOVELING"
    SKATEBOARDING = "SKATEBOARDING"
    SKATING = "SKATING"
    SKIING = "SKIING"
    SKYDIVING = "SKYDIVING"
    SNORKELING = "SNORKELING"
    SNOWBOARDING = "SNOWBOARDING"
    SNOWMOBILING = "SNOWMOBILING"
    SNOWSHOEING = "SNOWSHOEING"
    SNOW_SPORT = "SNOW_SPORT"
    SOCCER = "SOCCER"
    SOFTBALL = "SOFTBALL"
    SPEED_SKATING = "SPEED_SKATING"
    SPINNING = "SPINNING"
    SPORT = "SPORT"
    SQUASH = "SQUASH"
    STAIRCLIMBER = "STAIRCLIMBER"
    STATIONARY_BIKE = "STATIONARY_BIKE"
    STEP_TRAINING = "STEP_TRAINING"
    STRENGTH_TRAINING = "STRENGTH_TRAINING"
    STRETCHING = "STRETCHING"
    STROLLER_WALK = "STROLLER_WALK"
    SURFING = "SURFING"
    SWIMMING = "SWIMMING"
    SWIMMING_OPEN_WATER = "SWIMMING_OPEN_WATER"
    SWIMMING_POOL = "SWIMMING_POOL"
    SYNCHRONIZED_SWIMMING = "SYNCHRONIZED_SWIMMING"
    TABATA_WORKOUT = "TABATA_WORKOUT"
    TABLE_TENNIS = "TABLE_TENNIS"
    TAEKWONDO = "TAEKWONDO"
    TAI_CHI = "TAI_CHI"
    TANGO = "TANGO"
    TENNIS = "TENNIS"
    TRACK_AND_FIELD = "TRACK_AND_FIELD"
    TRAIL_RUN = "TRAIL_RUN"
    TRAMPOLINE = "TRAMPOLINE"
    TREADMILL = "TREADMILL"
    TREADMILL_WALK = "TREADMILL_WALK"
    TRX = "TRX"
    ULTIMATE_FRISBEE = "ULTIMATE_FRISBEE"
    UNICYCLING = "UNICYCLING"
    VOLLEYBALL = "VOLLEYBALL"
    VOLLEYBALL_BEACH = "VOLLEYBALL_BEACH"
    WAKEBOARDING = "WAKEBOARDING"
    WALKING = "WALKING"
    WALK_WITH_WEIGHTS = "WALK_WITH_WEIGHTS"
    WATER_AEROBICS = "WATER_AEROBICS"
    WATER_JOGGING = "WATER_JOGGING"
    WATER_POLO = "WATER_POLO"
    WATER_SKIING = "WATER_SKIING"
    WATER_SPORT = "WATER_SPORT"
    WATER_VOLLEYBALL = "WATER_VOLLEYBALL"
    WEEDING = "WEEDING"
    WEIGHTLIFTING = "WEIGHTLIFTING"
    WEIGHT_MACHINES = "WEIGHT_MACHINES"
    WEIGHTS = "WEIGHTS"
    WHEELCHAIR = "WHEELCHAIR"
    WINDSURFING = "WINDSURFING"
    WORKOUT = "WORKOUT"
    WRESTLING = "WRESTLING"
    YOGA = "YOGA"
    YOGA_BIKRAM = "YOGA_BIKRAM"
    YOGA_HATHA = "YOGA_HATHA"
    YOGA_POWER = "YOGA_POWER"
    YOGA_VINYASA = "YOGA_VINYASA"
    ZUMBA = "ZUMBA"

    @classmethod
    def _missing_(cls, value: object) -> "ExerciseType | None":
        """Map unknown string values to EXERCISE_TYPE_UNSPECIFIED."""
        if isinstance(value, str):
            return cls.EXERCISE_TYPE_UNSPECIFIED
        return None


@dataclass
class Exercise(DataClassDictMixin):
    """An exercise that stores information about a physical activity."""

    interval: SessionTimeInterval
    exercise_type: ExerciseType | str = field(
        metadata=field_options(alias="exerciseType")
    )
    display_name: str | None = field(
        metadata=field_options(alias="displayName"), default=None
    )
    metrics_summary: MetricsSummary | None = field(
        metadata=field_options(alias="metricsSummary"), default=None
    )
    splits: list[SplitSummary] = field(default_factory=list)
    exercise_events: list[ExerciseEvent] = field(
        metadata=field_options(alias="exerciseEvents"), default_factory=list
    )
    split_summaries: list[SplitSummary] = field(
        metadata=field_options(alias="splitSummaries"), default_factory=list
    )
    exercise_metadata: ExerciseMetadata | None = field(
        metadata=field_options(alias="exerciseMetadata"), default=None
    )
    active_duration: timedelta | None = field(
        metadata=field_options(alias="activeDuration"), default=None
    )
    notes: str | None = field(default=None)

    @property
    def start_time(self) -> datetime:
        """Return the start time of the interval."""
        return self.interval.start_time

    @property
    def end_time(self) -> datetime | None:
        """Return the end time of the interval."""
        return self.interval.end_time if self.interval else None

    @property
    def is_in_progress(self) -> bool:
        """Return True if the exercise session is currently active (in progress)."""
        return self.interval is not None and self.interval.end_time is None

    @property
    def duration(self) -> timedelta | None:
        """Return the exercise duration.

        Uses ``active_duration`` when present, otherwise falls back to
        ``end_time - start_time`` for finished sessions. Returns ``None`` when
        the session is in progress without an ``active_duration``.
        """
        if self.active_duration is not None:
            return self.active_duration
        if self.interval is not None and self.interval.end_time is not None:
            return self.interval.end_time - self.interval.start_time
        return None

    class Config(ModelConfig):
        pass


EXERCISE = DataType(
    "exercise",
    "exercise",
    Exercise,
    "exercise.interval.civil_start_time",
    read_scopes=[HealthApiScope.ACTIVITY_READ],
    write_scopes=[HealthApiScope.ACTIVITY_WRITE],
)
