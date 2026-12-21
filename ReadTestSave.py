"""Report non-identifying evidence from a copy of a playtest save. Never write saves."""
import base64
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

root = Path(sys.argv[1])
info = json.loads((root / "SaveInfo.json").read_text(encoding="utf-8-sig"))
party = info["Active Party"]["Characters"]
# Manifested attendants appear in the active party without class levels.
kings = [a for a in party if any(c.get("Main") == "FK_Fisherking" for c in a.get("Classes", []))]
king, = [a for a in kings if len(a["Classes"]) == 1]
meta = ET.parse(root / "meta.lsx")
assert any(a.get('value') == 'a4d76e62-b18c-46c1-8bf2-54571171d449'
           for a in meta.iter('attribute') if a.get('id') == 'UUID')
game = ET.parse(root / "Globals.lsx")
blob = base64.b64decode(game.find(".//attribute[@id='NewAge']").get("value"))
if b"Shout_FK_HoldCourt" in blob:
    ref=sorted(set(n.decode() for n in re.findall(rb"(?:FK_Path_(?:Wayfarer|Ruler|May|Warden|Enthraller)|FK_ASSIGNED|FK_PROCESSION|FK_Royal_Attendant|FKB_(?:land|lamp)_[a-f0-9]{12}|FK_AURA_[a-f0-9]{12}|FKV_[a-f0-9]{12}[CW]|Shout_FK_HoldCourt|(?:Shout|Target|Projectile|Zone)_FKX_[a-zA-Z0-9]+_[a-f0-9]{12})",blob)))
    print(json.dumps(dict(game=info['Game Version'],platform=info['Platform'],area=info['Current Level'],
                         classes=king['Classes'],rank=king['Level'],serialized_references=ref,
                         party_members_without_classes=sum(not c.get('Classes') for c in party),
                         traders_drop_all_loot=any(a.get('value')=='887688c7-6db9-ad31-b531-36d2ca2a727d' for a in meta.iter('attribute') if a.get('id')=='UUID'),
                         level_cap_package=any(a.get('value')=='a2ffd0e4-c407-8642-2611-c934ea0b0a77' for a in meta.iter('attribute'))),indent=2))
    sys.exit(0)
lash = [s for s in ("Acid","Cold","Fire") if ("Projectile_FK_Lash" + s).encode() in blob]
assert len(lash) == 3, lash
# This is a string table. An ID in it is evidence of serialization, not proof of an active status.
names = sorted(set(s.decode() for s in re.findall(
    rb"(?:Shout_FK_(?:Shape|Move)[1-3]|Target_FK_(?:Annex|Eye|Spear|Heal|Sleep)[0-2]|"
    rb"Target_FK_(?:Lamp|Douse)(?:9|12)|Projectile_FK_Cast[0-2]|FK_COURT_\d_\d{4})",blob)))
result = dict(game=info['Game Version'],platform=info['Platform'],area=info['Current Level'],
              character_class="FK_Fisherking",level=king['Level'],experience=king['Experience Points (Total)'],
              elements=lash,serialized_references=names)
if len(kings)>1:
    result["other_party_members_with_fisherking"] = [
        dict(total_level=a["Level"],classes=[c["Main"] for c in a["Classes"]])
        for a in kings if a is not king
    ]
    result["reference_scope"] = "Whole party, including multiclass characters"
print(json.dumps(result,indent=2))
