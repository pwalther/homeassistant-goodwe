"""Eco charge / discharge on BP battery inverters (PR 167, PR 173 and PR 143 together).

BP inverters refuse AA55 multi-register writes, and those with ARM firmware
below 7 take the eco mode from the battery windows instead of the eco mode
registers. The simulated inverter remembers what is written, so the mode has to
survive being read back.
"""

import asyncio
from unittest import TestCase

from goodwe.es import ES
from goodwe.exceptions import RequestRejectedException
from goodwe.inverter import OperationMode
from goodwe.protocol import (
    Aa55ReadCommand,
    Aa55WriteCommand,
    Aa55WriteMultiCommand,
    ProtocolCommand,
    ProtocolResponse,
)


class _SimulatedES(ES):
    """ES family inverter holding registers, battery windows and the work mode."""

    def __init__(self, firmware: str, model: str, serial: str, multi_write: bool):
        super().__init__("localhost", 8899)
        self._info = (
            firmware.encode() + model.encode() + bytes(16) + serial.encode()
            + b"0360" + b"410-04001-05" + bytes(20)
        )
        self._multi_write = multi_write
        self.registers: dict[int, int] = {}
        self.windows = bytearray(12)
        self.mode = 0
        self.multi_writes = 0

    async def _read_from_socket(self, command: ProtocolCommand) -> ProtocolResponse:
        def answer(data: bytes) -> ProtocolResponse:
            return ProtocolResponse(bytes(7) + bytes(data) + bytes(2), command)

        payload = command.request[4:-2]
        if isinstance(command, Aa55WriteMultiCommand):
            if not self._multi_write:
                raise RequestRejectedException("NAK")
            self.multi_writes += 1
            values = payload[6:]
            for i in range(0, len(values), 2):
                self.registers[command.first_address + i // 2] = int.from_bytes(values[i:i + 2], "big")
        elif isinstance(command, Aa55WriteCommand):
            self.registers[command.first_address] = int.from_bytes(payload[-2:], "big")
        elif isinstance(command, Aa55ReadCommand):
            return answer(b"".join(
                self.registers.get(command.first_address + i, 0).to_bytes(2, "big")
                for i in range(command.value)
            ))
        elif command == self._READ_DEVICE_VERSION_INFO:
            return answer(self._info)
        elif command == self._READ_DEVICE_SETTINGS_DATA:
            settings = bytearray(90)
            settings[0:12] = self.windows
            settings[66:68] = self.mode.to_bytes(2, "big")
            return answer(settings)
        elif payload[:2] == b"\x03\x2c":
            self.windows[0:6] = payload[3:7] + b"\x00" + payload[7:8]
        elif payload[:2] == b"\x03\x2d":
            self.windows[6:12] = payload[3:7] + b"\x00" + payload[7:8]
        elif payload[:2] == b"\x03\x59":
            self.mode = payload[3]
        return answer(b"\x06")


class TestBpEcoMode(TestCase):

    def _round_trip(self, inverter: ES):
        async def run():
            await inverter.read_device_info()
            for mode in (
                OperationMode.ECO_CHARGE,
                OperationMode.ECO_DISCHARGE,
                OperationMode.GENERAL,
                OperationMode.ECO_CHARGE,
            ):
                await inverter.set_operation_mode(mode, 80)
                self.assertEqual(mode, await inverter.get_operation_mode())

        asyncio.run(run())

    def test_bp_writes_registers_one_by_one(self):
        for firmware in ("08087", "0808B"):
            for tag in ("BPS", "BPU"):
                with self.subTest(firmware=firmware, tag=tag):
                    inverter = _SimulatedES(firmware, "GW5000S-BP", f"95000{tag}00000000", False)
                    self._round_trip(inverter)
                    # 00:00-23:59, 80 % charge, every day: the values PR 167 read back
                    self.assertEqual(
                        [0x0000, 0x173B, 0xFFB0, 0xFF7F],
                        [inverter.registers[r] for r in range(0x701, 0x705)],
                    )

    def test_bp_with_old_firmware_uses_battery_windows(self):
        inverter = _SimulatedES("05053", "GW5000S-BP", "95000BPS00000000", False)
        self._round_trip(inverter)
        self.assertNotIn(0x701, inverter.registers)

    def test_other_es_models_keep_the_multi_register_write(self):
        inverter = _SimulatedES("1010B", "GW5048D-ES", "95048ESU00000000", True)
        self._round_trip(inverter)
        self.assertGreater(inverter.multi_writes, 0)
