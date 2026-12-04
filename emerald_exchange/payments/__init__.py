"""Governed agent payments: rails, one governor, wallet seam.

CONCEPT:EX-AHE.harness.ee-8. Every outbound value, on every rail, is admitted by
:class:`~emerald_exchange.payments.governor.PaymentGovernor` before anything is
signed. Paper is the default rail and the default stage; no limit value is
hard-coded here.
"""
