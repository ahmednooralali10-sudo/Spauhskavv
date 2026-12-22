from XCT_ffb3ec3f import CLIENT_VERSION
from XCT_e7084340 import build_getlogindata_payload, build_majorlogin_payload
from XCT_f76d1f38 import get_device_for_account

                              
async def EncRypTMajoRLoGin(open_id, access_token, platform_id):
                                  
    device_info = get_device_for_account(open_id)
    return await build_majorlogin_payload(open_id, access_token, platform_id, CLIENT_VERSION, device_info)

                              
async def EncRypTGetLoginData(open_id, access_token, platform_id):
                                  
    device_info = get_device_for_account(open_id)
    return await build_getlogindata_payload(open_id, access_token, platform_id, CLIENT_VERSION, device_info)
