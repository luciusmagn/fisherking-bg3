"""Title keys kept independent from English labels and class stats."""
houses=['Wayfarer','Enthraller','Ruler','May','Warden']
lines={'Road':['Fordkeeper','Whisper','FirstCall','Hedgewalker','Turnkey'],
       'War':['WoundedCrown','LastWord','WarCry','ThornGuard','LivingPrison'],
       'Court':['LivingCourt','SilverTongue','GoldenHerald','MayRevel','HighJustice']}
collection={title:(house,line) for line,row in lines.items() for house,title in zip(houses,row)}
collection['TatteredNoble']=('Wayfarer','Road')
mannequin=dict(zip(houses,['HUM_M','HUM_F','HUM_MS','HUM_M','HUM_F']))
mannequin['LivingCourt']='HUM_F'
