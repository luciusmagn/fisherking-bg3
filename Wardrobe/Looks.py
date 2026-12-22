"""What each panel is made of. Notes taken from the concept sheets in art/Armour.

The tailor names sixteen swatches. A swatch stands for a different cloth on
each outfit, so every collection has a table of defaults and an outfit can
override them by item and swatch. A third key, 'big', picks out panels over
900 square centimetres, which tells a collar from the straps cut from the same
swatch, and 'cloak' those over 4000.

Each entry gives a kind of material, its colour and a few options:
  thread   colour of the topstitching
  rows     rows of topstitching on a hem
  edge     'hem', 'burnish', 'whip', 'gilt', 'bound', 'raw' or None
  binding  colour of the thong, gold band or strip on that edge
  flecks   stray fibre colours in wool
  stripes  bands woven along the cloth: where across it, how wide, what colour
  dye      dye channel of the ground, where it differs from the swatch's own
  vine     colour of a fern scroll embroidered along the free edges
  tones    the colours of the rods in wicker, and gap the dark between them
  share    how much of its true size a panel takes on the sheet, for plain rods
  ferns    fern scrolls worked here and there over the cloth: colour, pitch and size in mm
"""

# Dye channel written to the mask map for each swatch, as in the shared textures.
CHANNEL = ['ff8000', 'ff0080', '8000ff', 'ff8080', 'ff8000', 'ff0000', 'ff8000', 'ff0000',
           'ff8000', '8000ff', 'ff0000', 'ff8080', '00ff80', '0000ff', '8080ff', '0080ff']

OCHRE, FLAX, GOLD, SILVER = 'c99446', 'e6d6b2', 'c9a24c', 'b9b6ae'
BIG, CLOAK = 900., 4000.

# Starter outfits. Colours are those of the shared Court swatches.
COURT = {
    'blue': dict(kind='canvas', colour='344858', thread=OCHRE, rows=2),
    'orange': dict(kind='suede', colour='b36439', thread=FLAX),
    'brown': dict(kind='leather', colour='694633', thread='c8a877'),
    'linen': dict(kind='linen', colour='bda687', thread='9c8663'),
    'wine': dict(kind='softhide', colour='623e41', thread='c9a28d'),
    'rose': dict(kind='gauze', colour='a86d70', thread='c58f8e'),
    'ink': dict(kind='wool', colour='303847', thread='7f8aa0'),
    'quilt': dict(kind='quilt', colour='9c978f', thread='d9d2c0'),
    'willow': dict(kind='canvas', colour='7b7845', thread='c9b76c'),
    'suede': dict(kind='suede', colour='af875a', thread=FLAX),
    'red': dict(kind='canvas', colour='914330', thread=FLAX),
    'ivory': dict(kind='quilt', colour='c4ae8f', thread='9f8a68'),
    'gold': dict(kind='metal', colour='d1a051'),
    'belt': dict(kind='leather', colour='4f3526', thread='c1a06f'),
    'cord': dict(kind='cord', colour='a78460'),
    'petal': dict(kind='linen', colour='efe0c8', thread='b9a988'),
}
REGALIA = {
    'blue': dict(kind='wool', colour='2a415b', thread=OCHRE),
    'orange': dict(kind='suede', colour='a46132', thread=FLAX),
    'brown': dict(kind='leather', colour='65412b', thread='c8a877'),
    'linen': dict(kind='linen', colour='dac5a8', thread='a8946f'),
    'wine': dict(kind='velvet', colour='501e2c', thread='c9a28d'),
    'rose': dict(kind='gauze', colour='945c6a', thread='c58f8e'),
    'ink': dict(kind='wool', colour='22293c', thread='7f8aa0'),
    'quilt': dict(kind='metal', colour='48434a'),
    'willow': dict(kind='wool', colour='495931', thread='c9b76c'),
    'suede': dict(kind='suede', colour='966839', thread=FLAX),
    'red': dict(kind='wool', colour='882620', thread=FLAX),
    'ivory': dict(kind='linen', colour='cab683', thread='9f8a68'),
    'gold': dict(kind='metal', colour='d7a755'),
    'belt': dict(kind='leather', colour='34231f', thread='c1a06f'),
    'cord': dict(kind='cord', colour='a19685'),
    'petal': dict(kind='linen', colour='f3e6c6', thread='b9a988'),
}
# The Tattered Noble: soaked black wool in rags over old harness leather.
NOBLE = {
    'blue': dict(kind='wool', colour='292627', thread='6b6058', edge='raw', flecks=('4a423c', '151314')),
    'orange': dict(kind='leather', colour='4d3c32', thread='9a826a'),
    'brown': dict(kind='leather', colour='3a302a', thread='9a826a'),
    'linen': dict(kind='homespun', colour='9a826a', thread='7a654f', edge='raw'),
    'wine': dict(kind='wool', colour='402d2a', thread='7a654f', edge='raw', flecks=('5a403a', '1f1513')),
    'rose': dict(kind='wool', colour='584a41', thread='86776a', edge='raw'),
    'ink': dict(kind='wool', colour='353131', thread='6b6058', edge='raw', flecks=('554c45', '191616')),
    'quilt': dict(kind='metal', colour='86776a'),
    'willow': dict(kind='wool', colour='403a36', thread='766051', flecks=('5a5048', '221e1c')),
    'suede': dict(kind='homespun', colour='695546', thread='9a826a', edge='raw'),
    'red': dict(kind='homespun', colour='873530', thread='a78668', edge='raw'),
    'ivory': dict(kind='homespun', colour='766051', thread='a78668', edge='raw'),
    'gold': dict(kind='metal', colour='e4ad54'),
    'belt': dict(kind='leather', colour='2a211e', thread='86776a'),
    'cord': dict(kind='cord', colour='a78668'),
    'petal': dict(kind='wool', colour='211d20', thread='584a41', edge='raw'),
}

