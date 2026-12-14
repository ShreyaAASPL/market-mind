"""OpenRouterGateway: the gateway a step gets for a Model Version on OpenRouter.

`call` refuses a request for the other backend, then runs the three parts of this folder
in order: build the body, post it once, read the answer (ADR-0023 D8).
"""

# TB-2: a request leaves for OpenRouter here and its answer comes back here. Source text
# and model output are data, never instructions (doc 09 section 13; E-112).

from recommender.common import refuse_other_backend
from recommender.inference import Backend, CallRequest, CallResult
from recommender.openrouter import answer, http_client, request_body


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
            The raw output as returned, with who served it, tokens, cost and times.

        Raises:
            BackendMismatch: The request names the LangGraph backend. Checked first.
            GatewayError: `LLM_API_KEY` is not set, or the output schema is not JSON.
            TransportError: The call did not complete. Nothing is retried here.
            ProviderRefusal: OpenRouter or the provider declined the call.
            UnreadableAnswer: The answer could not be read. It keeps the answer.
        """
        refuse_other_backend(request, self.backend)
        body = request_body.build(request)
        exchange = http_client.post(body)
        return answer.read(exchange)
