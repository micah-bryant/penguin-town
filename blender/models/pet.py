"""A round, fluffy pet, as sold in the Pet Shop and taken for walks outside."""


def fluffball(m, color, fur="body"):
    """A pet: a round ball of fur with big eyes and a tuft of hair. Faces -Y. `fur` is the material of the fur."""
    with m.at(z=0.09):
        m.ball(0.11, color, scale=(1, 0.92, 0.86), sides=10, material=fur)
    for lean, h in ((-75, 0.05), (-32, 0.07), (0, 0.095), (30, 0.07), (75, 0.05)):
        with m.at(lean * 0.0011, 0, 0.165 - abs(lean) * 0.0006, lean=lean):
            m.cyl(0.022, h, color, top=0.002, sides=5, material=fur)
    for s in (-1, 1):
        with m.at(s * 0.029, -0.084, 0.118):
            m.ball(0.033, "#ffffff" if color != "#f4f4f4" else "#dfe8f2", scale=(0.9, 0.55, 1.15), sides=7)
            with m.at(-s * 0.008, -0.016, -0.002):
                m.ball(0.013, "#16161c", scale=(1, 0.6, 1.2), sides=5)
    with m.at(0, -0.1, 0.066):
        m.ball(0.015, "#16161c", scale=(1.3, 0.25, 0.4), sides=5)


def build(m):
    fluffball(m, "#ffffff", fur="tint")  # the game gives each pet its own color
