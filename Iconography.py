"""Stable artwork identities shared by BG3, Hold Court and the offline guide."""
import json
import re
from pathlib import Path

ART = Path('art')
SIDE = 2048
ABILITIES = json.loads((ART/'abilities.json').read_text(encoding='utf-8-sig'))
OFFICES = dict(Cupbearer='douse', Lamplighter='lamp', Valet='valet', Groom='groom', Mouthpiece='page')

def identity(title):
    # A Blended Training choice unlocks the named spell. Keep their art together.
    return re.sub('[^a-z0-9]', '', title.lower()).removeprefix('blendedtraining')

def key(title):
    return ABILITIES[identity(title)]

def resolve(record, title, original):
    # The hidden level detectors have no separate UI. Keep the class crest.
    if record.startswith('FK_Rank_') and record != 'FK_Rank_01':
        return original
    return 'FKI_' + key(title)

def sheets():
    rows = json.loads((ART/'atlas.json').read_text())
    extra = {}
    for path in ART.glob('catalogue*.json'):
        for name, ids in json.loads(path.read_text(encoding='utf-8-sig'))['order'].items():
            index = int(name.removeprefix('Sheet'))
            assert index > len(rows) and index not in extra, name
            extra[index] = ids
    for index in sorted(extra):
        assert index == len(rows) + 1, index
        rows.append(extra[index])
    assert all(len(row) == 16 for row in rows)
    assert len({k.casefold() for row in rows for k in row}) == 16 * len(rows)
    return rows

def audit(entries, locale, atlas, data):
    """Test the unpacked assignments, including menu-only options and cooldowns."""
    seen = {}
    def check(title, icon):
        name = identity(title)
        assert icon == key(title) and 'FKI_'+icon in atlas, (title, icon)
        assert seen.setdefault(icon, name) == name, (icon, seen[icon], title)

    for record, fields in entries.items():
        if record.startswith('FK_Rank_') and record != 'FK_Rank_01':
            continue
        title = locale[fields['DisplayName'].split(';')[0]]
        check(title, fields['Icon'].removeprefix('FKI_'))
    for icon, title, *_ in data['veils'] + data['hexes']:
        check(title, icon)
    assert set(OFFICES) == set(data['offices'])
    for icon in OFFICES.values():
        check('Office '+icon, icon)
    assert set(seen.values()) == set(ABILITIES), set(ABILITIES)-set(seen.values())
    assert len(seen) == len(ABILITIES)
    print(f'Verified {len(seen)} distinct power, condition, path and office icons across {len(atlas)} atlas tiles.')
