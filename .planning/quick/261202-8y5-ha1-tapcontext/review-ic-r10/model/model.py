import sys, types, asyncio, gc
HERE = sys.argv[1]
# --- stubs (no repo import) ---
d = types.ModuleType("discord"); d.__path__ = []
class _Item: pass
class _Button(_Item):
    def __init__(self, *a, **k): pass
ui = types.SimpleNamespace(Item=_Item, Button=_Button, View=object)
d.ui = ui; d.ButtonStyle = types.SimpleNamespace(primary=1, secondary=2)
class Interaction: pass
d.Interaction = Interaction
class Embed:
    @classmethod
    def from_dict(cls, x): return cls()
d.Embed = Embed
sys.modules["discord"] = d
y = types.ModuleType("yahir_reusable_bot"); y.__path__ = []
yd = types.ModuleType("yahir_reusable_bot.discord"); yd.__path__ = []
pk = types.ModuleType("yahir_reusable_bot.discord.panelkit")
class PanelKit: pass
class PanelCloneView: pass
pk.PanelKit = PanelKit; pk.PanelCloneView = PanelCloneView
yd.panelkit = pk
sys.modules.update({"yahir_reusable_bot": y, "yahir_reusable_bot.discord": yd, "yahir_reusable_bot.discord.panelkit": pk})
sys.path.insert(0, HERE)
import tap_sketch as sk

class FakeInteraction(Interaction):  # "discord object"
    pass

# hub-side op: lives in a hub-named module so _is_hub_frame counts it
hubsrc = '''
async def op(state, embed, content, flag):
    inter = state.interaction
    return APP(state.kit)
'''
hubg = {"__name__": "yahir_reusable_bot.discord.fakeops"}
exec(hubsrc, hubg)

def walk(roots, limit=20000):
    seen=set(); hits=[]; stack=list(roots)
    while stack and len(seen)<limit:
        path,o=stack.pop()
        if id(o) in seen: continue
        seen.add(id(o))
        if isinstance(o,(Interaction,PanelKit)): hits.append(path+" -> "+type(o).__name__); continue
        if isinstance(o, BaseException):
            stack += [(path+".args",o.args),(path+".__cause__",o.__cause__),(path+".__context__",o.__context__),(path+".__traceback__",o.__traceback__)]
        elif isinstance(o, types.TracebackType):
            stack.append((path+".tb_frame",o.tb_frame))
            if o.tb_next is not None: stack.append((path+".tb_next",o.tb_next))
        elif isinstance(o, types.FrameType):
            stack += [(path+f".f_locals[{k}]",v) for k,v in o.f_locals.items()]
        elif type(o) in (list,tuple):
            stack += [(path+f"[{i}]",v) for i,v in enumerate(o)]
        elif type(o) is dict:
            stack += [(path+f"[{k!r}]",v) for k,v in o.items()]
        elif type(o) is sk._TapState:
            for s in sk._TapState.__slots__:
                stack.append((path+"."+s, getattr(o,s,None)))
    return sorted(set(hits))

def run(case, app):
    hubg["APP"] = app
    sk._OPS["ack"] = hubg["op"]
    tap = sk.TapContext(1, 2); tap._token = next(sk._TAP_TOKENS)
    sk._TAP_STATE[tap._token] = sk._TapState(FakeInteraction(), PanelKit())
    caught=[]
    async def main():
        try:
            await tap.ack(embed=None, content="x", disabled=True)
        except BaseException as e:
            caught.append(e)
    asyncio.run(main())
    sk._TAP_STATE.pop(tap._token, None)
    gc.collect()
    return [f"{type(e).__name__}: {str(e)[:90]}" for e in caught]

results = {}
def report(case, caught, recorded, ran):
    ran = list(ran)
    hits = walk([(f"recorded[{i}]", r) for i, r in enumerate(recorded)])
    print(f"[{case}] caught={caught} app_ran={ran} hits={hits[:3]}{' (+%d)'%(len(hits)-3) if len(hits)>3 else ''}")

# 1 str-subclass __name__ whose __format__ raises and records
rec=[]; ran=[]
class NameStr(str):
    def __format__(self, spec):
        ran.append("__format__")
        try: raise RuntimeError("fmt")
        except RuntimeError as e: rec.append(e); raise
    def __getitem__(self, k):
        ran.append("__getitem__"); return str.__getitem__(self, k)
class E1(Exception): pass
E1.__name__ = NameStr("E1")
print("type(_name_of(E1)) =", type(sk._name_of(E1)).__name__)
def app1(kit): raise E1("x")
report("name-str-subclass-format-records", run("1", app1), rec, ran)

