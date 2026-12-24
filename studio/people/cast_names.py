WHO={'M12':'Male_Adult_12','M18':'Male_Adult_18','M04':'Male_Adult_04','F08':'Female_Adult_08','F03':'Female_Adult_03','F17':'Female_Adult_17','M17':'Male_Adult_17','M08':'Male_Adult_08','F05':'Female_Adult_05','F11':'Female_Adult_11','M04b':'Male_Adult_04','F03b':'Female_Adult_03','F05b':'Female_Adult_05','M05s':'Male_Adult_17','FP2':'Female_Party_02'}
def people_for(act,hero):
    P=[]
    for w,m,f0,at,face,l in act:
        k=WHO[hero if w=='hero' else w]
        if w!='hero' and k==WHO[hero]: k=WHO['M17' if k!='Male_Adult_17' and k[0]=='M' else 'FP2']
        P.append((Person(k),m,f0,at,face,l))
    return P
def pose_all(P,i,S=1.): # i = output frame at 15 fps
    for p,m,f0,at,face,l in P: p.sc=S; p.pose(m,f0+i*2,at,face,travel=1. if 'walk' in m or 'run' in m else None,lift=l)
