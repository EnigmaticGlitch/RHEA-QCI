def binary_forward(a, b, g):
    return (a, (b + a) % 2, g)

def binary_inverse(a_out, b_out, g_out):
    return (a_out, (b_out - a_out) % 2, g_out)

# Ternary  (Z_3 x Z_3 x Z_5, 45 states)
def ternary_forward(a, b, g):
    return (a, (b + a) % 3, (g + b) % 5)

def ternary_inverse(a_out, b_out, g_out):
    a = a_out
    b = (b_out - a_out) % 3
    g = (g_out - b) % 5          # uses recovered b, not b_out
    return (a, b, g)

# Pentary  (Z_5^3, 125 states)
def pentary_forward(a, b, g):
    return (a, (b + a) % 5, (g + b) % 5)

def pentary_inverse(a_out, b_out, g_out):
    a = a_out
    b = (b_out - a_out) % 5
    g = (g_out - b) % 5          # uses recovered b, not b_out
    return (a, b, g)


class RUMInterpreter:
    def __init__(self):
        self.current_entropy = 0.5
        self.trust = 0.8

    def glyph_lambda(self, mode, a, b, g, inverse=False):
        if mode == 'binary':
            if inverse:
                a_out, b_out, g_out = a, (b - a) % 2, g
            else:
                a_out, b_out, g_out = a, (b + a) % 2, g
        elif mode == 'ternary':
            if inverse:
                a_out = a
                b_out = (b - a) % 3
                g_out = (g - b_out) % 5  # uses recovered b_out
            else:
                a_out, b_out, g_out = a, (b + a) % 3, (g + b) % 5
        elif mode == 'pentary':
            if inverse:
                a_out = a
                b_out = (b - a) % 5
                g_out = (g - b_out) % 5  # uses recovered b_out
            else:
                a_out, b_out, g_out = a, (b + a) % 5, (g + b) % 5
        delta = abs(a_out - a) + abs(b_out - b) + abs(g_out - g)  # L1 norm
        self.current_entropy = min(1.0, self.current_entropy + delta * 0.01)
        return (a_out, b_out, g_out)

    def status(self):
        return {'entropy': self.current_entropy, 'trust': self.trust}
