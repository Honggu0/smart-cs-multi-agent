"""Block accidental external calls during engineering execution."""

import socket
from contextlib import ExitStack, contextmanager
from unittest.mock import patch


class NetworkAccessBlocked(AssertionError):
    pass


def _blocked(*args, **kwargs):
    raise NetworkAccessBlocked("Network access is forbidden in engineering mode")


@contextmanager
def offline_execution():
    # Enter inside an already-created event loop: Windows loop setup may use socketpair.
    with ExitStack() as stack:
        for target in ("create_connection", "getaddrinfo"):
            stack.enter_context(patch.object(socket, target, _blocked))
        for target in ("connect", "connect_ex"):
            stack.enter_context(patch.object(socket.socket, target, _blocked))
        yield
