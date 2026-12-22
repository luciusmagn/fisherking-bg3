"""Outfits cut to their own concept sheet.

cuts      builds the upper garment
trousers  draws the trousers on the measured legs
shoes     draws the footwear round the measured feet
heads     builds the headpiece on its band
"""
import Hedge
import Revel
cuts={'Hedgewalker':Hedge.cut,'MayRevel':Revel.cut}
trousers={'Hedgewalker':Hedge.trousers,'MayRevel':Revel.trousers}
shoes={'Hedgewalker':Hedge.shoes,'MayRevel':Revel.shoes}
heads={'Hedgewalker':Hedge.head,'MayRevel':Revel.head}
