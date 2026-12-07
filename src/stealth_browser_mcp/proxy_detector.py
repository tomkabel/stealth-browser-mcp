"""Proxy detection and validation."""

import asyncio

import requests


class ProxyDetector:
    """Detect and validate local proxy availability."""

    @staticmethod
    async def is_port_listening(host: str, port: int, timeout: float = 2.0) -> bool:
        """
        Check if a port is accepting connections.

        Args:
            host: Hostname to check.
            port: Port number to check.
            timeout: Connection timeout in seconds.

        Returns:
            bool: True if port is listening, False otherwise.
        """
        try:
            _, writer = await asyncio.wait_for(
                asyncio.open_connection(host, port),
                timeout=timeout,
            )
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass
            return True
        except (asyncio.TimeoutError, OSError, ConnectionRefusedError):
            return False

    @staticmethod
    async def test_proxy_functionality(
        proxy_url: str,
        test_url: str = "http://example.com",
        timeout: float = 10.0,
    ) -> bool:
        """
        Test if proxy actually forwards requests.

        Args:
            proxy_url: Proxy URL to test.
            test_url: URL to request through the proxy.
            timeout: Request timeout in seconds.

        Returns:
            bool: True if proxy works, False otherwise.
        """
        try:
            response = await asyncio.to_thread(
                requests.get,
                test_url,
                proxies={"http": proxy_url, "https": proxy_url},
                timeout=timeout,
                allow_redirects=False,
            )
            return response.status_code < 500
        except Exception:
            return False
