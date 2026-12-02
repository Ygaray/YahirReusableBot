"""R2-01 design probe (scratch, pure discord.py 2.7.1, no hub code): which owner-holding design removes
write routes instead of guarding them. Two stand-alone View classes model the two candidates:
  GUARD   : owner in vars(self)['_owner'] + __setattr__/__delattr__ sharing one predicate (the fix_hint route)
  HOLDER  : owner in a module-private WeakKeyDictionary written only by __init__; `_owner` and `owner` are ONE
            read-only property (setter and deleter call one refusal), __init__ refuses a second run
Both carry the plan's MRO-derived __setattr__ rule (non-data descriptor names refused; data descriptors forwarded)."""
from __future__ import annotations
import asyncio, copy, types, weakref
import discord
import pytest

def _mro_value(obj, name):
    for k in type(obj).__mro__:
        if name in vars(k):
            return vars(k)[name]
    return None

def _descriptor_names(obj):
    return sorted(n for n in vars(obj) if hasattr(type(_mro_value(obj, n)), "__get__"))

def _fixed(*_a):
    raise TypeError("PanelCloneView: the owner is fixed at construction. Nothing was changed.")

class _Gate:
    def __init__(self, allowed): self.allowed = allowed
    async def interaction_check(self, i): return i.user.id == self.allowed

class Guard(discord.ui.View):
    def __init__(self, owner):
        super().__init__(timeout=None)
        self._owner = owner
    def _refuse(self, name):
        if name == "_owner" and "_owner" in vars(self):
            _fixed()
    def __setattr__(self, name, value):
        v = _mro_value(self, name)
        if hasattr(type(v), "__get__") and not hasattr(type(v), "__set__"):
            raise TypeError("shadow")
        self._refuse(name); super().__setattr__(name, value)
    def __delattr__(self, name):
        self._refuse(name); super().__delattr__(name)
    async def interaction_check(self, i): return await self._owner.interaction_check(i)

_OWNERS: "weakref.WeakKeyDictionary[Holder, object]" = weakref.WeakKeyDictionary()

class Holder(discord.ui.View):
    def __init__(self, owner):
        if self in _OWNERS:
            _fixed()
        super().__init__(timeout=None)
        _OWNERS[self] = owner
    def __setattr__(self, name, value):
        v = _mro_value(self, name)
        if hasattr(type(v), "__get__") and not hasattr(type(v), "__set__"):
            raise TypeError("shadow")
        super().__setattr__(name, value)
    owner = property(lambda self: _OWNERS.get(self), _fixed, _fixed)
    _owner = owner
    async def interaction_check(self, i): return await self._owner.interaction_check(i)

class _Btn(discord.ui.Button):
    def __init__(self, hits): super().__init__(label="p", custom_id="mk:probe", row=0); self.hits = hits
    async def callback(self, i): self.hits.append(i.user.id)

def _tap(uid):
    resp = types.SimpleNamespace(is_done=lambda: True)
    return types.SimpleNamespace(user=types.SimpleNamespace(id=uid, bot=False), data={"custom_id": "mk:probe", "component_type": 2},
                                 message=types.SimpleNamespace(id=999), response=resp)

ROUTES = {
    "a-assign": lambda c, o: setattr(c, "_owner", o),
    "a-owner-assign": lambda c, o: setattr(c, "owner", o),
    "b-del-then-assign": lambda c, o: (delattr(c, "_owner"), setattr(c, "_owner", o)),
    "c-object-setattr": lambda c, o: object.__setattr__(c, "_owner", o),
    "c-object-delattr-then-setattr": lambda c, o: (object.__delattr__(c, "_owner"), object.__setattr__(c, "_owner", o)),
    "d-vars-write": lambda c, o: vars(c).__setitem__("_owner", o),
    "d-dict-update": lambda c, o: c.__dict__.update(_owner=o, owner=o),
    "f-reinit": lambda c, o: type(c).__init__(c, o),
}

def _run(cls, route):
    hits, outcome = [], "accepted"
    async def main():
        nonlocal outcome
        good, bad = _Gate(111), _Gate(222)
        clone = cls(good); clone.add_item(_Btn(hits))
        store = discord.ui.view.ViewStore.__new__(discord.ui.view.ViewStore); store.__init__(None)
        store.add_view(clone, 999)
        try:
            ROUTES[route](clone, bad)
        except (TypeError, AttributeError) as e:
            outcome = f"refused ({type(e).__name__}: {e})"
        store.dispatch_view(2, "mk:probe", _tap(222))
        for _ in range(10): await asyncio.sleep(0)
        return clone, good
    clone, good = asyncio.run(main())
    return hits, outcome, clone._owner is good, _descriptor_names(clone)

@pytest.mark.parametrize("cls", [Guard, Holder], ids=["GUARD", "HOLDER"])
@pytest.mark.parametrize("route", list(ROUTES))
def test_route(cls, route):
    hits, outcome, same, shadows = _run(cls, route)
    print(f"\n{cls.__name__:6} {route:32} hits={hits} owner_unchanged={same} outcome={outcome!s:.60} shadows_in_vars={shadows}")
    assert hits == [] and same, f"{cls.__name__} {route}: owner changed (hits={hits}, owner_unchanged={same})"

def test_holder_discord_internals():
    async def main():
        good = _Gate(111)
        c = Holder(good)
        c.timeout = 900.0                      # interactions.py:1103 / webhook/async_.py:1877 (data descriptor, forwarded)
        assert c.timeout == 900.0 and "timeout" not in vars(c)
        store = discord.ui.view.ViewStore.__new__(discord.ui.view.ViewStore); store.__init__(None)
        store.add_view(c, 999)                 # discord.py writes view._cache_key (view.py:963): plain data
        assert c._cache_key == 999
        assert _descriptor_names(c) == []      # R13 premise: normal operation leaves no descriptor name in vars
        assert c.owner is good and c._owner is good
        cp = copy.copy(c)                      # a copy the hub did not construct has no recorded owner
        assert cp._owner is None
        c.stop(); assert c.is_finished()
    asyncio.run(main())
    # off-loop construction (FR-070 path: build_render_view refuses off-loop, but the class itself must not break)
    c2 = Holder(_Gate(111)); assert c2._owner is not None
    # the R10 lever: the module-private mapping (Out of model 1) is the only write that changes the owner
    _OWNERS[c2] = discord.ui.View(); assert isinstance(c2._owner, discord.ui.View)
