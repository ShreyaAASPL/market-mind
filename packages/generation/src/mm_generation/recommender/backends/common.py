"""What both backends share: the answer as received, and the check made before any call.

Part of the stubs of ST-118 (ADR-0023 D7). Only these two things are shared, so neither
backend imports the other.
"""

# TB-2: an Exchange holds what came back across the boundary. It is untrusted until the
# backend's answer reader and then the step have checked it (E-113).

from dataclasses import dataclass
from datetime import datetime

from mm_generation.recommender.inference import Backend, BackendMismatch, CallRequest


@dataclass(frozen=True, slots=True, kw_only=True)
class Exchange:
    """A backend's answer exactly as received, before anything reads it (INV-025).

    Attributes:
        raw_answer: The whole answer as text, exactly as it arrived.
        started_at: When the request was sent, in UTC.
        finished_at: When the answer was complete, in UTC.
    """

    raw_answer: str
    started_at: datetime
    finished_at: datetime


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
