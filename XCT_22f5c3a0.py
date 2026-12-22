def _pb_varint(n):
                                  
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            b |= 0x80
        out.append(b)
        if not n:
            break
    return bytes(out)

                              
def _pb_tag(f, wt):
                                  
    return _pb_varint((f << 3) | wt)

                              
def _pb_str_field(f, v):
                                  
    d = v.encode("utf-8") if isinstance(v, str) else bytes(v)
    return _pb_tag(f, 2) + _pb_varint(len(d)) + d

                              
def _pb_int_field(f, v):
                                  
    return _pb_tag(f, 0) + _pb_varint(int(v))

                              
def _pb_msg_field(f, in_):
                                  
    return _pb_tag(f, 2) + _pb_varint(len(in_)) + in_