STARTERS = ('Ferryman', 'Murmur', 'Ranks', 'Coppicer', 'Watch')
# Outfits cut to their own concept sheet. Nothing on their sheets comes from
# the shared swatches: beads, stitches and caps take each item's own colours.
OWN = ('Coppicer', 'Ferryman', 'FirstCall', 'Fordkeeper', 'Hedgewalker', 'LivingCourt', 'MayRevel', 'Murmur', 'Ranks', 'ThornGuard', 'Turnkey', 'WarCry', 'Watch', 'Whisper',)
BROWN_WOOL = dict(kind='wool', colour='4a3b31', thread='7d6a55', flecks=('7a6756', '2c2420'))

# Per outfit: (item, swatch) or (item, swatch, 'big') -> changes.
# The item '*' matches all four items of the set.
OUTFITS = {
    # Faded blue canvas sewn in ochre thread and faced with orange, a broad
    # piece of chestnut leather held by wooden toggles, a linen shirt, dark
    # wool trousers and worn brown boots.
    'Ferryman': {
        ('Body', 'blue'): dict(kind='canvas', colour='38495a', thread=OCHRE, rows=2),
        ('Body', 'orange'): dict(kind='suede', colour='b9642f', thread=FLAX),
        ('Body', 'brown'): dict(kind='leather', colour='744530', thread='c8a877'),
        ('Body', 'belt'): dict(kind='leather', colour='553726', thread='c1a06f'),
        ('Body', 'linen'): dict(kind='homespun', colour='c2b08e', thread='9c8663'),
        ('Body', 'cord'): dict(kind='cord', colour='c9b07a'),
        ('Body', 'suede'): dict(kind='cord', colour='b59a6e'),
        ('Body', 'willow'): dict(kind='wood', colour='8a6a48'),
        ('*', 'ink'): dict(kind='satin', colour='2f6f9c', edge=None),
        ('*', 'petal'): dict(kind='satin', colour='e8e2d0', edge=None),
        ('Legs', 'belt'): dict(kind='wool', colour='4a3b31', thread='7d6a55', flecks=('7a6756', '2c2420'), share=.55),
        ('Legs', 'brown'): dict(kind='wool', colour='3a2e27'),
        ('Legs', 'red'): dict(kind='cord', colour='8c2f26'),
        ('Boots', 'brown'): dict(kind='softhide', colour='5d4232', thread='b9976b'),
        ('Boots', 'suede'): dict(kind='leather', colour='68492f', thread='b9976b', edge='burnish'),
        ('Boots', 'belt'): dict(kind='leather', colour='38271b'),
        ('Boots', 'cord'): dict(kind='cord', colour='9a7a55'),
        ('Head', 'brown'): dict(kind='leather', colour='6a4a30'),
        ('Head', 'belt'): dict(kind='leather', colour='4a3324'),
        ('Head', 'orange'): dict(kind='suede', colour='b9642f', edge=None),
    },
    # Mulberry suede seamed in tan and laced with dark red cord over a khaki
    # homespun shirt. Plum wool trousers, slender brown boots bound with a
    # thong, a dusty-rose gauze scarf and veil.
    'Murmur': {
        ('Body', 'wine'): dict(kind='suede', colour='5e3a38', thread='b88f78'),
        ('*', 'linen'): dict(kind='homespun', colour='8a7d62', thread='6f6650'),
        ('*', 'rose'): dict(kind='gauze', colour='a77a74', thread='c09a92', edge='raw'),
        ('Body', 'belt'): dict(kind='leather', colour='5a4030', thread='b9976b'),
        ('Body', 'red'): dict(kind='cord', colour='6b2a28'),
        ('Body', 'cord'): dict(kind='cord', colour='b08a6a'),
        ('*', 'suede'): dict(kind='cord', colour='8a6a4c'),
        ('Body', 'ink'): dict(kind='wool', colour='5c3a3c', edge=None),
        ('Legs', 'brown'): dict(kind='wool', colour='4b3432', thread='77595a', flecks=('66494a', '2c1e1d'), share=.55, edge=None),
        ('Body', 'petal'): dict(kind='cord', colour='c9a24c'),
        ('Legs', 'belt'): dict(kind='wool', colour='3a2826'),
        ('Legs', 'red'): dict(kind='cord', colour='8c2f26'),
        ('Boots', 'brown'): dict(kind='softhide', colour='5a4030'),
        ('Boots', 'belt'): dict(kind='leather', colour='33251d'),
        ('Boots', 'cord'): dict(kind='cord', colour='6e5238'),
    },
    # A cream tunic quilted in upright channels with one band of it dyed
    # madder, a madder wool neckerchief, three leaves of red leather on the
    # left shoulder, a wide brown belt laced with pale thong, linen bindings
    # on the forearms, brown wool breeches and madder leg wraps.
    'Ranks': {
        ('Body', 'linen'): dict(kind='quilt', colour='c8b492', thread='a18a64', channel=24., edge='raw'),
        ('Body', 'red'): dict(kind='quilt', colour='7f3a2c', thread='5a2a20', channel=24., edge=None),
        ('Body', 'wine'): dict(kind='wool', colour='7a3529', thread='96503f', flecks=('96503f', '4f241b')),
        ('Body', 'rose'): dict(kind='leather', colour='7c3f30', thread='d8c6a0', edge='whip', binding='d8c6a0'),
        ('Body', 'brown'): dict(kind='leather', colour='5b3b29', thread='c9b48a'),
        ('Body', 'cord'): dict(kind='cord', colour='c9b48a'),
        ('Body', 'ivory'): dict(kind='homespun', colour='cdbd9c', thread='a8966f', edge='raw'),
        ('Body', 'ink'): dict(kind='wool', colour='82352a', flecks=('9a4c3a', '4f241b')),
        ('Body', 'willow'): dict(kind='cord', colour='9c2a22'),
        ('Legs', 'brown'): dict(kind='wool', colour='5d4939', thread='8a745c', flecks=('806a55', '3a2c22'), share=.55),
        ('Legs', 'belt'): dict(kind='wool', colour='4a392b'),
        ('Legs', 'red'): dict(kind='cord', colour='9c2a22'),
        ('Boots', 'red'): dict(kind='wool', colour='7a3529', thread='96503f', flecks=('96503f', '4f241b'), edge='raw'),
        ('Boots', 'brown'): dict(kind='softhide', colour='5a4333'),
        ('Boots', 'belt'): dict(kind='leather', colour='3c2c22'),
        ('Boots', 'cord'): dict(kind='cord', colour='8a745c'),
        ('Head', 'red'): dict(kind='wool', colour='7a3529', thread='96503f', flecks=('96503f', '4f241b')),
        ('Head', 'gold'): dict(kind='metal', colour='c79a45'),
    },
    # Tan buckskin whipped with thong and laced at the sides, a band of
    # plaited rush, a moss homespun kilt, pale linen shirt and sash, brown
    # wool breeches and linen bands up the shin.
    'Coppicer': {
        ('*', 'suede'): dict(kind='suede', colour='b18b59', edge='whip', binding='7a5434'),
        ('Body', 'brown'): dict(kind='suede', colour='8e6842', edge='whip', binding='5a3d28'),
        ('Body', 'quilt'): dict(kind='plait', colour='8c9146', tones=('8c9146', '9f9a4e', '767f3c', 'a9a258'), edge=None),
        ('*', 'willow'): dict(kind='homespun', colour='706d41', thread='8f8a55'),
        ('*', 'linen'): dict(kind='homespun', colour='c9b998', thread='a3926f'),
        ('*', 'ivory'): dict(kind='homespun', colour='cdbf9e', thread='a3926f', edge='raw'),
        ('Body', 'belt'): dict(kind='leather', colour='5a3d28'),
        ('Body', 'rose'): dict(kind='leaf', colour='6f8c3a'),
        ('Body', 'wine'): dict(kind='wood', colour='9a6f44'),
        ('Body', 'blue'): dict(kind='linen', colour='efe6cf'),
        ('Body', 'petal'): dict(kind='cord', colour='d6a437'),
        ('Legs', 'brown'): dict(kind='wool', colour='6b4d39', thread='8a6c52', flecks=('8a6b54', '3f2c20')),
        ('Legs', 'red'): dict(kind='cord', colour='8c2f26'),
        ('Boots', 'suede'): dict(kind='homespun', colour='a3845a', thread='7d6440', edge=None),
        ('Boots', 'brown'): dict(kind='leather', colour='5a3f2c'),
        ('Head', 'brown'): dict(kind='wood', colour='7a5230'),
        ('Head', 'rose'): dict(kind='leaf', colour='6f8c3a'),
        ('Head', 'petal'): dict(kind='linen', colour='efe6cf'),
    },
    # A sleeveless coat of taupe linen quilted in upright channels, faced and
    # bound in dark blue wool, over a blue woollen shirt; dark leather straps
    # and belt, a small iron key on a blue cord, brown wool trousers and boots.
    'Watch': {
        ('Body', 'quilt'): dict(kind='homespun', colour='8f8371', thread='5f574c'),
        ('Body', 'blue'): dict(kind='wool', colour='2f3648', flecks=('4a5268', '1c2130'), thread='b9a57e', edge='hem'),
        ('Body', 'ink'): dict(kind='wool', colour='30374a', flecks=('4b5368', '1d2231'), thread='4a5268'),
        ('Body', 'brown'): dict(kind='leather', colour='4a3829', thread='8f7350', edge='burnish'),
        ('Body', 'belt'): dict(kind='leather', colour='38291f', edge='burnish'),
        ('Body', 'ivory'): dict(kind='homespun', colour='b8ad98', thread='8d8370', edge=None),
        ('Body', 'cord'): dict(kind='cord', colour='b9a57e'),
        ('Body', 'orange'): dict(kind='metal', colour='5a5651'),
        ('Body', 'red'): dict(kind='cord', colour='3d4f7c'),
        ('Body', 'petal'): dict(kind='cord', colour='c99a3a'),
        ('Legs', 'brown'): dict(kind='wool', colour='46362c', thread='6e5a4a', flecks=('63503f', '281e18'), share=.55),
        ('Legs', 'belt'): dict(kind='wool', colour='372a22'),
        ('Legs', 'red'): dict(kind='cord', colour='8c2f26'),
        ('Boots', 'brown'): dict(kind='leather', colour='5c4534', thread='9a7f5c'),
        ('Boots', 'suede'): dict(kind='leather', colour='554030', thread='9a7f5c', edge='burnish'),
        ('Boots', 'belt'): dict(kind='leather', colour='33251d'),
        ('Boots', 'cord'): dict(kind='cord', colour='a08460'),
        ('Head', 'blue'): dict(kind='wool', colour='2f3648', flecks=('4a5268', '1c2130'), thread='b9a57e'),
        ('Head', 'cord'): dict(kind='cord', colour='b9a57e'),
    },
    # A teal felt shawl lined in burnt orange and whipped with ochre thread, a
    # kingfisher worked on it; russet leather cut like long leaves over a
    # linen shirt; a quilted skirt, rust-red rags, dark wool and plain boots.
    'Fordkeeper': {
        ('Body', 'blue'): dict(kind='wool', colour='2c4a52', flecks=('8a7a3a', '1b2b2f', '4f8088'), edge='whip', binding=OCHRE),
        ('Body', 'orange'): dict(kind='wool', colour='c2632b', flecks=('d98a4a', '8f4520'), edge=None),
        ('Body', 'brown'): dict(kind='leather', colour='6b4530', thread='b08a5a'),
        ('Body', 'suede'): dict(kind='leather', colour='7d4d30', thread='b08a5a'),
        ('Body', 'belt'): dict(kind='leather', colour='452f24', thread='b08a5a'),
        ('Body', 'linen'): dict(kind='homespun', colour='cbbda2', thread='6b5a48'),
        ('Body', 'quilt'): dict(kind='quilt', colour='8b7b55', thread='5c4e36', diamond=True, channel=30., edge='bound', binding='5e4d36'),
        ('Body', 'red'): dict(kind='homespun', colour='9c4429', thread='7a2f22', edge='raw'),
        ('Body', 'wine'): dict(kind='cord', colour='8c1f1c'),
        ('Body', 'rose'): dict(kind='sheer', colour='5f908a', thread=GOLD, edge='raw'),
        ('Body', 'cord'): dict(kind='cord', colour='b79c6c'),
        ('*', 'ivory'): dict(kind='cord', colour='d2aa48'),
        ('*', 'willow'): dict(kind='cord', colour='4fb3ae'),
        ('*', 'ink'): dict(kind='satin', colour='2f6f9c', edge=None),
        ('Body', 'petal'): dict(kind='satin', colour='e8e2d0', edge=None),
        ('Legs', 'brown'): dict(kind='wool', colour='40352d', thread='6e5b4c', flecks=('5d4f45', '241c18'), share=.55),
        ('Legs', 'belt'): dict(kind='wool', colour='2e2620'),
        ('Legs', 'red'): dict(kind='cord', colour='8c2f26'),
        ('Boots', 'brown'): dict(kind='softhide', colour='6a4a31'),
        ('Boots', 'suede'): dict(kind='leather', colour='74532f', thread='a8875a', edge='burnish'),
        ('Boots', 'belt'): dict(kind='leather', colour='3a281b'),
        ('Boots', 'cord'): dict(kind='cord', colour='9a7a55'),
        ('Head', 'orange'): dict(kind='satin', colour='c2632b', edge=None),
        ('Head', 'cord'): dict(kind='cord', colour='e4d9bc'),
    },
    # Wine wool shawls and a lilac scarf, frayed and edged with gilt thread,
    # figured violet cloth worked with a moth's eye, a cropped bodice and
    # trousers of dark leather, cream linen sleeves, pearls on gilt chains.
    'Whisper': {
        ('*', 'wine'): dict(kind='wool', colour='5d2733', flecks=('7a3a45', '3e1820'), edge='gilt', binding='b08a45', band=5.),
        ('*', 'ink'): dict(kind='brocade', colour='5c3f58', figure='b3904e', repeat=58., edge='gilt', binding='b08a45', band=5.),
        ('*', 'rose'): dict(kind='homespun', colour='8b6f8a', thread='a98d6a', edge='raw'),
        ('Body', 'linen'): dict(kind='linen', colour='d9c9a6', thread='b3a07a'),
        ('Body', 'brown'): dict(kind='leather', colour='3d2c25', thread='8f7352'),
        ('Body', 'belt'): dict(kind='leather', colour='2c211c', thread='8f7352'),
        ('Body', 'cord'): dict(kind='cord', colour='6e5236'),
        ('*', 'quilt'): dict(kind='cord', colour='b8913f'),
        ('*', 'petal'): dict(kind='metal', colour='e9e1d2'),
        ('Body', 'blue'): dict(kind='wool', colour='1c1826', edge=None),
        ('Body', 'orange'): dict(kind='wool', colour='b06a35', flecks=('c98a4a', '8a4a25'), edge=None),
        ('Body', 'red'): dict(kind='wool', colour='93434d', edge=None),
        ('Body', 'willow'): dict(kind='wool', colour='37283f', edge=None),
        ('Legs', 'brown'): dict(kind='softhide', colour='3a2b24', share=.55),
        ('Legs', 'belt'): dict(kind='leather', colour='2a1f1a'),
        ('Legs', 'red'): dict(kind='cord', colour='8c2f26'),
        ('Boots', 'brown'): dict(kind='softhide', colour='44332a'),
        ('Boots', 'suede'): dict(kind='leather', colour='4a382d', edge='burnish'),
        ('Boots', 'belt'): dict(kind='leather', colour='2a1f1a'),
        ('Boots', 'cord'): dict(kind='cord', colour='7a6248'),
    },
    # Frayed cream homespun banded in madder, a madder herringbone sash with
    # figured borders and fringe, dark harness leather set with brass chevrons,
    # brass scales over a quilted leather sleeve.
    'FirstCall': {
        ('Body', 'linen'): dict(kind='homespun', colour='cdb893', thread='a08a66', edge='raw'),
        ('Body', 'red'): dict(kind='herringbone', colour='7f3b2c', flecks=('a05440', '522019'), edge=None),
        ('Body', 'petal'): dict(kind='cord', colour='9c2a22'),
        ('Body', 'wine'): dict(kind='herringbone', colour='74332a', flecks=('9a4c3a', '4a1c17'), edge='raw'),
        ('Body', 'orange'): dict(kind='brocade', colour='8a4a30', figure='c08a5a', repeat=26., edge=None),
        ('Body', 'rose'): dict(kind='cord', colour='9a5236'),
        ('Body', 'brown'): dict(kind='leather', colour='4b3529', thread='a8845a'),
        ('Body', 'belt'): dict(kind='leather', colour='3a2a22', thread='a8845a'),
        ('Body', 'quilt'): dict(kind='quilt', colour='54392b', thread='8a6a4a', diamond=True, channel=36.),
        ('Body', 'suede'): dict(kind='metal', colour='a8853f'),
        ('Body', 'gold'): dict(kind='metal', colour='c79a45'),
        ('Body', 'cord'): dict(kind='cord', colour='b3905a'),
        ('Body', 'ink'): dict(kind='cord', colour='7a3328'),
        ('Legs', 'brown'): dict(kind='wool', colour='46362b', thread='6d5a4a', flecks=('6a584a', '2b211b'), share=.55),
        ('Legs', 'belt'): dict(kind='wool', colour='352820'),
        ('Legs', 'red'): dict(kind='cord', colour='9c2a22'),
        ('Boots', 'brown'): dict(kind='softhide', colour='55402f'),
        ('Boots', 'suede'): dict(kind='leather', colour='5f4735', thread='8a6a4a', edge='burnish'),
        ('Boots', 'belt'): dict(kind='leather', colour='33251c'),
        ('Boots', 'cord'): dict(kind='cord', colour='8a6a4a'),
        ('Boots', 'gold'): dict(kind='metal', colour='9a7a40'),
        ('Head', 'belt'): dict(kind='leather', colour='3a2a22', thread='a8845a'),
        ('Head', 'gold'): dict(kind='metal', colour='c79a45'),
    },
    # A cream shirt under moss felt blanket-stitched in yellow-green, an olive
    # sash with yellowed tails, hazel wicker over the shoulders.
    'Hedgewalker': {
        ('*', 'willow'): dict(kind='wool', colour='4b4c25', flecks=('747a3a', '2b301a'), edge='whip', binding='a8963a'),
        ('Body', 'linen'): dict(kind='homespun', colour='cbbf9f', thread='a3926f', edge='raw'),
        ('Body', 'suede'): dict(kind='homespun', colour='63663f', thread='a39b4c', edge='raw'),
        ('Body', 'ivory'): dict(kind='homespun', colour='87803a', thread='c9bf62', edge='raw'),
        ('Body', 'ink'): dict(kind='homespun', colour='6a5a36', thread='a39b4c', edge='raw'),
        ('*', 'quilt'): dict(kind='cord', colour='b39c36'),
        ('Body', 'brown'): dict(kind='wood', colour='87582f', share=.62),
        ('Body', 'cord'): dict(kind='wood', colour='ad8450', share=.62),
        ('Body', 'wine'): dict(kind='wood', colour='6a4126', share=.62),
        ('Body', 'belt'): dict(kind='wicker', colour='5a3c20', tones=('6a4826', '80582e', '553820', '74502a'), gap='1c120a'),
        ('Body', 'orange'): dict(kind='leather', colour='6d4a30', thread='c8a877'),
        ('Body', 'rose'): dict(kind='leaf', colour='6f8c3a'),
        ('Body', 'petal'): dict(kind='linen', colour='efe6cf'),
        ('Legs', 'brown'): dict(kind='wool', colour='644e3a', thread='8a6c52', flecks=('86705a', '3d2e22'), share=.55),
        ('Legs', 'belt'): dict(kind='wool', colour='4a392b'),
        ('Legs', 'red'): dict(kind='cord', colour='8c2f26'),
        ('Boots', 'brown'): dict(kind='softhide', colour='70502f'),
        ('Boots', 'suede'): dict(kind='leather', colour='7b5a38', thread='b4ab4a', edge='burnish'),
        ('Boots', 'belt'): dict(kind='leather', colour='3a281b'),
        ('Boots', 'cord'): dict(kind='cord', colour='a78460'),
        ('Head', 'brown'): dict(kind='wood', colour='87582f'),
        ('Head', 'cord'): dict(kind='wood', colour='ad8450'),
        ('Head', 'rose'): dict(kind='leaf', colour='6f8c3a'),
    },
    # A slate-blue gambeson quilted in upright channels over a linen shirt, a
    # corset belt of dark leather, a cape of coarse charcoal wool with raw
    # edges and the gate sewn on in tape, an iron key, brown breeches and boots.
    'Turnkey': {
        ('Body', 'linen'): dict(kind='linen', colour='c9b99a', thread='a39474'),
        ('Body', 'blue'): dict(kind='canvas', colour='3d4559', thread='9a8a6a'),
        ('Body', 'brown'): dict(kind='leather', colour='4a3628', thread='8f7350', edge='burnish'),
        ('Body', 'belt'): dict(kind='leather', colour='38281f', thread='8f7350', edge='burnish'),
        ('Body', 'orange'): dict(kind='leather', colour='5c4330', thread='a98a5e', edge='burnish'),
        ('Body', 'ink'): dict(kind='wool', colour='453e38', flecks=('6a6055', '26211e'), thread='5a5048', edge='raw'),
        ('Body', 'willow'): dict(kind='wool', colour='3b3530', flecks=('5d554c', '201c19'), thread='4f463f', edge='raw'),
        ('Body', 'wine'): dict(kind='wool', colour='57483a', flecks=('77664f', '332a20'), edge=None),
        ('Body', 'ivory'): dict(kind='homespun', colour='b3a283', thread='8d7c5e', edge=None),
        ('Body', 'cord'): dict(kind='cord', colour='b9a57e'),
        ('Body', 'quilt'): dict(kind='metal', colour='4b4743'),
        ('Legs', 'brown'): dict(kind='wool', colour='4b3a2f', thread='7a6450', flecks=('6a5646', '2a201a'), share=.55),
        ('Legs', 'belt'): dict(kind='wool', colour='3a2d25'),
        ('Legs', 'red'): dict(kind='cord', colour='8c2f26'),
        ('Boots', 'brown'): dict(kind='leather', colour='5a4333', thread='9a7f5c'),
        ('Boots', 'suede'): dict(kind='leather', colour='624a38', thread='9a7f5c', edge='burnish'),
        ('Boots', 'belt'): dict(kind='leather', colour='33251d'),
        ('Boots', 'cord'): dict(kind='cord', colour='a08460'),
        ('Head', 'quilt'): dict(kind='metal', colour='4b4743'),
    },
    # Black-plum brigandine and cloak, oxblood velvet, fine gold at the edges.
    'WoundedCrown': {
        ('Body', 'belt', 'big'): dict(kind='wool', colour='221b1a', edge='gilt', binding='a8873c', band=5., flecks=('37302e',)),
        ('Body', 'belt'): dict(colour='2b211f'),
        ('*', 'wine'): dict(colour='55282a', edge='gilt', binding='a8873c', band=6.),
        ('Legs', 'wine'): dict(kind='leather', colour='2e2424', edge='burnish'),
        ('Boots', 'brown'): dict(colour='2f2522'),
        ('Boots', 'belt'): dict(colour='2b2220'),
        ('Head', 'belt'): dict(kind='metal', colour='6a5631'),
    },
    # Scalloped black-plum leather tier on tier, mulberry velvet sleeves.
    'LastWord': {
        ('*', 'quilt'): dict(kind='leather', colour='3b2a31', thread=GOLD),
        ('*', 'wine'): dict(colour='5e2b38'),
        ('*', 'rose'): dict(colour='7a5a66', thread='a98f86'),
        ('*', 'cord'): dict(colour='cdb27a'),
        ('Legs', 'belt'): dict(colour='342629'),
        ('Boots', 'belt'): dict(colour='3a2b27'),
    },
    # Dark bronze lames edged in gilt over a red arming coat, crimson brocade
    # banners and kilt trimmed with gold galloon, dark strap leather, cream
    # linen sleeves, bronze greaves and a red horsehair crest.
    'WarCry': {
        ('Body', 'ink'): dict(kind='metal', colour='4b4036'),
        ('Body', 'gold'): dict(kind='metal', colour='c9a24c'),
        ('Body', 'wine'): dict(kind='velvet', colour='7a2a22', thread='c9a24c'),
        ('Body', 'red'): dict(kind='brocade', colour='7e3226', figure='62231a', repeat=44., edge='raw'),
        ('Body', 'cord'): dict(kind='satin', colour='c2a050', edge=None),
        ('Body', 'linen'): dict(kind='homespun', colour='cdbb98', thread='a08a66', edge='raw'),
        ('Body', 'brown'): dict(kind='leather', colour='3f2e26', thread='8a6a4a'),
        ('Body', 'belt'): dict(kind='leather', colour='3a2a24', thread='8a6a4a'),
        ('Body', 'petal'): dict(kind='cord', colour='9c2a22'),
        ('Legs', 'brown'): dict(kind='wool', colour='4a3b31', thread='7d6a55', flecks=('7a6756', '2c2420'), share=.55),
        ('Legs', 'belt'): dict(kind='wool', colour='382b23'),
        ('Boots', 'brown'): dict(kind='softhide', colour='4a372b'),
        ('Boots', 'belt'): dict(kind='leather', colour='33251d'),
        ('Boots', 'suede'): dict(kind='metal', colour='a88a4a'),
        ('Boots', 'gold'): dict(kind='metal', colour='c9a24c'),
        ('Boots', 'cord'): dict(kind='cord', colour='8a6a4a'),
        ('Head', 'ink'): dict(kind='metal', colour='5a4a38'),
        ('Head', 'gold'): dict(kind='metal', colour='c9a24c'),
        ('Head', 'red'): dict(kind='wool', colour='82281f', flecks=('a03a2c', '5a1713'), edge=None),
    },
    # Cherry bark wound on the slant with pale sapwood and resin, plates of
    # olive and pale wood, a green tabard worked in gold, a cloak of oak leaves.
    'ThornGuard': {
        ('Body', 'brown'): dict(kind='bark', colour='6a3327'),
        ('Body', 'suede'): dict(kind='wood', colour='cdb083'),
        ('Body', 'orange'): dict(kind='satin', colour='c98a1e', edge=None),
        ('Body', 'belt'): dict(kind='leather', colour='4a3024'),
        ('Body', 'willow'): dict(kind='leaf', colour='5f7030', share=.8),
        ('Body', 'rose'): dict(kind='leaf', colour='7d8b3c', share=.8),
        ('Body', 'ink'): dict(kind='wool', colour='36452a', flecks=('56703a', '202b18'), edge='hem', thread='b9a64a'),
        ('Body', 'quilt'): dict(kind='wool', colour='4d6230', flecks=('6c8438', '283619'), edge='whip', binding='c2ad48'),
        ('Body', 'wine'): dict(kind='cord', colour='c4b04a'),
        ('Body', 'cord'): dict(kind='wood', colour='8e8a45', edge='burnish'),
        ('Body', 'ivory'): dict(kind='wood', colour='c9bb86', edge='burnish'),
        ('Body', 'linen'): dict(kind='wood', colour='9cc27a'),
        ('Body', 'petal'): dict(kind='linen', colour='efe6cf'),
        ('Legs', 'brown'): dict(kind='wool', colour='5a4030', thread='7d6a55', flecks=('7a6756', '2c2420'), share=.55),
        ('Legs', 'belt'): dict(kind='wool', colour='41302a'),
        ('Legs', 'red'): dict(kind='cord', colour='8c2f26'),
        ('Boots', 'brown'): dict(kind='leather', colour='694c33'),
        ('Boots', 'suede'): dict(kind='leather', colour='74563a', edge='burnish'),
        ('Boots', 'belt'): dict(kind='leather', colour='38281c'),
        ('Boots', 'cord'): dict(kind='cord', colour='a78460'),
        ('Boots', 'willow'): dict(kind='cord', colour='8a9440'),
        ('Head', 'willow'): dict(kind='wood', colour='74873a'),
        ('Head', 'rose'): dict(kind='wood', colour='8a9a44'),
    },
    # Midnight wool edged pale, a blackened fluted cuirass with silver ribs.
    'LivingPrison': {
        ('*', 'ink'): dict(colour='1d2334', thread=SILVER, flecks=('2f3850',)),
        ('*', 'quilt'): dict(colour='2f2d33'),
        ('*', 'cord'): dict(colour='8f8b82'),
        ('Head', 'cord'): dict(colour='56534f'),
        ('Legs', 'quilt'): dict(kind='leather', colour='332d2f'),
    },
    # Ivory figured silk with worked bands, close blue sleeves and a folded
    # blue sash, marigold pleats, a collar and veil of sea-green gauze.
    'LivingCourt': {
        ('Body', 'linen'): dict(kind='brocade', colour='e6d6ae', figure='bfa565', edge='gilt', binding='c9a84c', band=7.),
        ('Body', 'quilt'): dict(kind='satin', colour='ddd0aa', thread='5f7fa0', edge='gilt', binding='c9a84c', band=5.),
        ('Body', 'ivory'): dict(kind='pleated', colour='dba33a', pleat=13.),
        ('Body', 'orange'): dict(kind='satin', colour='d9a13a', edge=None),
        ('*', 'blue'): dict(kind='satin', colour='39446c', thread='7f8fc0'),
        ('Body', 'rose'): dict(kind='sheer', colour='7fa3a6', thread=GOLD, edge='gilt', binding='e0d8c4', band=3.),
        ('Body', 'red'): dict(kind='cord', colour='8c2f26'),
        ('*', 'cord'): dict(kind='cord', colour='d2ae4a'),
        ('Body', 'ink'): dict(kind='cord', colour='5f84a0'),
        ('Body', 'petal'): dict(kind='linen', colour='efe9dc'),
        ('Legs', 'blue'): dict(kind='satin', colour='39446c', thread='7f8fc0', share=.5),
        ('Boots', 'suede'): dict(kind='satin', colour='c7a655', thread=GOLD),
        ('Boots', 'belt'): dict(kind='leather', colour='7a6238'),
        ('Boots', 'petal'): dict(kind='cord', colour='e6cf86'),
        ('Head', 'petal'): dict(kind='linen', colour='efe9dc'),
    },
    # Garnet velvet, smoke-dark sheer sleeves.
    'SilverTongue': {
        ('*', 'wine'): dict(colour='63272b'),
        ('Body', 'rose'): dict(kind='sheer', colour='4b3a42'),
    },
    # Scarlet damask banded in gold over cream silk.
    'GoldenHerald': {
        ('*', 'red'): dict(kind='brocade', colour='7c3122', figure='622218', edge='gilt', binding=GOLD, band=10.),
        ('Body', 'linen'): dict(kind='satin', colour='dccba6', edge='gilt', binding=GOLD, band=7.),
        ('Body', 'ivory'): dict(colour='d8c8a4'),
        ('Legs', 'linen'): dict(colour='d2c19c'),
        ('Boots', 'brown'): dict(colour='2f2420'),
    },
    # A cream robe worked with ferns over pleats of cream, yellow and green,
    # a green sash and stoles, hawthorn in flower, ribbons in three colours.
    'MayRevel': {
        ('Body', 'linen'): dict(kind='pleated', colour='f0dfb0', pleat=11.),
        ('Body', 'quilt'): dict(kind='satin', colour='f1e0b0', thread='b9ad4c', edge='gilt', binding='c2a546', band=9.,
                                ferns=dict(colour='7d9440', pitch=150., size=70.)),
        ('Body', 'ivory'): dict(kind='pleated', colour='edcb6c', pleat=11.),
        ('Body', 'willow'): dict(kind='pleated', colour='98a548', pleat=10.),
        ('Body', 'suede'): dict(kind='satin', colour='66783a', thread='d0ac48', edge='gilt', binding='d0ac48', band=8.,
                                ferns=dict(colour='d8b450', pitch=70., size=34., metal=.5)),
        ('Body', 'wine'): dict(kind='satin', colour='8a9a4c', thread='d0ac48', edge='gilt', binding='d0ac48', band=7.,
                               ferns=dict(colour='d8b450', pitch=85., size=44., metal=.5)),
        ('Body', 'rose'): dict(kind='leaf', colour='5f8236', share=.7),
        ('Body', 'rose', 'big'): dict(kind='wool', colour='33491f', flecks=('4c6c2c', '22341a'), edge=None, share=.5),
        ('Body', 'petal'): dict(kind='linen', colour='f6efd8'),
        ('Body', 'brown'): dict(kind='wood', colour='7a8a3c'),
        ('Body', 'red'): dict(kind='satin', colour='b84a3a', edge=None),
        ('Body', 'orange'): dict(kind='satin', colour='e4b63e', edge=None),
        ('Body', 'blue'): dict(kind='satin', colour='6b93b4', edge=None),
        ('Body', 'ink'): dict(kind='cord', colour='5d7c2c'),
        ('*', 'cord'): dict(kind='cord', colour='d2ae4a'),
        ('Legs', 'ivory'): dict(kind='linen', colour='e0d3ae'),
        ('Boots', 'willow'): dict(kind='satin', colour='5f7f38', thread=GOLD),
        ('Boots', 'belt'): dict(kind='leather', colour='4a4a26'),
        ('Boots', 'petal'): dict(kind='linen', colour='f6efd8'),
        ('Head', 'rose'): dict(kind='leaf', colour='5f8236'),
        ('Head', 'petal'): dict(kind='linen', colour='f6efd8'),
        ('Head', 'brown'): dict(kind='wood', colour='7a8a3c'),
        ('Head', 'red'): dict(kind='satin', colour='b84a3a', edge=None),
        ('Head', 'orange'): dict(kind='satin', colour='e4b63e', edge=None),
        ('Head', 'blue'): dict(kind='satin', colour='6b93b4', edge=None),
    },
    # Navy wool edged with pale cord over floor-length ivory pleats.
    'HighJustice': {
        ('*', 'ink'): dict(colour='222a45', thread=SILVER, flecks=('34406a',)),
        ('Body', 'linen'): dict(kind='pleated', colour='c6b69b', pleat=16.),
        ('*', 'cord'): dict(colour='9d978a'),
        ('Boots', 'ink'): dict(kind='leather', colour='2a2a33'),
    },
}


