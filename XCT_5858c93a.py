from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from XCT_ffb3ec3f import AES_IV as Iv, AES_KEY as Key

                              
async def EnC_AEs(HeX):
                                  
    cipher = AES.new(Key , AES.MODE_CBC , Iv)
    return cipher.encrypt(pad(bytes.fromhex(HeX), AES.block_size)).hex()

                              
async def DEc_AEs(HeX):
                                  
    cipher = AES.new(Key , AES.MODE_CBC , Iv)
    return unpad(cipher.decrypt(bytes.fromhex(HeX)), AES.block_size).hex()

                              
async def EnC_PacKeT(HeX , K , V): 
                                  
    return AES.new(K , AES.MODE_CBC , V).encrypt(pad(bytes.fromhex(HeX) ,16)).hex()

                              
async def DEc_PacKeT(HeX , K , V):
                                  
    return unpad(AES.new(K , AES.MODE_CBC , V).decrypt(bytes.fromhex(HeX)) , 16).hex()
