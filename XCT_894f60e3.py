async def EnC_Uid(H , Tp):
                                  
    e , H = [] , int(H)
    while H:
        e.append((H & 0x7F) | (0x80 if H > 0x7F else 0)) ; H >>= 7
    return bytes(e).hex() if Tp == 'Uid' else None

                              
async def EnC_Vr(N):
                                  
    if N < 0: ''
    H = []
    while True:
        KiraVal = N & 0x7F ; N >>= 7
        if N: KiraVal |= 0x80
        H.append(KiraVal)
        if not N: break
    return bytes(H)

                              
def DEc_Uid(H):
                                  
    n = s = 0
    for b in bytes.fromhex(H):
        n |= (b & 0x7F) << s
        if not b & 0x80: break
        s += 7
    return n
