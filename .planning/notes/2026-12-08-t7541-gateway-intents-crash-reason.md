# T-7541: gateway crash reason, crash traceback, caller-chosen intents (design note)

Asked by: GSD-alert-bot (teamlead T-7541; director T-7533). Branch `fix/gateway-crash-reason` off main 509283e (v0.5.0).

## What happened
GSD-alert-bot's first deploy that ran the hub gateway (a3c355c, 2026-12-08 20:34Z) died 1 s after `setup_hook` with
only `inbound bot thread crashed; scheduler unaffected` and `death_reason() == "crashed"`. `BotThread._run` caught
the exception in its bare `except Exception` and logged no `exc_info`, so the cause reached neither the journal nor
any file. Strong suspect (Yahir is checking the portal): `build_client` asks for the privileged `message_content`
intent; with its portal toggle off, Discord closes 4014 at IDENTIFY and discord.py raises
`PrivilegedIntentsRequired` (discord/client.py:774-775), which is not `LoginFailure`.

## Changes (all additive; no existing name, signature default or behaviour changes)
1. The crash log carries the traceback: `_log.critical("inbound bot thread crashed; ...", exc_info=True)`. The
   rendered text goes through the consumer's log chain (the hub's `RedactingWriter` is the backstop, as for the
   existing `_log.exception` calls in panelkit.py); discord.py exception text carries no token.
2. `REASON_PRIVILEGED_INTENTS = "privileged_intents"`: `PrivilegedIntentsRequired` gets its own death reason and a
   CRITICAL line naming the requested privileged intents (`missing=[...]` from the client's intents, among members,
   presences, message_content) and the portal path, with `exc_info`.
3. `build_client(..., intents=None)`: omitted = the three intents as today (guilds, guild_messages, message_content),
   so every existing consumer is unchanged. Given = a `discord.Intents` (else `TypeError`), copied at build. The
   `on_ready` message_content assertion runs only for the default set.

## Does GSD-alert-bot need message_content? No. Which way we go: (3), the bot asks only for `guilds`.
- Its gateway `on_message` is a no-op (GSD-alert-bot `gsdalertbot/wiring.py:92`, `_noop`): it reads no message over the
  gateway at all.
- DM text arrives over REST (`RestDiscordDM.messages_after`), and DM content is not gated by the intent.
- Panel taps arrive as interactions (INTERACTION_CREATE), which need no intent.
- It keeps `guilds` (discord.py's channel/guild cache, used when views dispatch); `guild_messages` is unused.
So after the repin the bot passes `intents=<none + guilds>` and no longer needs the portal toggle. The hub default is
kept for other consumers (WeatherBot reads `!panel` text). Fixing the bot only by flipping the portal toggle would also
work, but would keep a privileged permission the bot never uses.

## Not changed
No respawn or retry in the hub (a 4014 never recovers by retrying; the consumer's capped respawn already backs off).

## Ships
Hub tag (public repo: Yahir's to cut and push) -> GSD-alert-bot repin -> bot passes its intents. The bot's
deploy-smoke fix (GSD-alert-bot fix/gateway-smoke) does not wait for this.

## Evidence
- Mutants H1-H8 (`2026-12-08-t7541-mutants.sh`, results `2026-12-08-t7541-mutants.tsv`): each red on tests/test_gateway.py.
- Full suite at 7aa32ab: 1193 passed, 3 failed, all in tests/test_doc_drift.py (stale WeatherBot daemon path in HUMAN-UAT-PENDING.md:53, missing REQUIREMENTS.md, phantom phases/07 exemption). The same 3 fail at base 509283e (3 failed, 2 passed), so they predate this change and are not touched by it.
