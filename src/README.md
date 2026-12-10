# src: the market-mind HTTP API

A small, layered API for stocks and recommendations. In-memory data for now; the layers are the point.

## Structure

```text
src/
├── pyproject.toml                    # the package: market-mind-api (FastAPI, uvicorn)
├── README.md
└── backend/
    ├── main.py                       # wires the layers; maps errors to status codes; /health
    ├── controllers/                  # HTTP in, HTTP out. No rules, no data access.
    │   ├── stock_controller.py
    │   └── recommendation_controller.py
    ├── services/                     # business rules. No HTTP, no storage details.
    │   ├── rules.py                  # rules shared by services (as_of, horizon)
    │   ├── stock_service.py
    │   └── recommendation_service.py
    ├── repositories/                 # data access. No rules.
    │   ├── interfaces.py             # abstract classes the services depend on
    │   ├── stock_repository.py
    │   ├── recommendation_repository.py
    │   ├── actor_repository.py
    │   └── sample_data.py            # made-up data for local runs and tests
    ├── models/                       # domain classes and API shapes
    │   ├── stock.py                  # Stock class: constructor, access levels, getters
    │   ├── recommendation.py
    │   ├── actor.py
    │   └── schemas.py                # request and response shapes (DTOs)
    └── core/                         # shared: config, errors, clock, cache
        ├── config.py
        ├── errors.py
        ├── clock.py
        └── cache.py                  # TTL cache with validated setters

tests/backend/                        # run by the repository's one command
├── test_stock_model.py   test_cache.py   test_services.py
├── test_api.py                       # status codes, headers, 405 on edits
└── test_layers.py                    # fails if a layer imports one it may not
```

Later, each in its own pull request: `src/frontend/` (stack not chosen), `src/pipelines/` (data preparation, after ADR-0006), `src/db/` (migrations, SP-02).

## Layers

```mermaid
flowchart LR
    UI[Frontend] -->|HTTP request| C[Controller]
    C -->|one method call| S[Service]
    S -->|interface| R[Repository]
    R --> D[(Data)]
    D --> R --> S --> C -->|HTTP response| UI
```

| Layer | Does | Never |
|---|---|---|
| Controller | Route, check format (types, required fields, header), call one service method | Business rules, data access |
| Service | Apply rules, decide, build the response | HTTP objects or status codes, SQL |
| Repository | Read and add records, filtered by `as_of` | Rules, update, delete |
| Model | Hold data and check its own values | HTTP, storage |

`tests/backend/test_layers.py` enforces this table.

## Run

```bash
uv sync
uv run uvicorn backend.main:app --reload       # then open http://127.0.0.1:8000/docs
uv run python -m pre_commit run --all-files     # every check, as CI runs it
```

## Endpoints

| Method | Path | Codes |
|---|---|---|
| GET | `/health` | 200 |
| GET | `/api/v1/stocks?market=IN&as_of=2026-12-01T00:00:00Z` | 200, 422 |
| GET | `/api/v1/stocks/{stock_id}?as_of=...` | 200, 404, 422 |
| GET | `/api/v1/recommendations?market=IN&horizon=3M&as_of=...` | 200, 422 |
| GET | `/api/v1/recommendations/{rec_id}?as_of=...` | 200, 404, 422 |
| POST | `/api/v1/recommendations` (header `X-Actor-Id`: an operator) | 201, 401, 403, 422 |
| POST | `/api/v1/recommendations/{rec_id}/decisions` (header: an approver) | 201, 401, 403, 404, 409, 422 |
| PUT, PATCH, DELETE | any recommendation | 405 |

Sample IDs are in `repositories/sample_data.py`. Example:

```bash
curl -X POST localhost:8000/api/v1/recommendations \
  -H "Content-Type: application/json" -H "X-Actor-Id: 10000000-0000-0000-0000-000000000001" \
  -d '{"stock_id":"20000000-0000-0000-0000-000000000001","horizon":"3M",
       "benchmark":"NIFTY-50-TRI","cost_model":"IN-RETAIL-v1","risk_result":"pass"}'
```

## Design decisions

| Decision | Why |
|---|---|
| Every read takes `as_of`; no time zone or a future time is refused | Use only what was knowable then (INV-010) |
| A stock delisted later still appears for earlier dates | Dropping it hides failures (INV-011) |
| No PUT, PATCH or DELETE; approval is a new decision record | The ledger is append-only (INV-021) |
| Only an operator records a draft; only an approver decides, once | AI proposes, a named human decides (INV-022, INV-027) |
| A failed risk check can never be approved | INV-005 |
| A request with an unknown field is refused | No profile data can slip in (RB-3) |
| Money uses `Decimal` | Exact (E-23) |
| Endpoints are sync (`def`) | No awaitable I/O yet; FastAPI runs them in a thread pool, so the in-memory stores use a lock. Switch to `async def` with an async database driver. |
| The stock list is cached per `(market, as_of)` | A past answer never changes, so it is safe to cache |
| Services raise our own errors; `main.py` maps them to status codes | Services stay free of HTTP |

## Training topics, and where they are

| Topic | Where |
|---|---|
| Class, public constructor, methods with typed inputs and return | `models/stock.py` |
| Access levels: public, `_protected`, `__private` | `models/stock.py` |
| Getters and setters with validation | `core/cache.py` (`ttl_seconds`, `max_entries`) |
| Getters without setters, on purpose | `models/stock.py`: recorded facts are not edited |
| Interface (abstract class) | `repositories/interfaces.py` |
| Inheritance | each in-memory repository; `CountingStockRepository` in the tests |
| Collections: list, dict, set, tuple, frozenset | repositories, `core/config.py` |
| Cache | `core/cache.py`, used by `services/stock_service.py` |
| Sync and async | the endpoints row above |
| REST: nouns, verbs, status codes | controllers |

The class from the session, corrected:

```python
# Before: class stock: def stock1(name='Mahi', price='200000'): total_return = price * shares
# - lowercase class name, no self, price is a string, shares is undefined,
#   a person's name as a default, and "price * shares" is a value, not a return.
@staticmethod
def position_value(price: Decimal, shares: int) -> Decimal:
    return price * shares
```

## Not done yet

- Real authentication. `X-Actor-Id` is a stand-in and must not reach production.
- PostgreSQL repositories, after SP-02 creates the tables.
- An ADR for this package. ADR-0012 places product code under `packages/`.
