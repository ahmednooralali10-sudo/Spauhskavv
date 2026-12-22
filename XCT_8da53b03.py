import XCT_0897f07e as MajoRLoGinrEs_pb2
import XCT_04b5db67 as PorTs_pb2

                              
async def DecRypTMajoRLoGin(response):
                                  
    for offset in range(min(150, len(response))):
                                      
        try:
            proto = MajoRLoGinrEs_pb2.MajorLoginRes()
            proto.ParseFromString(response[offset:])
            if proto.account_uid > 0 and proto.token:
                return proto
        except Exception:
            continue
    raise ValueError('MajorLogin response parse failed')

                              
async def DecRypTLoGinDaTa(data):
                                  
    for offset in range(min(150, len(data))):
                                      
        try:
            proto = PorTs_pb2.GetLoginData()
            proto.ParseFromString(data[offset:])
            if proto.Online_IP_Port and ':' in proto.Online_IP_Port:
                return proto
        except Exception:
            continue
    raise ValueError('GetLoginData response parse failed')
