"""RHEA-QCI v0.66 opt-in conservative standard-code acceleration.

Short-circuit *provably impossible* pattern starts; cache only pure checks
with bounded per-request lifetime. No cached PMR states, decision scores,
evidence authority, model versions, or cryptographic verification.
"""
from __future__ import annotations
from functools import lru_cache

_INSTALLED = False
_ORIGINAL = {}
_ALIASES = []
_STATS = {'bind_fast_rejections':0,'bind_delegated':0}

def _modules():
    import sys
    for name,mod in list(sys.modules.items()):
        if (name.startswith(('typed_structure','native_meaning','claim_authority','recursive_arguments','semantic_','relational_','temporal_','clause_','probe_')) or
            name.endswith(('_v55','_v56','_v57','_v58','_v59','_v60','_v61','_v62','_v63','_v64','_v65','_v66'))):
            yield mod

def install():
    global _INSTALLED
    if _INSTALLED:return stats()
    import typed_structure_v62 as typed
    import native_meaning_graph_v58 as nm
    for module, attr, size in ((typed,'_slot_valid',4096),
                               (nm,'normal',4096),
                               (nm,'morphset',2048),
                               (nm,'nominal',2048)):
        old=getattr(module,attr)
        new=lru_cache(maxsize=size)(old)
        _ORIGINAL[(module.__name__,attr)] = old
        setattr(module,attr,new)
    original_bind=typed.bind
    _ORIGINAL[(typed.__name__,'bind')]=original_bind
    def filtered_bind(pattern,text,partial=False):
        if (not partial and isinstance(text,str) and isinstance(pattern,(list,tuple))
            and pattern and isinstance(pattern[0],str) and not pattern[0].startswith('$')):
            m=typed.TOKEN.search(text)
            if m is None or m.group().casefold()!=pattern[0]:
                _STATS['bind_fast_rejections']+=1
                return []
        _STATS['bind_delegated']+=1
        return original_bind(pattern,text,partial)
    typed.bind=filtered_bind
    originals={attr:old for (mod,attr),old in _ORIGINAL.items()
               if mod in (nm.__name__,typed.__name__)}
    for mod in _modules():
        for attr,old in originals.items():
            if getattr(mod,attr,None) is old:
                _ALIASES.append((mod,attr,old))
                setattr(mod,attr, (getattr(nm,attr) if attr in ('normal','nominal','morphset') else getattr(typed,attr)))
    _INSTALLED=True
    return stats()

def stats():
    import sys
    result=dict(_STATS)
    for (mod,attr),old in _ORIGINAL.items():
        fn=getattr(sys.modules[mod],attr)
        if hasattr(fn,'cache_info'):result[mod+'.'+attr]=fn.cache_info()._asdict()
    return result

def clear():
    import sys
    for mod,attr in _ORIGINAL:
        fn=getattr(sys.modules[mod],attr)
        if hasattr(fn,'cache_clear'):fn.cache_clear()

def installed():return _INSTALLED

def uninstall():
    global _INSTALLED
    if not _INSTALLED:return
    for mod,attr,old in reversed(_ALIASES):setattr(mod,attr,old)
    _ALIASES.clear()
    import sys
    for (mod,attr),old in _ORIGINAL.items():setattr(sys.modules[mod],attr,old)
    _ORIGINAL.clear()
    _INSTALLED=False
