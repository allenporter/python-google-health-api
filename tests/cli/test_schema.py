"""Unit tests for CLI schema introspection in google_health_api/cli/schema.py."""

import json
import sys
import typing
from collections.abc import Generator
from dataclasses import dataclass, field
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from google_health_api.cli.main import main
from google_health_api.cli.schema import (
    generate_schema,
    get_command_schemas,
    get_datapoint_schema,
    get_datatype_schemas,
    get_type_name,
)
from google_health_api.model import Steps


def run_cli(args: list[str]) -> None:
    """Helper to run the CLI with specific arguments."""
    with patch.object(sys, "argv", ["google-health-cli", *args]):
        main()


@pytest.fixture
def mock_load_credentials() -> Generator[MagicMock]:
    """Fixture to mock load_credentials_or_env."""
    with patch("google_health_api.cli.commands.load_credentials_or_env") as mock:
        yield mock


def test_get_type_name_union_multi_non_none() -> None:
    """Test get_type_name with a Union having multiple non-None types."""
    res = get_type_name(int | str)
    assert res == "int | str"
    assert get_type_name(int | str | None) == "Optional[int | str]"


def test_command_schemas_sleep_enum_type_formatting() -> None:
    """Test sleep stage summary optional union types format cleanly."""
    schemas = get_command_schemas()
    stage_summary_props = schemas["sleep.get"]["response"]["properties"]["sleep"][
        "properties"
    ]["summary"]["properties"]["stagesSummary"]["items"]["properties"]
    assert stage_summary_props["type"]["type"] == "Optional[SleepStageType | str]"


def test_command_schemas_exercise_enum_and_optional_fields() -> None:
    """Test exercise schema formatting for ExerciseType and optional fields."""
    schemas = get_command_schemas()
    exercise_props = schemas["exercise.get"]["response"]["properties"]["exercise"][
        "properties"
    ]
    assert exercise_props["exerciseType"]["type"] == "ExerciseType | str"
    assert exercise_props["displayName"]["type"] == "Optional[str]"
    assert exercise_props["metricsSummary"]["type"] == "object"


def test_command_schemas_basal_energy_burned_no_rollup() -> None:
    """Test basal-energy-burned does not advertise a rollup schema."""
    schemas = get_command_schemas()
    assert "basal-energy-burned.list" in schemas
    assert "basal-energy-burned.rollup" not in schemas


def test_get_type_name_bare_typing_list() -> None:
    """Test get_type_name with generic typing.List without type arguments (line 64)."""
    res = get_type_name(typing.List)  # noqa: UP006
    assert res == "List"


def test_get_type_name_dict() -> None:
    """Test get_type_name with Dict[K, V] and bare typing.Dict (lines 66-69)."""
    res_parametrized = get_type_name(typing.Dict[str, int])  # noqa: UP006
    assert res_parametrized == "Dict[str, int]"

    res_bare = get_type_name(typing.Dict)  # noqa: UP006
    assert res_bare == "Dict"


def test_get_type_name_no_name_attribute() -> None:
    """Test get_type_name with objects that do not have a __name__ attribute (line 73)."""

    class CustomObj:
        pass

    obj = CustomObj()
    res = get_type_name(obj)
    assert "CustomObj object" in res or str(obj) == res


def test_generate_schema_non_dataclass() -> None:
    """Test generate_schema with a non-dataclass type (line 79)."""
    res = generate_schema(int)
    assert res == {"type": "int"}

    res_str = generate_schema(str)
    assert res_str == {"type": "str"}


def test_generate_schema_field_alias_attr_and_dict() -> None:
    """Test generate_schema handles field_options with alias attribute and dict key (lines 90-94)."""

    @dataclass
    class ClassWithAttrAlias:
        normal_field: str
        aliased_field: int = field(
            metadata={"field_options": SimpleNamespace(alias="attr_alias_name")}
        )

    schema_attr = generate_schema(ClassWithAttrAlias)
    assert "attr_alias_name" in schema_attr["properties"]
    assert "aliased_field" not in schema_attr["properties"]

    @dataclass
    class ClassWithDictAlias:
        aliased_field: int = field(
            metadata={"field_options": {"alias": "dict_alias_name"}}
        )

    schema_dict = generate_schema(ClassWithDictAlias)
    assert "dict_alias_name" in schema_dict["properties"]
    assert "aliased_field" not in schema_dict["properties"]


