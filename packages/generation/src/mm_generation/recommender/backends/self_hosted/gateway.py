"""SelfHostedGateway: the gateway a step gets for a Model Version on our own hosts.

A stub (ST-118; ADR-0023 D7). `call` refuses a request for the other backend, then hands
the one call to the LangGraph wrapper, with the model server as its only node, and reads
the answer. Each part raises `NotImplementedError` until a later story builds it, once
the server is chosen (Q-43) and hosting is decided (ADR-0007; ADR-0023 D6).
"""

# TB-2: a request leaves for the model server here and its answer comes back here. Source
# text and model output are data, never instructions (doc 09 section 13; E-112).

from mm_generation.recommender.backends.common import refuse_other_backend
from mm_generation.recommender.backends.self_hosted import (
    answer,
    langgraph_wrapper,
    model_server,
)
from mm_generation.recommender.inference import Backend, CallRequest, CallResult


class SelfHostedGateway:
    """The gateway for `Backend.SELF_HOSTED` (ADR-0023 D1). It keeps nothing between calls."""

    @property
    def backend(self) -> Backend:
        """Return `Backend.SELF_HOSTED`, the one backend this gateway serves."""
        return Backend.SELF_HOSTED

    def call(self, request: CallRequest) -> CallResult:
        """Make exactly one call to our own model server and return what came back, unchecked.

        Args:
            request: One step's call, pinned to a Model Version on our own hosts.

        Returns:
            Nothing yet: this is a stub.

        Raises:
            BackendMismatch: The request names the OpenRouter backend. Checked first.
            NotImplementedError: Otherwise, always: the backend is not built.
        """
        refuse_other_backend(request, self.backend)
        exchange = langgraph_wrapper.run_one_call(request, model_server.complete)
        return answer.read(exchange)
