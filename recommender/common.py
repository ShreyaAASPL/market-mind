"""What both backends share: the answer as received, its failure, and the check before a call.

Part of ST-118 and ST-119 (ADR-0023 D7 and D8). Only shared things sit here, so neither
backend imports the other.
"""

# TB-2: an Exchange holds what came back across the boundary. It is untrusted until the
# backend's answer reader and then the step have checked it (E-113).

from dataclasses import dataclass
from datetime import datetime

from recommender.inference import (
    Backend,
    BackendMismatch,
    CallRequest,
    GatewayError,
)


@dataclass(frozen=True, slots=True, kw_only=True)
class Exchange:
    """A backend's answer exactly as received, before anything reads it (INV-025).

    Attributes:
        raw_answer: The whole answer as text, exactly as it arrived.
        answered_from: The host, and the port if the address names one, that answered.
            Read from the answer's address, never from the request (ADR-0023 D5).
        started_at: When the request was sent, in UTC.
        finished_at: When the answer was complete, in UTC.
    """

    raw_answer: str
    answered_from: str
    started_at: datetime
    finished_at: datetime


class UnreadableAnswer(GatewayError):
    """An answer arrived but could not be read. It keeps the answer as received (INV-025).

    Not retried: the same answer would be read the same way (E-45).

    Attributes:
        exchange: The answer exactly as received, for the step to log (E-46).
    """

    def __init__(self, reason: str, exchange: Exchange) -> None:
        """Hold the reason and the answer as received.

        Args:
            reason: Why the answer could not be read. Never holds a key.
            exchange: The answer exactly as received.
        """
        super().__init__(reason)
        self.exchange = exchange


def refuse_other_backend(request: CallRequest, backend: Backend) -> None:
    """Refuse a request whose Model Version names another backend (ADR-0023 D4).

    Every gateway calls this first, so a request never reaches the wrong backend.

    Args:
        request: The step's call.
        backend: The backend of the gateway that was asked to make the call.

    Raises:
        BackendMismatch: The request's Model Version names a backend other than `backend`.
    """
    named = request.model.backend
    if named != backend:
        raise BackendMismatch(
            f"Model Version {request.model.model_version_id} names {named.value}; "
            f"this gateway serves {backend.value}"
        )
