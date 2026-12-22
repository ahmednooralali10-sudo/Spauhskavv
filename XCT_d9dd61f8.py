from XCT_1bfd6205 import GeneRaTePk
from XCT_1e98eef7 import CrEaTe_ProTo

                              
async def SendInvite(target_uid, K, V, region):
                                  
    fields = {
        1: 2,
        2: {
            1: int(target_uid),
            2: 'ME',
            4: 1
        }
    }
    if region.lower() == "ind":
        packet = '0514'
    elif region.lower() == "bd":
        packet = "0519"
    else:
        packet = "0515"
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), packet, K, V)
