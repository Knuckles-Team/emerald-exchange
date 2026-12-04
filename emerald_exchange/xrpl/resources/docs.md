# XRP Ledger tools

Testnet is the default network. Mainnet connects only behind a production
opt-in row; a refused network makes no network call.

Every mutating tool previews first. The preview returns the decoded
transaction, the fee in drops, the account sequence and a `plan_digest`. To
execute, call the same tool with `execute=true` and a `confirmation` of that
exact plan: `{confirmed_by, confirmed_at_ms, plan_digest}`. A different plan, or
no confirmation, is refused with `SIGN_NOT_CONFIRMED`.

Every outbound value passes the spending limit check and the kill switch before
anything is signed. Every transaction carries the agent `SourceTag` and one
`agent-attribution` memo, so the audit trail is read back from the ledger.

Amounts are decimal strings. XRP is in whole XRP (six places); RLUSD uses the
issuer configured for the network, with no default.
