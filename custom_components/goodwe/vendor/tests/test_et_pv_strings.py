"""Which PV string sensors an ET inverter offers (PR 179 combined with PR 138 and PR 169)."""

import asyncio
from unittest import TestCase

from goodwe.et import ET
from goodwe.protocol import ProtocolCommand, ProtocolResponse


class _ET(ET):
    """ET inverter answering with the given identity and zeros for everything else."""

    def __init__(self, serial: str, model: str, rated_power: int, extended_model: bytes = b""):
        super().__init__("localhost", 8899)
        self._info = (
            (101).to_bytes(2, "big") + rated_power.to_bytes(2, "big") + b"\x00\x01"
            + serial.encode() + model.ljust(10).encode() + bytes(10)
            + b"04029-01-S10" + b"02041-01-S00"
        )
        self._extended_model = extended_model.ljust(32, b"\x00")

    async def _read_from_socket(self, command: ProtocolCommand) -> ProtocolResponse:
        data = {
            self._READ_DEVICE_VERSION_INFO: self._info,
            self._READ_DEVICE_MODEL: self._extended_model,
        }.get(command, bytes(80))
        return ProtocolResponse(bytes(5) + data + bytes(2), command)


class TestPvStrings(TestCase):

    def _strings(self, *identity) -> set[str]:
        inverter = _ET(*identity)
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

    def test_three_mppt_model_known_by_its_legacy_name_only(self):
        """The longer name of PR 169 must not hide the legacy name PR 179 looks for."""
        self.assertEqual(
            {"vpv1", "vpv2", "vpv3"},
            self._strings("9012KEUB00000000", "GW10K-ET20", 12000, b"GW10K-ET-20"),
        )

    def test_four_mppt_model_known_by_its_extended_name_only(self):
        """This name does not fit the ten characters of the legacy field."""
        self.assertEqual(
            {"vpv1", "vpv2", "vpv3", "vpv4"},
            self._strings("9010KXXX00000000", "GWGWGW", 10000, b"GW10K-EHA-G20"),
        )


class TestModelName(TestCase):

    def _model_name(self, legacy: str, extended: bytes) -> str | None:
        inverter = _ET("9025KNBG00000000", legacy, 20480, extended)
        asyncio.run(inverter.read_device_info())
        return inverter.model_name

    def test_extended_name_wins(self):
        self.assertEqual("GW25K-ETA-G20", self._model_name("GWGWGW", b"GW25K-ETA-G20"))

    def test_unprintable_answer_falls_back_to_the_legacy_name(self):
        self.assertEqual("GW25K-ET", self._model_name("GW25K-ET", bytes(range(1, 10))))
