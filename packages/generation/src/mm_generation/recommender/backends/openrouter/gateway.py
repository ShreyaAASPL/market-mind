"""OpenRouterGateway: the gateway a step gets for a Model Version on OpenRouter.

A stub (ST-118; ADR-0023 D7). `call` refuses a request for the other backend, then runs
the three parts of this folder in order. Each part raises `NotImplementedError` until a
later story builds it, once ADR-0005 and ADR-0022 are accepted and a spend cap is set
(ADR-0023 D6).
"""

# TB-2: a request leaves for OpenRouter here and its answer comes back here. Source text
# and model output are data, never instructions (doc 09 section 13; E-112).

from mm_generation.recommender.backends.common import refuse_other_backend
from mm_generation.recommender.backends.openrouter import answer, http_client, request_body
from mm_generation.recommender.inference import Backend, CallRequest, CallResult


class OpenRouterGateway:
    """The gateway for `Backend.OPENROUTER` (ADR-0023 D1). It keeps nothing between calls."""

    @property
    def backend(self) -> Backend:
        """Return `Backend.OPENROUTER`, the one backend this gateway serves."""
        return Backend.OPENROUTER

    def call(self, request: CallRequest) -> CallResult:
        """Make exactly one call through OpenRouter and return what came back, unchecked.

        Args:
            request: One step's call, pinned to a Model Version on OpenRouter.

        Returns:
            Nothing yet: this is a stub.

        Raises:
            BackendMismatch: The request names the self-hosted backend. Checked first.
            NotImplementedError: Otherwise, always: the backend is not built.
        """
        refuse_other_backend(request, self.backend)
        body = request_body.build(request)
        exchange = http_client.post(body)
        return answer.read(exchange)
