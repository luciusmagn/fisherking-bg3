"""Outfits cut to their own concept sheet.

cuts      builds the upper garment
trousers  draws the trousers on the measured legs
shoes     draws the footwear round the measured feet
heads     builds the headpiece on its band
"""
import Copse
import Hedge
import Revel
import Thorn
import Call
cuts={'Coppicer':Copse.cut,'Hedgewalker':Hedge.cut,'MayRevel':Revel.cut,'ThornGuard':Thorn.cut,'FirstCall':Call.cut}
trousers={'Coppicer':Copse.trousers,'Hedgewalker':Hedge.trousers,'MayRevel':Revel.trousers,'ThornGuard':Thorn.trousers,'FirstCall':Call.trousers}
shoes={'Coppicer':Copse.shoes,'Hedgewalker':Hedge.shoes,'MayRevel':Revel.shoes,'ThornGuard':Thorn.shoes,'FirstCall':Call.shoes}
heads={'Coppicer':Copse.head,'Hedgewalker':Hedge.head,'MayRevel':Revel.head,'ThornGuard':Thorn.head,'FirstCall':Call.head}
