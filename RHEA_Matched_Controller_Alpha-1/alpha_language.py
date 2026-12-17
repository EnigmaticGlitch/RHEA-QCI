"""Text entry point for the v1.1 section 2.2 command, calling its section 5.2 interpreter."""
import re
from reversible_v11 import RUMInterpreter

class AlphaInterpreter(RUMInterpreter):
    def execute(self, source):
        match=re.fullmatch(r'lambda:(binary|ternary|pentary):(true|false):([0-9]+),([0-9]+),([0-9]+)',source.strip(),re.IGNORECASE)
        if match is None:
            raise ValueError('Expected lambda:mode:true|false:a,b,g')
        mode, direction, *values=match.groups()
        mode=mode.lower()
        state=tuple(map(int,values))
        radix={'binary':2,'ternary':3,'pentary':5}[mode]
        bounds=(radix,radix,2 if mode=='binary' else 5)
        if any(value>=bound for value,bound in zip(state,bounds)):
            raise ValueError('Coordinate outside the gate domain')
        return self.glyph_lambda(mode,*state,inverse=direction.lower()=='true')
