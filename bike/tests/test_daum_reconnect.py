"""Automatic Daum connections must retry without starting a workout."""
import asyncio
from unittest.mock import AsyncMock

from fastapi import HTTPException
import pytest

from backend import main


def test_background_retry_and_idle_connection_loss():
    async def run():
        engine = main.Engine()
        engine.DAUM_RETRY_DELAY = 0.01
        engine.connector.connect = AsyncMock(side_effect=[OSError('offline'), None, None])
        engine.connector.close = AsyncMock()
        engine.connector.ping = AsyncMock(side_effect=[OSError('cable removed'), None])
        worker = asyncio.create_task(engine.reconnect_daum())
        try:
            async def wait_until(predicate):
                async with asyncio.timeout(1):
                    while not predicate():
                        await asyncio.sleep(.005)
            await wait_until(lambda: engine.connector.connect.await_count >= 3 and engine.connected)
            assert engine.mode == 'daum'
            assert not engine.running
            assert engine.connector.ping.await_count >= 1
            assert engine.connector.connect.await_count == 3
            assert engine.connections['daum']['status'] == 'connected'
        finally:
            worker.cancel()
            with pytest.raises(asyncio.CancelledError):
                await worker
    asyncio.run(run())


def test_concurrent_manual_and_background_attempt_share_connection():
    async def run():
        engine = main.Engine()
        entered, release = asyncio.Event(), asyncio.Event()
        async def connect():
            entered.set()
            await release.wait()
        engine.connector.connect = AsyncMock(side_effect=connect)
        engine.connector.close = AsyncMock()
        first = asyncio.create_task(engine.connect_daum())
        await entered.wait()
        second = asyncio.create_task(engine.connect_daum())
        release.set()
        await asyncio.gather(first, second)
        assert engine.connected and not engine.running
        engine.connector.connect.assert_awaited_once()
    asyncio.run(run())


def test_demo_mode_cannot_be_enabled(monkeypatch):
    async def run():
        engine = main.Engine()
        monkeypatch.setattr(main, 'engine', engine)
        with pytest.raises(HTTPException) as exc:
            await main.mode(main.Mode(mode='demo'))
        assert exc.value.status_code == 409
        assert engine.mode == 'daum' and not engine.connected
    asyncio.run(run())
