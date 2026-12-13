"""Remote key is deliberate, serialized and never implies a screen was read."""
import asyncio
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException

from backend import main
from backend.devices import Daum, frame


class Writer:
    def __init__(self):
        self.sent = []

    def write(self, data):
        self.sent.append(data)

    async def drain(self):
        await asyncio.sleep(0)


def test_enter_press_and_release_are_adjacent_on_wire():
    async def run():
        device = Daum()
        device.reader, device.writer = asyncio.StreamReader(), Writer()
        device.reader.feed_data(b'\x06' + frame('U10EP') + b'\x06' + frame('U10ER') + b'\x06' + frame('V00201'))
        _, version = await asyncio.gather(device.press_enter(), device.command('V00'))
        assert version == '201'
        assert device.writer.sent == [frame('U10EP'), b'\x06', frame('U10ER'), b'\x06', frame('V00'), b'\x06']
    asyncio.run(run())


def test_enter_failure_still_attempts_release():
    async def run():
        device = Daum()
        device._command_locked = AsyncMock(side_effect=[ConnectionError('failed'), 'ER'])
        with pytest.raises(ConnectionError, match='failed'):
            await device.press_enter()
        assert [call.args[0] for call in device._command_locked.await_args_list] == ['U10EP', 'U10ER']
    asyncio.run(run())


def test_enter_requires_both_device_echoes():
    async def run():
        device = Daum()
        device._command_locked = AsyncMock(side_effect=['EP', 'no'])
        with pytest.raises(ConnectionError, match='nicht bestätigt'):
            await device.press_enter()
    asyncio.run(run())


def test_enter_requires_connected_idle_device(monkeypatch):
    async def run():
        engine = main.Engine()
        monkeypatch.setattr(main, 'engine', engine)
        engine.daum.press_enter = AsyncMock()
        body = main.ConnectionRequest()
        with pytest.raises(HTTPException) as error:
            await main.daum_enter(body)
        assert error.value.status_code == 409
        engine.connected = True
        engine.running = True
        with pytest.raises(HTTPException) as error:
            await main.daum_enter(body)
        assert error.value.status_code == 409
        engine.running = False
        engine.control_owner = 'zwift'
        with pytest.raises(HTTPException) as error:
            await main.daum_enter(body)
        assert error.value.status_code == 409
        engine.control_owner = 'local'
        await main.daum_enter(body)
        engine.daum.press_enter.assert_awaited_once()
    asyncio.run(run())
