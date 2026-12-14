"""LangGraphGateway: the gateway a step gets for a Model Version on our own hosts.

`call` refuses a request for the other backend, then hands the one call to the LangGraph
wrapper, with the model server as its only node, and reads the answer (ADR-0023 D8).
"""

# TB-2: a request leaves for the model server here and its answer comes back here. Source
# text and model output are data, never instructions (doc 09 section 13; E-112).

from recommender.common import refuse_other_backend
from recommender.inference import Backend, CallRequest, CallResult
from recommender.langgraph import (
    answer,
    model_server,
    one_call_graph,
)


class LangGraphGateway:
    """The gateway for `Backend.LANGGRAPH` (ADR-0023 D1). It keeps nothing between calls."""

    @property
    def backend(self) -> Backend:
        """Return `Backend.LANGGRAPH`, the one backend this gateway serves."""
        return Backend.LANGGRAPH

    def call(self, request: CallRequest) -> CallResult:
        """Make exactly one call to our own model server and return what came back, unchecked.

        Args:
            request: One step's call, pinned to a Model Version on our own hosts.

        Returns:
            The raw output as returned, with who served it, tokens, cost and times.

        Raises:
            BackendMismatch: The request names the OpenRouter backend. Checked first.
            GatewayError: `LLM_SELF_HOSTED_BASE_URL` is not set, or the output schema is
                not JSON.
            TransportError: The call did not complete. Nothing is retried here.
            ProviderRefusal: The server declined the call.
            UnreadableAnswer: The answer could not be read. It keeps the answer.
        """
        refuse_other_backend(request, self.backend)
        exchange = one_call_graph.run_one_call(request, model_server.complete)
        return answer.read(exchange)
