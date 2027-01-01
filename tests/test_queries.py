"""Test of query commands."""

import datetime
import os
import re
from types import SimpleNamespace

import pytest
from e3dc import E3DC, CommunicationError, SendError
from pytest_mock.plugin import MockerFixture

from e3dc_cli.connection import ConnectionType
from e3dc_cli.query import QueryType, run_queries, run_query
from tests.util_runner import run_cli, run_cli_json

# ---- Constants -------------------------------------------------------------------------------------------------------
JSON_KEY_QUERY = "query"
JSON_KEYS_HISTORY_QUERY = [
    "autarky",
    "bat_power_in",
    "bat_power_out",
    "consumed_production",
    "consumption",
    "grid_power_in",
    "grid_power_out",
    "pm0Production",
    "pm1Production",
    "solarProduction",
    "startTimestamp",
    "stateOfCharge",
    "timespanSeconds",
]

SECONDS_PER_DAY = 24 * 60 * 60

# ---- Utilities -------------------------------------------------------------------------------------------------------


def set_current_time(mocker: MockerFixture, now: datetime.datetime) -> None:
    """Set the current time seen by the query module.

    Arguments:
        mocker: Pytest mocker fixture.
        now: The current local time.
    """

    class FixedDatetime(datetime.datetime):
        """Datetime with fixed current time."""

        @classmethod
        def now(cls, tz: datetime.tzinfo | None = None) -> datetime.datetime:
            """Get the fixed current time.

            Arguments:
                tz: Timezone

            Returns:
                datetime: Fixed current time in the passed timezone.
            """
            return now.replace(tzinfo=tz)

    mocker.patch("e3dc_cli.query.datetime", SimpleNamespace(datetime=FixedDatetime, timedelta=datetime.timedelta))


def create_offline_e3dc(mocker: MockerFixture, send_request: object) -> E3DC:
    """Create a real E3/DC library instance with mocked transport layer. No hardware needed.

    Arguments:
        mocker: Pytest mocker fixture.
        send_request: Side effect (function or exception) of sending a request to the E3/DC system.

    Returns:
        E3DC: The E3/DC library instance.
    """
    e3dc = E3DC.__new__(E3DC)  # skip constructor, it connects to the system
    e3dc.rscp = mocker.Mock()
    e3dc.rscp.sendRequest.side_effect = send_request
    return e3dc


