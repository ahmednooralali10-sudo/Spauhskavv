from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from XCT_ffb3ec3f import AES_IV, AES_KEY

                              
async def aes_encrypt(payload: bytes, key: bytes, iv: bytes) -> bytes:
                                  
    return AES.new(key, AES.MODE_CBC, iv).encrypt(pad(payload, AES.block_size))

                              
def aes_encrypt_sync(payload: bytes, key: bytes, iv: bytes) -> bytes:
                                  
    return AES.new(key, AES.MODE_CBC, iv).encrypt(pad(payload, AES.block_size))

                              
def encrypt_packet(plain_text):
                                  
    plain_text = bytes.fromhex(plain_text)
    key = AES_KEY
    iv = AES_IV
    cipher = AES.new(key, AES.MODE_CBC, iv)
    cipher_text = cipher.encrypt(pad(plain_text, AES.block_size))
    return cipher_text.hex()

                              
def decrypt_packet(packet):
                                  
    packet = bytes.fromhex(packet)
    key = AES_KEY
    iv = AES_IV
    cipher = AES.new(key, AES.MODE_CBC, iv)
    plain_text = unpad(cipher.decrypt(packet), AES.block_size)
    return plain_text.hex()

                              
def decrypt_api(cipher_text):
                                  
    key = AES_KEY
    iv = AES_IV
    cipher = AES.new(key, AES.MODE_CBC, iv)
    plain_text = unpad(cipher.decrypt(bytes.fromhex(cipher_text)), AES.block_size)
    return plain_text.hex()

                              
def encrypt_api(plain_text):
                                  
    plain_text = bytes.fromhex(plain_text)
    key = AES_KEY
    iv = AES_IV
    cipher = AES.new(key, AES.MODE_CBC, iv)
    cipher_text = cipher.encrypt(pad(plain_text, AES.block_size))
    return cipher_text.hex()
