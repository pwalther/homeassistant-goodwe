"""Which PV string sensors an ET inverter offers (PR 179 combined with PR 138)."""

import asyncio
from unittest import TestCase

from goodwe.et import ET
from goodwe.protocol import ProtocolCommand, ProtocolResponse


class _ET(ET):
    """ET inverter answering with the given identity and zeros for everything else."""

    def __init__(self, serial: str, model: str, rated_power: int):
        super().__init__("localhost", 8899)
        self._info = (
            (101).to_bytes(2, "big") + rated_power.to_bytes(2, "big") + b"\x00\x01"
            + serial.encode() + model.ljust(10).encode() + bytes(10)
            + b"04029-01-S10" + b"02041-01-S00"
        )

    async def _read_from_socket(self, command: ProtocolCommand) -> ProtocolResponse:
        data = self._info if command == self._READ_DEVICE_VERSION_INFO else bytes(80)
        return ProtocolResponse(bytes(5) + data + bytes(2), command)


class TestPvStrings(TestCase):

    def _strings(self, serial: str, model: str, rated_power: int) -> set[str]:
        inverter = _ET(serial, model, rated_power)
        asyncio.run(inverter.read_device_info())
        ids = {s.id_ for s in inverter.sensors()}
        return {s for s in ("vpv1", "vpv2", "vpv3", "vpv4") if s in ids}

    def test_three_mppt_model_below_15kw_keeps_pv3(self):
        self.assertEqual({"vpv1", "vpv2", "vpv3"}, self._strings("9012KEUB00000000", "GW10K-ET20", 12000))

    def test_two_mppt_model_below_15kw(self):
        self.assertEqual({"vpv1", "vpv2"}, self._strings("9010KETU00000000", "GW10K-ET", 10000))

    def test_platform_745_lv_keeps_all_strings(self):
        self.assertEqual({"vpv1", "vpv2", "vpv3", "vpv4"}, self._strings("58000ESC00000000", "GW6000ES20", 8800))

    def test_15kw_and_above_keeps_all_strings(self):
        self.assertEqual({"vpv1", "vpv2", "vpv3", "vpv4"}, self._strings("9025KNBG00000000", "", 20480))
