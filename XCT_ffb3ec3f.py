import time

                              
OB_VERSION = "OB56"
                              
PAYLOAD_OB = "OB56"
                              
DEFAULT_CLIENT_VER = "1.135.3"
                              
CLIENT_VERSION = "1.135.3"
                              
VERSION_CODE = "2019121489"
                              
ONLINE_PORT = 39698
                              
CHAT_PORT = 39800
                              
AES_KEY = bytes([52, 62, 33, 63, 68, 77, 70, 42, 52, 85, 43, 58, 84, 36, 46, 52])
                              
AES_IV = bytes([116, 114, 117, 49, 42, 101, 78, 33, 116, 73, 67, 46, 98, 125, 106, 126])
                              
ME_REGIONS = ("ME", "MENA", "MIDDLE_EAST")
                              
ACCOUNTS_FILE = "account.txt"
                              
TARGETS_FILE = "targets.json"
                              
LOGIN_URL = "https://loginbp.ppmainecoonghj.com"
                              
CLIENT_URL = "https://clientbp.ppmainecoonghj.com"
                              
INFO_API_URL = "https://kiradevx-info.kiradev.workers.dev"
                              
CHECK_API_URL = "https://kiradevx-check.kiradev.workers.dev"
                              
BIO_API_URL = "https://kiradevx-bio.kiradev.workers.dev"
                              
START_JITTER_MIN = 0.5
                              
START_JITTER_MAX = 1.2
                              
STAGGER_MIN = 0.2
                              
STAGGER_MAX = 0.6
                              
LOGIN_RETRY_DELAY = 1.8
                              
LOGIN_MAX_RETRIES = 4
                              
GLD_MAX_RETRIES = 4
                              
TCP_KEEPALIVE_SEC = 8
                              
TCP_RECONNECT_LIMIT = 5
                              
SESSION_LIFETIME = 5.5 * 3600
                              
FIELD_57 = '7428b253defc164018c604a1ebbfebdf'
                              
FIELD_74 = '/data/app/com.dts.freefireth-IvlePL3CBy1rVOMJGfd-wA==/lib/arm64'
                              
FIELD_77 = '2005116b63d621a3d42d55a46afff998|/data/app/com.dts.freefireth-IvlePL3CBy1rVOMJGfd-wA==/base.apk'
                              
FIELD_94 = 'KqsHT60SZJ2vbUIUIKXlL1vAhOPCowY+c96F3FQ1xVV6FLAULrqvG8rcurMU2tygUYH9ae+rcUYyH9rNoJ/pdHo7KP0='
                              
FIELD_102_HEX = '42501612005d5e004a570f445e07160e4a6e0f020f5d0f7d5c0f7c0b535d6d0f0262'
                              
FIELD_106 = 'https://dl.ak.freefiremobile.com/live/ABHotUpdates/|https://core-ak.freefiremobile.com/live/ABHotUpdates/|6a424c8e961f5b2ca2bb70259b5a2685'
                              
FIELD_107 = '1.108e74e66cea27d2'
                              
FIELD_108_HEX = '47475245010101007a020000cff8833a5bee5906e5491c638e6fa114a744e3e5e131eac82310a768847fb8358a817489c1945625a1344568c754ead36f88f25313b5749eecaaaa3a81f91d6bf2efab57aec61f459261933d46ac0835f156906845d2bf0a36bc2dcbfaecd52f398451f027a960103c56929296c279bb428a2fb877d51a453853da6dae08a5cf7177ff990b78adcf8e13e4ec37ba9d6573f3fcbb33f24c455cdf062fec3ff9c2f920dbec40bd27f1703dbf258c6a335cfcc6a1da0ea6d8f1398c3c30cb71664fda515b81ea574bd5e9d17e0f4893a1fcbc9ad0397476ae29c6181d6bdaaef5139dda6120f23ba15654edbbf9b656ad8892debe8e2ca14be60c59ef8e02af8521c3fc7b6ca72be69a0124992a6149ce372031053a0de911d0b69fdab5eb3111e7bca4214ec70c770dce025496730de0e0674e3a9574872596193b399aa4ac78a77ba91499bb9eddd50d5bb76b74ed9bb34ffddfad145caa8c627e09b1b9845c71a38bc4b8551d706a8bcb7906a1db46a8e28b93110e64aafe19c65fca22871b347a1bb1274ef34aa3dca5a13538039969970023565968470f021627f84062e8d6a86a527fd61e8bf0e5fe6a76a06bf338f4369ab0ebe1f1968d814ced7504ccc7fe6af86bb1eb3a2e243ededc38d72b41b414c398500d3132147b991c589cd1096b1d3d777c2cfae8076f044e1812cdfc645af4eeacaa57ebc8636ae5390c52b7206754ed5674b94cdf124878f56682cfc10b4c9c2695a74afb63a47b106ad76688cf936554d9dca3bcf20da3c5f52842dc7449c32c4323bb748753eb5839303c482e3b25471ab4f75c507354a478f1f0c6cab601d4e63653c5bc756dd5cd687d47b0825bda0b728faef36a9db60cd2e8e2dfe001a94fc5f7773117c13ca7d97ea3578ef3933ce6db8f5394665aebebd4ea34b7e009744519255da18e0e8c11cd3e54'

                     
                              
def ga_sv():
                         
                                  
    return str(int(time.time()))

                     
                              
def base_headers():
                         
                                  
    return {
        'User-Agent': 'UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)',
        'Connection': 'close',
        'Accept-Encoding': 'gzip',
        'Content-Type': 'application/x-www-form-urlencoded',
        'X-Unity-Version': '2018.4.12f1',
        'X-GA-SV': ga_sv(),
        'X-GA': 'v1 1',
        'ReleaseVersion': OB_VERSION,
    }

                              
BASE_HEADERS = base_headers()
                     

                              
Hr = {
    'User-Agent': "Dalvik/2.1.0 (Linux; U; Android 11; ASUS_Z01QD Build/PI)",
    'Connection': "Keep-Alive",
    'Accept-Encoding': "gzip",
    'Content-Type': "application/x-www-form-urlencoded",
    'Expect': "100-continue",
    'X-Unity-Version': "2018.4.11f1",
    'X-GA': "v1 1",
    'X-GA-SV': ga_sv(),
    'ReleaseVersion': OB_VERSION}

                              
def refresh_headers(headers=None):
                                  
    target = Hr if headers is None else headers
    target['ReleaseVersion'] = OB_VERSION
    target['X-GA-SV'] = ga_sv()
    return target
