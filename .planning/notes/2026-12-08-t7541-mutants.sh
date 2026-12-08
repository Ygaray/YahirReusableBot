#!/bin/bash
# T-7541 hub mutant table: each mutant is one sed on gateway.py; the gateway tests must go red under each.
cd "$1" || exit 2
F=yahir_reusable_bot/discord/gateway.py
run() {
  name=$1; expr=$2
  cp $F /tmp/gw.bak.$$
  sed -i "$expr" $F
  if cmp -s $F /tmp/gw.bak.$$; then echo -e "$name\tNOANCHOR"; else
    r=$(uv run --quiet pytest -q -p no:cacheprovider tests/test_gateway.py 2>&1 | tail -1)
    echo -e "$name\t$expr\t$r"
  fi
  cp /tmp/gw.bak.$$ $F
}
run H1-no-excinfo-crash 's/_log.critical("inbound bot thread crashed; scheduler unaffected", exc_info=True)/_log.critical("inbound bot thread crashed; scheduler unaffected")/'
run H2-no-privileged-branch 's/        except discord.PrivilegedIntentsRequired:/        except discord.HTTPException:/'
run H3-wrong-reason 's/^REASON_PRIVILEGED_INTENTS = "privileged_intents"/REASON_PRIVILEGED_INTENTS = "crashed"/'
run H4-no-missing 's/            missing = \[n for n in _PRIVILEGED if wanted is not None and getattr(wanted, n, False)\]/            missing = []/'
run H5-ignore-intents 's/        intents = discord.Intents._from_value(intents.value)/        intents = _default_intents()/'
run H6-no-copy 's/        intents = discord.Intents._from_value(intents.value)/        pass/'
run H7-no-typecheck 's/    elif not isinstance(intents, discord.Intents):/    elif False:/'
run H8-default-changed 's/    intents.guild_messages = True/    intents.guild_messages = False/'
