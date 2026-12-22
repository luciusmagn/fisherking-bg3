"""Which parts of the wearer's skin each outfit hides.

The game does not draw skin that an item hides, so whatever is hidden must lie
under cloth. Every upper garment hides the torso. One with an open neck leaves
the top of the chest (decolletage_01) to be drawn, or that and the chest below
it (decolletage_02). Shoes hide the feet; tall boots also hide the shins and
the trouser legs inside them.

This file is read when the mod is built as well as by the tailor, so it must
not import anything.
"""
CHEST = ('Torso', 'decolletage_01', 'decolletage_02', 'Underwear_Bra')

# Outfit: the parts of the chest its neckline leaves bare.
bare = {
    'Coppicer': ('decolletage_01',),
    'Ferryman': ('decolletage_01',),
    'FirstCall': ('decolletage_01',),
    'Fordkeeper': ('decolletage_01',),
    'Hedgewalker': ('decolletage_01',),
    'LivingCourt': ('decolletage_01', 'decolletage_02'),
    'MayRevel': ('decolletage_01', 'decolletage_02'),
    'Murmur': ('decolletage_01',),
    'Ranks': ('decolletage_01',),
    'ThornGuard': ('decolletage_01',),
    'Turnkey': ('decolletage_01',),
    'WarCry': ('decolletage_01',),
    'Watch': ('decolletage_01',),
    'Whisper': ('decolletage_01',),
}

# Outfits whose footwear ends at the ankle.
low = ('LivingCourt', 'MayRevel', 'Watch')


def body(title):
    """The slots the upper garment hides."""
    return tuple(slot for slot in CHEST if slot not in bare.get(title, ()))


def boots(title):
    """The slots the footwear hides."""
    return ('feet',) if title in low else ('feet', 'shins', 'Pants')
