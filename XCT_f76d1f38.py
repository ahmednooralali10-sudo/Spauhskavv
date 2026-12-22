import random
import uuid

                              
def get_device_for_account(account_identifier: str) -> dict:
                         
                                  
    return {
        "unique_device_id": f"Google|{str(uuid.uuid4())}",
        "brand": "Samsung",
        "model": "SM-N9860",
        "gpu_renderer": "Adreno (TM) 750",
        "system_software": "Android OS 14 / API-34 (UQ1A.240205.08180011/lyb.20260818.001116)",
        "screen_width": 1600,
        "screen_height": 900,
        "screen_dpi": "240",
        "memory": 5944,
        "processor_details": "x86-64 SSE3 SSE4.1 SSE4.2 AVX | 2865 | 6",
        "client_ip": f"{random.randint(103, 223)}.{random.randint(10, 250)}.{random.randint(10, 250)}.{random.randint(10, 250)}",
    }
