"""Outfits cut to their own concept sheet.

cuts      builds the upper garment
trousers  draws the trousers on the measured legs
shoes     draws the footwear round the measured feet
heads     builds the headpiece on its band
"""
import Copse
import Hedge
import Court
import Revel
import Thorn
import Whisper
import Call
import Turnkey
cuts={'Coppicer':Copse.cut,'Hedgewalker':Hedge.cut,'LivingCourt':Court.cut,'MayRevel':Revel.cut,'ThornGuard':Thorn.cut,'Whisper':Whisper.cut,'FirstCall':Call.cut,'Turnkey':Turnkey.cut}
trousers={'Coppicer':Copse.trousers,'Hedgewalker':Hedge.trousers,'LivingCourt':Court.trousers,'MayRevel':Revel.trousers,'ThornGuard':Thorn.trousers,'Whisper':Whisper.trousers,'FirstCall':Call.trousers,'Turnkey':Turnkey.trousers}
shoes={'Coppicer':Copse.shoes,'Hedgewalker':Hedge.shoes,'LivingCourt':Court.shoes,'MayRevel':Revel.shoes,'ThornGuard':Thorn.shoes,'Whisper':Whisper.shoes,'FirstCall':Call.shoes,'Turnkey':Turnkey.shoes}
heads={'Coppicer':Copse.head,'Hedgewalker':Hedge.head,'LivingCourt':Court.head,'MayRevel':Revel.head,'ThornGuard':Thorn.head,'Whisper':Whisper.head,'FirstCall':Call.head,'Turnkey':Turnkey.head}
