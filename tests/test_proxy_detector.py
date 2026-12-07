import asyncio
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from stealth_browser_mcp.proxy_detector import ProxyDetector


class ProxyDetectorTests(unittest.IsolatedAsyncioTestCase):
    async def test_port_listening_true_for_open_socket(self):
        server = await asyncio.start_server(lambda r, w: w.close(), "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        try:
            self.assertTrue(await ProxyDetector.is_port_listening("127.0.0.1", port))
        finally:
            server.close()
            await server.wait_closed()

    async def test_port_listening_false_for_closed_port(self):
        server = await asyncio.start_server(lambda r, w: w.close(), "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        server.close()
        await server.wait_closed()
        self.assertFalse(
            await ProxyDetector.is_port_listening("127.0.0.1", port, timeout=0.5)
        )

    async def test_functionality_check_does_not_block_event_loop(self):
        def slow_get(*args, **kwargs):
            time.sleep(0.3)
            return mock.Mock(status_code=200)

        ticks = 0

        async def ticker():
            nonlocal ticks
            while True:
                await asyncio.sleep(0.02)
                ticks += 1

        with mock.patch("stealth_browser_mcp.proxy_detector.requests.get", slow_get):
            task = asyncio.create_task(ticker())
            ok = await ProxyDetector.test_proxy_functionality("http://127.0.0.1:1")
            task.cancel()
        self.assertTrue(ok)
        self.assertGreater(ticks, 5)

    async def test_functionality_false_on_request_error(self):
        with mock.patch(
            "stealth_browser_mcp.proxy_detector.requests.get",
            side_effect=OSError("refused"),
        ):
            self.assertFalse(
                await ProxyDetector.test_proxy_functionality("http://127.0.0.1:1")
            )


if __name__ == "__main__":
    unittest.main()