# ---- Component Tests -------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "query_type,expected_json_keys",
    [
        # --- Static Queries ----
        (
            QueryType.static_system,
            [
                "deratePercent",
                "deratePower",
                "externalSourceAvailable",
                "installedBatteryCapacity",
                "installedPeakPower",
                "macAddress",
                "maxAcPower",
                "maxBatChargePower",
                "maxBatDischargePower",
                "model",
                "release",
                "serial",
            ],
        ),
        # --- Live Queries ----
        (QueryType.live, ["autarky", "consumption", "production", "selfConsumption", "stateOfCharge", "time"]),
        (
            QueryType.live_system,
            [
                "acModeBlocked",
                "batteryModuleAlive",
                "chargeIdlePeriodActive",
                "dcdcAlive",
                "dischargeIdlePeriodActive",
                "dischargeStartPower",
                "emergencyPowerOverride",
                "emergencyPowerStarted",
                "emergencyReserveReached",
                "emsAlive",
                "maxChargePower",
                "maxDischargePower",
                "powerLimitsUsed",
                "powerMeterAlive",
                "powerSaveEnabled",
                "pvDerated",
                "pvInverterInited",
                "pvModuleAlive",
                "rescueBatteryEnabled",
                "serverConnectionAlive",
                "socSyncRequested",
                "sysConfChecked",
                "waitForWeatherBreakthrough",
                "wallBoxAlive",
                "weatherForecastMode",
                "weatherRegulatedChargeEnabled",
            ],
        ),
        (
            QueryType.live_powermeter,
            [
                "activePhases",
                "energy",
                "index",
                "maxPhasePower",
                "mode",
                "power",
                "type",
                "voltage",
            ],
        ),
        (
            QueryType.live_battery,
            [
                "asoc",
                "chargeCycles",
                "current",
                "dcbCount",
                "dcbs",
                "designCapacity",
                "deviceConnected",
                "deviceInService",
                "deviceName",
                "deviceWorking",
                "eodVoltage",
                "errorCode",
                "fcc",
                "index",
                "maxBatVoltage",
                "maxChargeCurrent",
                "maxDcbCellTemp",
                "maxDischargeCurrent",
                "minDcbCellTemp",
                "moduleVoltage",
                "rc",
                "readyForShutdown",
                "rsoc",
                "rsocReal",
                "statusCode",
                "terminalVoltage",
                "totalDischargeTime",
                "totalUseTime",
                "trainingMode",
                "usuableCapacity",
                "usuableRemainingCapacity",
            ],
        ),
        (
            QueryType.live_inverter,
            [
                "acMaxApparentPower",
                "cosPhi",
                "deviceState",
                "frequency",
                "index",
                "lastError",
                "maxPhaseCount",
                "maxStringCount",
                "onGrid",
                "phases",
                "powerMode",
                "serialNumber",
                "state",
                "strings",
                "systemMode",
                "temperature",
                "type",
                "version",
                "voltageMonitoring",
            ],
        ),
        (
            QueryType.live_wallbox,
            [
                "appSoftware",
                "batteryToCar",
                "chargingActive",
                "chargingCanceled",
                "consumptionNet",
                "consumptionSun",
                "energyAll",
                "energyNet",
                "energySun",
                "index",
                "keyState",
                "maxChargeCurrent",
                "phases",
                "plugLocked",
                "plugged",
                "schukoOn",
                "soc",
                "sunModeOn",
            ],
        ),
        # ---- History Queries ----
        (QueryType.history_today, JSON_KEYS_HISTORY_QUERY),
        (QueryType.history_yesterday, JSON_KEYS_HISTORY_QUERY),
        (QueryType.history_week, JSON_KEYS_HISTORY_QUERY),
        (QueryType.history_previous_week, JSON_KEYS_HISTORY_QUERY),
        (QueryType.history_month, JSON_KEYS_HISTORY_QUERY),
        (QueryType.history_previous_month, JSON_KEYS_HISTORY_QUERY),
        (QueryType.history_year, JSON_KEYS_HISTORY_QUERY),
        (QueryType.history_previous_year, JSON_KEYS_HISTORY_QUERY),
        (QueryType.history_total, JSON_KEYS_HISTORY_QUERY),
    ],
)
def test_ct_query_single(
    query_type: QueryType,
    expected_json_keys: list,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Test the --query option for a single query type.

    Arguments:
        query_type: Concrete single query type
        expected_json_keys: The list of expected query-specific JSON keys.
        capsys: System capture
    """
    query_type = str(query_type)
    json_output = run_cli_json(f"--query {query_type}", capsys).stdout_as_json

    assert JSON_KEY_QUERY in json_output
    json_query = json_output[JSON_KEY_QUERY]

    assert query_type in json_query
    json_query_type = json_query[query_type]

    for expected_json_key in expected_json_keys:
        assert expected_json_key in json_query_type
    assert len(expected_json_keys) == len(json_query_type)


@pytest.mark.parametrize("connection_type", [ConnectionType.local, ConnectionType.web])
@pytest.mark.parametrize("output_file", [None, "e3dc_cli_test.json"])
def test_ct_query_multi(
    connection_type: ConnectionType, output_file: str | None, tmp_path: str, capsys: pytest.CaptureFixture[str]
) -> None:
    """Test the --query option for multiple queries.

    Arguments:
        connection_type: Used connection type.
        output_file: JSON output file name. If not set JSON output is written to console / stdout.
        tmp_path: Temporary unique file path provided by built-in fixture.
        capsys: System capture
    """
    all_query_types = [str(query_type) for query_type in QueryType]
    connection_type = str(connection_type)

    cli_args = f"--connection.type {connection_type} --query {' '.join(all_query_types)}"

    if output_file is None:
        json_output = run_cli_json(cli_args, capsys).stdout_as_json
    else:
        output_file = f"{tmp_path}/{output_file}"
        cli_args += f" --output {output_file}"
        json_output = run_cli_json(cli_args, capsys, output_file).fileout_as_json

    assert JSON_KEY_QUERY in json_output
    json_query = json_output[JSON_KEY_QUERY]

    for query_type in QueryType:
        assert str(query_type) in json_query


# ---- Unit Tests ------------------------------------------------------------------------------------------------------


def test_ut_query_type_unknown() -> None:
    """Test query with unknown query type."""

    class InvalidQueryConfig:
        """Test query config object with invalid query type."""

        name = "UNKNOWN_QUERY"

    with pytest.raises(ValueError) as exception_info:
        run_query(None, InvalidQueryConfig)

    assert f"Unknown/unsupported query type '{InvalidQueryConfig.name}'" in str(exception_info.value)


def test_ut_query_history_without_data_at_new_year(mocker: MockerFixture) -> None:
    """Test that a history query without any data does not affect the other queries.

    Exactly at new year 0:00 the system has no data of the current year and replies with an error.

    Arguments:
        mocker: Pytest mocker fixture.
    """
    new_year = datetime.datetime(2027, 1, 1, 0, 0, 0)
    new_year_timestamp = int(new_year.replace(tzinfo=datetime.timezone.utc).timestamp())
    set_current_time(mocker, new_year)

    def reply_error_if_no_data(request: tuple) -> tuple:
        start_timestamp = request[2][0][2]
        if start_timestamp >= new_year_timestamp:
            raise CommunicationError("UNKNOWN")
        values = [
            ("DB_AUTARKY", "Float32", 50.0),
            ("DB_BAT_POWER_IN", "Float32", 1.0),
            ("DB_BAT_POWER_OUT", "Float32", 2.0),
            ("DB_CONSUMED_PRODUCTION", "Float32", 3.0),
            ("DB_CONSUMPTION", "Float32", 4.0),
            ("DB_GRID_POWER_IN", "Float32", 5.0),
            ("DB_GRID_POWER_OUT", "Float32", 6.0),
            ("DB_BAT_CHARGE_LEVEL", "Float32", 7.0),
            ("DB_DC_POWER", "Float32", 8.0),
            ("DB_PM_0_POWER", "Float32", 9.0),
            ("DB_PM_1_POWER", "Float32", 10.0),
        ]
        return ("DB_HISTORY_DATA_DAY", "Container", [("DB_SUM_CONTAINER", "Container", values)])

    queries_with_data = [
        QueryType.history_today,
        QueryType.history_yesterday,
        QueryType.history_week,
        QueryType.history_previous_week,
        QueryType.history_previous_year,
    ]
    output = {}
    # Query without data is executed first to ensure that the following queries are still executed
    run_queries(
        create_offline_e3dc(mocker, reply_error_if_no_data), [QueryType.history_year, *queries_with_data], output
    )
    results = output[JSON_KEY_QUERY]

    result_without_data = results.pop(QueryType.history_year.name)
    assert sorted(result_without_data) == sorted(JSON_KEYS_HISTORY_QUERY)
    assert result_without_data.pop("startTimestamp") == new_year_timestamp
    assert result_without_data.pop("timespanSeconds") == 365 * SECONDS_PER_DAY
    assert all(value is None for value in result_without_data.values())

    assert list(results) == [query.name for query in queries_with_data]
    for result in results.values():
        assert sorted(result) == sorted(JSON_KEYS_HISTORY_QUERY)
        assert all(value is not None for value in result.values())


@pytest.mark.parametrize(
    "error",
    [
        CommunicationError(),  # No reply / connection lost
        CommunicationError("RSCP_ERR_FORMAT"),  # Any other error reply
        TimeoutError("UNKNOWN"),  # Not an error reply
    ],
)
def test_ut_query_history_communication_error(error: Exception, mocker: MockerFixture) -> None:
    """Test that communication errors are not handled as missing history data.

    Arguments:
        error: Error raised by the transport layer.
        mocker: Pytest mocker fixture.
    """
    with pytest.raises(SendError):
        run_query(create_offline_e3dc(mocker, error), QueryType.history_year)


@pytest.mark.parametrize(
    "query_type,current_year,expected_days",
    [
        (QueryType.history_year, 2027, 365),
        (QueryType.history_year, 2028, 366),
        (QueryType.history_previous_year, 2028, 365),
        (QueryType.history_previous_year, 2029, 366),
    ],
)
def test_ut_query_history_year_timespan(
    query_type: QueryType, current_year: int, expected_days: int, mocker: MockerFixture
) -> None:
    """Test that year-based queries cover the complete year including leap years.

    Arguments:
        query_type: Year-based query type.
        current_year: Current year.
        expected_days: Expected number of queried days.
        mocker: Pytest mocker fixture.
    """
    set_current_time(mocker, datetime.datetime(current_year, 6, 15, 12, 0, 0))
    e3dc = mocker.Mock(spec=E3DC)

    run_query(e3dc, query_type)

    e3dc.get_db_data_timestamp.assert_called_once()
    assert e3dc.get_db_data_timestamp.call_args.kwargs["timespanSeconds"] == expected_days * SECONDS_PER_DAY


def test_ct_query_merge_dictionaries_conflict(mocker: MockerFixture, capsys: pytest.CaptureFixture[str]) -> None:
    """Test merging of dictionaries with conflicting keys (different values) in 'live_system' query.

    Arguments:
        mocker: Pytest mocker fixture.
        capsys: System capture
    """
    get_system_status_mock = mocker.patch("e3dc.E3DC.get_system_status")
    get_system_status_mock.return_value = {"noconflict": 23, "conflict": True}

    get_power_settings_mock = mocker.patch("e3dc.E3DC.get_power_settings")
    get_power_settings_mock.return_value = {"noconflict": 23, "conflict": False}

    cli_result = run_cli("--query live_system", capsys)
    assert cli_result.exit_code != os.EX_OK
    assert re.search(r".*Failed to merge dictionaries.*duplicate key 'conflict'", cli_result.stdout)
