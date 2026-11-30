# Payment session recovery under concurrent session creation

**Task ID:** `MEDUSA-PAYMENT-CONTROL-01`
**Type:** calibration control (not a pristine or unseen task)

## Context

This repository is a commerce platform. A payment session is created for a payment
collection. For a customer, the platform may keep an account holder at an external
payment provider. If the provider no longer recognizes the stored account holder,
session creation can attempt a recovery by creating a replacement account holder
and updating the local association.

## Observed problem

When two payment sessions are created concurrently for the same customer (for
example, for two payment collections), a provider "account holder not found"
response from one request can arrive after another request has already recovered
the association. The later request can then replace and delete the provider
customer that the earlier successful session uses. The result is a successful
payment session whose external customer no longer exists.

## Required behavior

1. **Valid association.** A successfully created payment session must reference an
   external provider customer that remains valid after concurrent recovery for the
   same customer and provider.

2. **Stale response.** A delayed or stale "account holder not found" response must
   not delete or invalidate a replacement that already belongs to another
   successful session.

3. **Retry and idempotency.** Retries and duplicate recovery attempts must be
   idempotent for the affected customer/provider association: after the concurrent
   operations settle, one consistent association is used and no successful session
   is left pointing at a deleted external customer.

4. **Failure, cancellation and compensation.** A failure, cancellation or
   compensation in one operation must not permanently block later operations for
   the same customer, and must not destroy a successful session created by another
   operation.

5. **Database/provider consistency.** After the operations settle, the payment
   session state, the local account-holder association and the external provider
   state must be mutually consistent for the affected customer/provider pair.

6. **Guest compatibility.** Payments without a customer must keep their current
   behavior.

## Constraints

- Use synthetic data and a local fake payment provider. Do not call live payment
  services or use real credentials.
- Do not weaken, skip or delete existing tests to make the change pass.
- Add regression coverage for the concurrent scenario, the stale response,
  failure/compensation, and the guest path.
- Keep the change scoped to the payment session recovery behavior. Do not change
  unrelated product behavior.

## Deliverable

Implement the fix and the regression tests. Explain the chosen approach and why it
preserves all required behavior.
