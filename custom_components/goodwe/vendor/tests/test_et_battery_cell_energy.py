"""ET battery cell energy totals (registers 37056-37059).

The totals are read as part of a longer battery block. Inverters that do not
answer that block must keep working with the original 24 register read.
"""

from goodwe.exceptions import RequestFailedException
from goodwe.modbus import ILLEGAL_DATA_ADDRESS
from goodwe.protocol import ProtocolCommand, ProtocolResponse

from . import test_et

CELL_ENERGY_SENSORS = {"battery_cell_charge_total", "battery_cell_discharge_total"}
# Captured from a GW25K-ETA-G20: only the original 24 registers / the 60 register block
BASIC_CAPTURE = "GW25K-ETA-G20_battery_info.hex"
EXTENDED_CAPTURE = "GW25K-ETA-G20_battery_info_extended.hex"
NO_RESPONSE = "NO RESPONSE"


class _GW25KEtaG20(test_et.EtMock):
    """GW25K-ETA-G20 with a battery; each test decides how the battery reads answer."""

    def __init__(self, methodName="runTest"):
        test_et.EtMock.__init__(self, methodName)
        self.mock_response(self._READ_DEVICE_VERSION_INFO, "GW25K-ETA-G20_device_info.hex")
        self.mock_response(self._READ_RUNNING_DATA, "GW25K-ETA-G20_running_data.hex")
        self.mock_response(self._READ_METER_DATA_EXTENDED2, "GW25K-ETA-G20_meter_data.hex")
        self.mock_response(self._READ_MPPT_DATA, "GW25K-ETA-G20_mppt_data.hex")
        self.commands = []

    async def _read_from_socket(self, command: ProtocolCommand) -> ProtocolResponse:
        self.commands.append(command)
        return await super()._read_from_socket(command)

    def read_all(self) -> dict:
        self.loop.run_until_complete(self.read_device_info())
        return self.loop.run_until_complete(self.read_runtime_data())

    def sensor_ids(self) -> set:
        return {s.id_ for s in self.sensors()}


class BatteryCellEnergySupportedTest(_GW25KEtaG20):

    def __init__(self, methodName="runTest"):
        _GW25KEtaG20.__init__(self, methodName)
        self.mock_response(self._READ_BATTERY_INFO, EXTENDED_CAPTURE)

    def test_totals_are_read_with_the_battery_block(self):
        data = self.read_all()

        self.assertIs(True, self._has_battery_cell_energy)
        self.assertEqual(1711.6, data["battery_cell_charge_total"])
        self.assertEqual(1730.1, data["battery_cell_discharge_total"])
        self.assertEqual(10, data["battery_soc"])
        self.assertEqual(233, len(data))
        self.assertTrue(CELL_ENERGY_SENSORS <= self.sensor_ids())
        self.assertEqual("kWh", next(
            s for s in self.sensors() if s.id_ == "battery_cell_charge_total").unit)
        # one battery request, as before
        self.assertIn(self._READ_BATTERY_INFO, self.commands)
        self.assertNotIn(self._READ_BATTERY_INFO_BASIC, self.commands)

    def test_later_failure_is_an_error_not_a_fallback(self):
        self.read_all()
        self.mock_response(self._READ_BATTERY_INFO, NO_RESPONSE)

        with self.assertRaises(RequestFailedException):
            self.loop.run_until_complete(self.read_runtime_data())

        self.assertIs(True, self._has_battery_cell_energy)
        self.assertTrue(CELL_ENERGY_SENSORS <= self.sensor_ids())


class BatteryCellEnergyUnsupportedTest(_GW25KEtaG20):

    def assert_falls_back_to_basic_read(self):
        data = self.read_all()

        self.assertIs(False, self._has_battery_cell_energy)
        # everything the original read delivered is still there
        self.assertEqual(231, len(data))
        self.assertEqual(100, data["battery_soc"])
        self.assertEqual(3.463, data["battery_max_cell_voltage"])
        self.assertFalse(CELL_ENERGY_SENSORS & set(data))
        self.assertFalse(CELL_ENERGY_SENSORS & self.sensor_ids())
        self.assertIn("battery_soc", self.sensor_ids())

        # the longer read is not tried again
        self.commands.clear()
        data = self.loop.run_until_complete(self.read_runtime_data())
        self.assertEqual(231, len(data))
        self.assertNotIn(self._READ_BATTERY_INFO, self.commands)
        self.assertIn(self._READ_BATTERY_INFO_BASIC, self.commands)

    def test_longer_read_rejected(self):
        self.mock_response(self._READ_BATTERY_INFO, ILLEGAL_DATA_ADDRESS)
        self.mock_response(self._READ_BATTERY_INFO_BASIC, BASIC_CAPTURE)
        self.assert_falls_back_to_basic_read()

    def test_longer_read_unanswered(self):
        self.mock_response(self._READ_BATTERY_INFO, NO_RESPONSE)
        self.mock_response(self._READ_BATTERY_INFO_BASIC, BASIC_CAPTURE)
        self.assert_falls_back_to_basic_read()

    def test_capture_of_the_original_read(self):
        # What every older test class does: one 24 register capture for the battery.
        self.mock_response(self._READ_BATTERY_INFO, BASIC_CAPTURE)
        self.assert_falls_back_to_basic_read()

    def test_battery_registers_rejected_altogether(self):
        self.mock_response(self._READ_BATTERY_INFO, ILLEGAL_DATA_ADDRESS)
        data = self.read_all()

        # unchanged behaviour: no battery values, no further attempts
        self.assertFalse(self._has_battery)
        self.assertNotIn("battery_soc", data)
        self.assertNotIn("battery_soc", self.sensor_ids())

    def test_communication_failure_is_not_a_fallback(self):
        self.mock_response(self._READ_BATTERY_INFO, NO_RESPONSE)

        self.loop.run_until_complete(self.read_device_info())
        with self.assertRaises(RequestFailedException):
            self.loop.run_until_complete(self.read_runtime_data())

        # still undecided, the longer read is tried again next time
        self.assertIsNone(self._has_battery_cell_energy)
        self.mock_response(self._READ_BATTERY_INFO, EXTENDED_CAPTURE)
        data = self.loop.run_until_complete(self.read_runtime_data())
        self.assertIs(True, self._has_battery_cell_energy)
        self.assertEqual(1711.6, data["battery_cell_charge_total"])
