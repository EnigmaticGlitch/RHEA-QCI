"""Apply v0.20 scope then native port injection; preserve legacy defaults."""
from pathlib import Path
import difflib
def inject(root):
    root=Path(root)
    diffs=[]
    for name in ("memory_manager","adaptive_behavior_engine","core/recursive_memory","lorenz_sealer"):
        p=root/"rhea_ucm/utils"/(name+".py")
        old=p.read_text(); s=old
        if name=="memory_manager":
            s=s.replace("entity_id=None, coupled_entities=()):","entity_id=None, coupled_entities=(), native_port=None):",1)
            anchor="        self._lock = threading.RLock()\n\n        self.buffer = MemoryBuffer()"
            s=s.replace(anchor,"        self._native_port = native_port\n        self._trust_bus = native_port.bus if native_port else trust_bus\n"+anchor,1)
        elif name=="adaptive_behavior_engine":
            s=s.replace("entity_id=None, coupled_entities=()):","entity_id=None, coupled_entities=(), native_port=None):",1)
            anchor="        self.sys_constants = get_latest_system_constants()"
            s=s.replace(anchor,"        self._native_port = native_port\n        self._trust_bus = native_port.bus if native_port else trust_bus\n"+anchor,1)
        elif name=="core/recursive_memory":
            s=s.replace('coupled_entities=()):','coupled_entities=(), native_port=None):',1)
            anchor="        self.entity_id = entity_id"
            s=s.replace(anchor,"        self._native_port = native_port\n        self._trust_bus = native_port.bus if native_port else trust_bus\n"+anchor,1)
        else:
            s=s.replace("        publish_to_trust_bus: bool = False,","        publish_to_trust_bus: bool = False,\n        native_port=None,",1)
            s=s.replace("        self._publish_to_trust_bus = publish_to_trust_bus","        self._native_port = native_port\n        self._publish_to_trust_bus = publish_to_trust_bus",1)
            s=s.replace('entity_id="lorenz_sealer",','entity_id=self._native_port.entity if self._native_port else "lorenz_sealer",',1)
        s=s.replace("            publish_trust_frame(","            (self._native_port.publish if self._native_port else publish_trust_frame)(",1)
        s=s.replace("trust_bus.subscribe(","self._trust_bus.subscribe(").replace("trust_bus.unsubscribe(","self._trust_bus.unsubscribe(")
        s=s.replace("trust_bus.aggregate(n)","(self._trust_bus.aggregate_for_entity(self.entity_id,n) if self._native_port else self._trust_bus.aggregate(n))")
        s=s.replace("trust_bus.aggregate(24)","(self._trust_bus.aggregate_for_entity(self.entity_id,24) if self._native_port else self._trust_bus.aggregate(24))")
        assert s!=old and "self._native_port" in s and "self._native_port.publish" in s,name
        p.write_text(s)
        diffs.append(''.join(difflib.unified_diff(old.splitlines(True),s.splitlines(True),fromfile="a/"+str(p.relative_to(root)),tofile="b/"+str(p.relative_to(root)))))
    return ''.join(diffs)
