# Hub ask HA-2: registration proof (a fold into the HA-1 hub plan unit; teamlead T-6474, Q-743)

Asker: GSD-alert-bot, unit 308 (code-alerts-p1-plan). Source: phase-1 `01-CONTEXT.md:585` (D-58 s9), the equality form in
D-71 (s10), the answer-time use in D-2818 (2), all at GSD-alert-bot `cloud/p4-s9-fold-p1` @d8b0765. It ships in the same
hub unit and the same repin as HA-1. Domain-free: any bot that hands `build_client` a PanelKit can use it.

## What it is for

A consumer gets a fail-closed runtime check that the live discord Client carries only what `build_client`
registered. App code never touches the client (the consumer's import/attribute allowlist), so the check has to be
done by the hub, which owns the client.

## API (`yahir_reusable_bot.discord`)

1. `registration_proof(client) -> list[str]`: an empty list means clean. Each entry is one human-readable mismatch, text
   only (no discord objects). A mismatch is any of these:
   - **view store:** the client's view store holds any view other than the PanelKit passed as `view=` and that kit's
     own `build_render_view` clones (`PanelCloneView`, D-2794);
   - **dynamic items:** any dynamic item is registered;
   - **event attributes:** the set of `on_*` attributes on the client is not EQUAL to the set `build_client`
     installed, by name and by function identity. Extra, changed and missing each count as a mismatch (D-71: both
     directions);
   - **listeners:** `client._listeners` / `extra_events` are not EQUAL to what `build_client` installed (same rule).

   `build_client` records its installed set at build time. The proof compares against that record, never against a
   list of forms.
2. The hub runs it at the end of `build_client`'s `setup_hook`, and keeps the result.
3. `BotThread.registration_mismatches(*, fresh: bool = False, timeout: float = 2.0) -> list[str] | None`:
   - `fresh=False`: the `setup_hook` result, or None until `setup_hook` has run.
   - `fresh=True` (for D-2818 (2), the answer-time proof): re-runs `registration_proof` ON THE BOT'S EVENT LOOP
     (`run_coroutine_threadsafe` or equivalent; never reads client state from the caller's thread), so it is safe to
     call from a worker thread. It fails closed: a timeout, a stopped loop, or an exception inside the proof returns
     a one-entry list naming the reason (for example `["proof unavailable: timeout"]`), never `[]`. It never raises
     to the caller. Before `setup_hook`, it returns None.

## Rows the hub unit should carry (red-first)

- A clean client after `setup_hook` gives `[]`; before it, `registration_mismatches()` is None.
- One row per mismatch kind, each giving a non-empty list naming it:
  - an extra view;
  - a dynamic item;
  - an extra `on_*` (`client.on_interaction = h` set after setup);
  - a changed `on_*` (`on_message` swapped);
  - a missing hub `on_*`;
  - an extra listener;
  - a missing listener.
- A `PanelCloneView` clone of the kit built after taps stays clean.
- `fresh=True` from a non-loop thread sees a mutation made after setup.
- Fail-closed results, each non-empty, never `[]`: the timeout, the stopped loop and a raising proof.
- Mutants: comparing as a subset instead of equality (the missing-`on_*` row goes red); reading on the caller thread
  (an assertion on the loop thread); `[]` returned on timeout.

## How 308 uses it (for the hub reviewer's context only)

- **Startup:** if `registration_mismatches()` is non-empty, there is no panel; questions go to the DM as text.
- **Every tap, just before `yrig answer`:** `registration_mismatches(fresh=True)`. Anything but `[]` refuses the tap
  (D-2818).
- App code reads nothing else of the client.
