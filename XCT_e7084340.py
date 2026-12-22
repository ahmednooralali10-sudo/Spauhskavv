import random
import time
import uuid
from XCT_22f5c3a0 import _pb_int_field, _pb_str_field
from XCT_ffb3ec3f import *
from XCT_88f799e2 import aes_encrypt

                              
async def build_majorlogin_payload(open_id, access_token, platform, client_version, device_info, gld=False):
                         
                                  
    f = {3: time.strftime('%Y-%m-%d %H:%M:%S'), 4: 'free fire', 5: int(platform), 7: client_version, 8: 'Android OS 9 / API-28 (PQ3A.190605.09022056/3793265)', 9: 'Handheld', 10: 'Verizon', 11: 'WIFI', 12: 1280, 13: 720, 14: '240', 15: 'x86-64 SSE3 SSE4.1 SSE4.2 AVX | 2865 | 4', 16: 7971, 17: 'Adreno (TM) 750', 18: 'OpenGL ES 3.1 v1', 19: (device_info or {}).get('unique_device_id') or f'Google|{uuid.uuid4()}', 20: (device_info or {}).get('client_ip') or f'{random.randint(103, 223)}.{random.randint(10, 250)}.{random.randint(10, 250)}.{random.randint(10, 250)}', 21: 'en', 22: open_id, 23: '4', 24: 'Handheld', 25: 'Xiaomi 2210132C', 26: 'ME', 29: access_token, 30: 1, 41: 'Verizon', 42: 'WIFI', 57: FIELD_57, 60: 51606, 61: 48000, 62: 2519, 63: 726, 64: 24030, 65: 28234, 66: 50282, 67: 51606, 73: 2, 74: FIELD_74, 76: 1, 77: FIELD_77, 78: 3, 79: 2, 81: '64', 83: '2019121489', 85: 3, 86: 'OpenGLES2', 87: 4095, 88: 4, 92: 7210, 93: 'android', 94: FIELD_94, 95: 21111207, 96: '{"cur_rate":null,"support_etc2":false}', 97: 1, 99: '0' if gld else '4', 100: '4', 102: bytes.fromhex(FIELD_102_HEX), 104: 43321, 105: 1, 106: FIELD_106, 107: FIELD_107, 108: bytes.fromhex(FIELD_108_HEX)}
    if gld:
                             
        f[90] = 'Cairo'
        f[91] = 'C'
        f[103] = 1
    p = bytearray()
    for field, value in f.items():
                             
        if isinstance(value, int):
                                 
            p += _pb_int_field(field, value)
        else:
                                 
            p += _pb_str_field(field, value)
    return await aes_encrypt(bytes(p), AES_KEY, AES_IV)

                              
async def build_getlogindata_payload(open_id, access_token, platform, client_version, device_info):
                         
                                  
    return await build_majorlogin_payload(open_id, access_token, platform, client_version, device_info, gld=True)