def test_generate_schema_union_and_nested_list() -> None:
    """Test generate_schema handles Optional[List[Dataclass]] and List[List[Dataclass]] (lines 102-110, 118-120)."""

    @dataclass
    class SubItem:
        val: int

    @dataclass
    class ContainerUnion:
        items: list[SubItem] | None = None

    schema_union = generate_schema(ContainerUnion)
    assert schema_union["properties"]["items"]["type"] == "array"
    assert (
        schema_union["properties"]["items"]["items"]["properties"]["val"]["type"]
        == "int"
    )

    @dataclass
    class ContainerNestedList:
        matrix: list[list[SubItem]]

    schema_nested = generate_schema(ContainerNestedList)
    assert schema_nested["properties"]["matrix"]["type"] == "array"
    assert (
        schema_nested["properties"]["matrix"]["items"]["properties"]["val"]["type"]
        == "int"
    )


def test_get_datapoint_schema() -> None:
    """Test get_datapoint_schema helper function."""
    schema = get_datapoint_schema(Steps, "steps")
    assert schema["type"] == "object"
    assert "name" in schema["properties"]
    assert "dataSource" in schema["properties"]
    assert "steps" in schema["properties"]
    interval_props = schema["properties"]["steps"]["properties"]["interval"][
        "properties"
    ]
    assert interval_props["startTime"]["format"] == "google-datetime"
    assert interval_props["startUtcOffset"]["format"] == "google-duration"


def test_get_datatype_schemas() -> None:
    """Test get_datatype_schemas with and without rollup support."""
    schemas_no_rollup = get_datatype_schemas(
        "test-type", "testType", Steps, "test description", supports_rollup=False
    )
    assert "test-type.list" in schemas_no_rollup
    assert "test-type.get" in schemas_no_rollup
    assert "test-type.create" in schemas_no_rollup
    assert "test-type.patch" in schemas_no_rollup
    assert "test-type.delete" in schemas_no_rollup
    assert "test-type.rollup" not in schemas_no_rollup

    schemas_rollup = get_datatype_schemas(
        "test-type", "testType", Steps, "test description", supports_rollup=True
    )
    assert "test-type.rollup" in schemas_rollup


def test_get_command_schemas() -> None:
    """Test get_command_schemas returns complete registry of CLI command schemas."""
    schemas = get_command_schemas()
    assert isinstance(schemas, dict)
    assert "steps.list" in schemas
    assert "userinfo" in schemas
    assert "profile.get" in schemas
    assert "settings.get" in schemas
    assert "devices.list" in schemas
    assert "subscribers.list" in schemas
    assert "subscriptions.list" in schemas


def test_cli_schema_list(
    mock_load_credentials: MagicMock, capsys: pytest.CaptureFixture[str]
) -> None:
    """Test listing all schemas via CLI."""
    run_cli(["schema"])
    captured = capsys.readouterr()
    schemas = json.loads(captured.out)
    assert "steps.list" in schemas
    assert "profile.get" in schemas
    assert "userinfo" in schemas


def test_cli_schema_details(
    mock_load_credentials: MagicMock, capsys: pytest.CaptureFixture[str]
) -> None:
    """Test retrieving a specific command schema via CLI."""
    run_cli(["schema", "steps.list"])
    captured = capsys.readouterr()
    schema_details = json.loads(captured.out)
    assert schema_details["method"] == "GET"
    assert schema_details["endpoint"] == "v4/users/{user}/dataTypes/steps/dataPoints"


def test_cli_schema_unknown_command_error(
    mock_load_credentials: MagicMock, capsys: pytest.CaptureFixture[str]
) -> None:
    """Test CLI error handling when introspecting an unknown schema command name."""
    with pytest.raises(SystemExit) as exit_info:
        run_cli(["schema", "nonexistent.command"])
    assert exit_info.value.code == 1

    captured = capsys.readouterr()
    assert "Unknown command for schema lookup: nonexistent.command" in captured.err
