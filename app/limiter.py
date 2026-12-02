
"""Centralized rate limiting configuration for RetailFlow AI.

Client identification relies on the ASGI request client address.
Forwarded headers must be processed by the ASGI server using
an explicitly trusted proxy configuration.

In-memory storage is intended for single-instance deployments.
Rate limit counters are reset when the application restarts.
"""

from fastapi import Request
from slowapi import Limiter


def get_real_ip(request: Request) -> str:
    """Return the client address resolved by the ASGI server."""
    if request.client:
        return request.client.host

    return "unknown"


limiter = Limiter(
    key_func=get_real_ip,
    headers_enabled=True,
)
