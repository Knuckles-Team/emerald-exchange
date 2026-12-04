"""XRP Ledger agent wallet, payments, trust lines, escrow and DEX tools.

CONCEPT:EX-AHE.harness.ee-8. Testnet is the default network; mainnet connects
only behind an explicit production opt-in row (``safety.PRODUCTION_OPTIN_ROWS``).
Every mutating operation previews first and executes only after a confirmation
bound to the exact transaction, through the governed write-back path. The
``xrpl-py`` library is imported lazily, only where a key is created or a
transaction is signed.
"""