# Needlework on the printed panels, redrawn from the concept sheets as flat
# embroidery and kept in art/Motifs. Positions are inside the named print
# area: across from the wearer's side, up from the hem.
#   ground   the cloth it is worked on: an (item, swatch) of the same outfit,
#            a material of its own, or absent to keep the dyed wing pattern
#   at       centre of the motif
#   wide     width as a share of the area's width, or tall as a share of its height
#   disc     take a round cut of the picture, for a motif dyed into the cloth
#   dyed     an (item, swatch) whose colour the ground of a woven print takes
PRINTS = {
    'ranks': dict(dyed=('Body', 'red')),
    'scarf': dict(dyed=('Body', 'rose')),
    'WarCry': dict(dyed=('Body', 'red')),
    'Fordkeeper': dict(ground=('Body', 'blue'), art=[dict(file='kingfisher', at=(.5, .60), wide=.80, solid=True, mirror=True)]),
    'WoundedCrown': dict(ground=('Body', 'belt', 'big'), art=[dict(file='willow', at=(.5, .50), tall=.95)]),
    'LivingCourt': dict(ground=dict(kind='sheer', colour='62818b', thread=GOLD, edge='gilt', binding='d9d2c0', band=4.),
                        art=[dict(file='river', at=(.5, .50), tall=.97, metal=.6)]),
    'GoldenHerald': dict(ground=('Body', 'red'), art=[dict(file='falcon', at=(.5, .64), wide=.86, mirror=True)],
                         chevrons=dict(rows=(.16, .27, .38), rise=-.32, half=.40, colour=GOLD)),
    'SilverTongue': dict(art=[dict(file='eyespot', at=(.186, .273), wide=.31, disc=True),
                              dict(file='eyespot', at=(.814, .273), wide=.31, disc=True, mirror=True)]),
    'LastWord': dict(art=[dict(file='eyespot', at=(.186, .273), wide=.31, disc=True),
                          dict(file='eyespot', at=(.814, .273), wide=.31, disc=True, mirror=True)]),
    'Whisper': dict(art=[dict(file='eyespot', at=(.228, .212), wide=.42, disc=True)]),
}


def collection(title):
    return 'Noble' if title == 'TatteredNoble' else 'Court' if title in STARTERS else 'Regalia'


def look(title, piece, swatch, panel=None, big=None):
    """The material of one swatch on one item of an outfit."""
    table = {'Court': COURT, 'Regalia': REGALIA, 'Noble': NOBLE}[collection(title)]
    spec = dict(table[swatch])
    changes = OUTFITS.get(title, {})
    item = piece or 'Body'
    if big is None:
        big = panel is not None and panel['area'] > BIG
    keys = [('*', swatch), (item, swatch)]
    if big:
        keys += [('*', swatch, 'big'), (item, swatch, 'big')]
    if panel is not None and panel['area'] > CLOAK:
        keys += [('*', swatch, 'cloak'), (item, swatch, 'cloak')]
    for key in keys:
        spec.update(changes.get(key, {}))
    return spec
