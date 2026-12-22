# Data model

## State machine: OrderLifecycle

States: `PENDING` (first), `SUBMITTED`, `PARTIAL`, `FILLED`, `CANCELLED`, `REJECTED`. The last three are final.

| Event | From | To | Guard |
| --- | --- | --- | --- |
| `submit` | `PENDING` | `SUBMITTED` | the backend took the order |
| `reject` | `PENDING`, `SUBMITTED` | `REJECTED` | none |
| `partial_fill` | `SUBMITTED`, `PARTIAL` | `PARTIAL` | the filled amount rises |
| `fill` | `SUBMITTED`, `PARTIAL` | `FILLED` | the filled amount is the ordered one |
| `paper_fill` | `PENDING` | `FILLED` | the order is a paper order |
| `cancel` | `PENDING`, `SUBMITTED`, `PARTIAL` | `CANCELLED` | none |

Every other pair is refused with `ORDER_TRANSITION_REFUSED`.

## State machine: ExecutionStage

States: `paper` (first), `advisory`, `bounded_autonomous`. No state is final. The start in `bounded_autonomous` is refused by `EMERALD-OPS-R036`.

| Event | From | To | Guard |
| --- | --- | --- | --- |
| `promote` | `paper` | `advisory` | a report without an open point and the approval of a person |
| `promote` | `advisory` | `bounded_autonomous` | the same, and the stage may be started |
| `demote` | `advisory`, `bounded_autonomous` | a lower stage | none |

Every other pair is refused with `STAGE_SKIP_REFUSED`.