# 1b same, but __format__ only raises (no record): any leak?
rec=[]; ran=[]
class NameStr2(str):
    def __format__(self, spec): ran.append("__format__"); raise RuntimeError("fmt")
class E1b(Exception): pass
E1b.__name__ = NameStr2("E1b")
report("name-str-subclass-format-raises", run("1b", lambda kit: (_ for _ in ()).throw(E1b("x"))), rec, ran)

# 1c __format__ raises a BaseException that is not an Exception
class NameStr3(str):
    def __format__(self, spec): raise KeyboardInterrupt("fmt-base")
class E1c(Exception): pass
E1c.__name__ = NameStr3("E1c")
def app1c(kit): raise E1c("x")
try:
    report("name-format-raises-BaseException", run("1c", app1c), [], [])
except BaseException as b:
    print("[name-format-raises-BaseException] escaped asyncio.run:", type(b).__name__, "tb frames:",
          [t.tb_frame.f_code.co_name for t in __import__('traceback').walk_tb(b.__traceback__)][-4:])

# 2 _NameKey whose __eq__ records the exception it raises
rec=[]; ran=[]
class NameKey:
    def __hash__(self): return hash("__name__")
    def __eq__(self, o):
        ran.append("__eq__")
        try: raise RuntimeError("eq")
        except RuntimeError as e: rec.append(e); raise
def by_name_src(kit):
    raise LookupError("kit input")
g = {}
fn = types.FunctionType(by_name_src.__code__, g, "by_name")
g[NameKey()] = None
report("globals-eq-records", run("2", fn), rec, ran)

# 2-control: same input, __eq__ records but the app-recorded kit exception (C1-01 shape)
rec=[]; ran=[]
def src2(kit, rec=rec):
    try: raise LookupError("kit")
    except LookupError as e: rec.append(e); raise
class NameKey2:
    def __hash__(self): return hash("__name__")
    def __eq__(self, o): ran.append("__eq__"); raise RuntimeError("eq")
g2 = {}; fn2 = types.FunctionType(src2.__code__, g2, "by_name", src2.__defaults__); g2[NameKey2()] = None
report("globals-check-raises (C1-01 shape)", run("2c", fn2), rec, ran)

# 3 int over limit, recorded
rec=[]; ran=[]
def app3(kit):
    try: raise LookupError(10**5000)
    except LookupError as e: rec.append(e); raise
report("int-over-limit", run("3", app3), rec, ran)

# 4 args: str subclass with raising methods, object with raising __str__/__repr__/__format__
rec=[]; ran=[]
class BadS(str):
    def __str__(self): ran.append("S.__str__"); raise RuntimeError
    def __repr__(self): ran.append("S.__repr__"); raise RuntimeError
    def __format__(self, s): ran.append("S.__format__"); raise RuntimeError
class BadO:
    def __str__(self): ran.append("O.__str__"); raise RuntimeError
    def __repr__(self): ran.append("O.__repr__"); raise RuntimeError
    def __format__(self, s): ran.append("O.__format__"); raise RuntimeError
class E4(Exception):
    def __str__(self): ran.append("E.__str__"); raise RuntimeError
    def __repr__(self): ran.append("E.__repr__"); raise RuntimeError
    def __getattr__(self, n): ran.append("E.__getattr__ "+n); raise RuntimeError
    def __getattribute__(self, n): ran.append("E.__getattribute__ "+n); return object.__getattribute__(self, n)
def app4(kit):
    try: raise E4(BadS("a"), BadO())
    except E4 as e: rec.append(e); raise
report("args-and-class-methods-raise", run("4", app4), rec, ran)

# 5 metaclass with raising __getattribute__/__getattr__
rec=[]; ran=[]
class Meta(type):
    def __getattribute__(cls, n):
        ran.append("Meta.__getattribute__ "+n); return type.__getattribute__(cls, n)
    def __getattr__(cls, n): ran.append("Meta.__getattr__ "+n); raise RuntimeError
class E5(Exception, metaclass=Meta): pass
def app5(kit):
    try: raise E5("m")
    except E5 as e: rec.append(e); raise
ran.clear()
report("metaclass-getattr", run("5", app5), rec, ran)

# 6 exception holding state in __context__/__cause__ and a weakref callback
import weakref
rec=[]; ran=[]
class E6(Exception): pass
def app6(kit):
    try:
        try: raise ValueError("inner")
        except ValueError as v:
            raise E6("outer") from v
    except E6 as e:
        rec.append(e); rec.append(weakref.ref(e, lambda r: ran.append("wr-callback")))
        raise
report("cause-context-weakref", run("6", app6), rec, ran)
