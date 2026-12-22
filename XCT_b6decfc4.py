import argparse
import asyncio
import getpass
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
os.chdir(BASE)
from XCT_2216dbdc import GeNeRaTeAccEss
from XCT_2f838d41 import GetLoginData, MajorLogin, PingLogin
from XCT_d9924212 import xAuThSTarTuP
from XCT_8da53b03 import DecRypTLoGinDaTa, DecRypTMajoRLoGin
from XCT_f59af1b4 import EncRypTGetLoginData, EncRypTMajoRLoGin
from XCT_281f06d3 import AutH_Chat
from XCT_88b8a96f import CreateNewSquad
from XCT_2e7724e2 import DeCode_PackEt
from XCT_1bfd6205 import GeneRaTePk
from XCT_d9dd61f8 import SendInvite
from XCT_1e98eef7 import CrEaTe_ProTo

from XCT_1e98eef7 import CrEaTe_ProTo

async def glory_style_invite(target, key, iv, region):
    fields = {1: 2, 2: {1: int(target), 3: {1: "IDC1", 2: 500, 3: region}}}
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), "0515", key, iv)

def flat(d, prefix=""):
    out = []
    if isinstance(d, dict):
        for k in sorted(d, key=lambda x: int(x) if str(x).isdigit() else 999):
            v = d[k]
            data = v.get("data") if isinstance(v, dict) else v
            if isinstance(data, dict):
                out.extend(flat(data, f"{prefix}{k}."))
            else:
                out.append((f"{prefix}{k}", data))
    return out

def load_account():
    path = os.path.join(BASE, "XCT_accounts.json")
    if not os.path.exists(path):
        path = os.path.join(BASE, "accounts.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            accounts = json.load(f)
        if accounts:
            return accounts[0]
    uid = os.environ.get("BOT_UID")
    password = os.environ.get("BOT_PASSWORD")
    if uid and password:
        return {"uid": uid, "password": password, "name": os.environ.get("BOT_NAME", "")}
    uid = input("Bot account uid: ").strip()
    password = getpass.getpass("Bot account password: ")
    return {"uid": uid, "password": password, "name": ""}

async def main():
    parser = argparse.ArgumentParser(description="Send an OB56 squad invite to a player ID.")
    parser.add_argument("target", help="target player ID, e.g. 12345678901")
    parser.add_argument("--region", default="ME", help="region code (default: ME)")
    parser.add_argument("--hold", type=int, default=180,
                        help="seconds to keep the bot online after the invite (default: 180)")
    parser.add_argument("--retry-glory", action="store_true",
                        help="if the target never appears, retry once after 60s with the old Glory invite shape")
    args = parser.parse_args()
    target = int(args.target)

    acc = load_account()
    open_id, access_token = await GeNeRaTeAccEss(acc["uid"], acc["password"])
    if not open_id or not access_token:
        raise SystemExit("guest OAuth failed: check the bot account uid/password")

    resp = await MajorLogin(await EncRypTMajoRLoGin(open_id, access_token, 2))
    if not resp or b"Protection Bypass" in resp:
        raise SystemExit("MajorLogin rejected (Protection Bypass): the bot account may be banned")

    auth = await DecRypTMajoRLoGin(resp)
    await PingLogin()
    ld = await GetLoginData(
        auth.url,
        await EncRypTGetLoginData(open_id, access_token, 2),
        auth.token,
    )
    info = await DecRypTLoGinDaTa(ld)
    print("leader id", auth.account_uid, "name", acc.get("name", ""), flush=True)

                                                                           
    cip, cport = info.AccountIP_Port.split(":")
    cpkt = await xAuThSTarTuP(int(auth.account_uid), auth.token, int(auth.timestamp),
                              auth.key, auth.iv, chat=True)
    cr, cw = await asyncio.wait_for(asyncio.open_connection(cip, int(cport)), 15)
    cw.write(bytes.fromhex(cpkt))
    await cw.drain()
    print("chat connected", flush=True)
    await asyncio.sleep(1)

    ip, port = info.Online_IP_Port.split(":")
    pkt = await xAuThSTarTuP(int(auth.account_uid), auth.token, int(auth.timestamp),
                             auth.key, auth.iv)
    r, w = await asyncio.wait_for(asyncio.open_connection(ip, int(port)), 15)
    w.write(bytes.fromhex(pkt))
    await w.drain()
    print("online connected", flush=True)

    state = {"team_code": "", "code": "", "chatcode": "", "group": "",
             "target_present": False, "frames": 0}

    async def collector():
        buf = b""
        try:
            while True:
                data = await r.read(65536)
                if not data:
                    print("online EOF", flush=True)
                    return
                buf += data
                while len(buf) >= 5:
                    typ = buf[:2].hex()
                    ln = int.from_bytes(buf[2:5], "big")
                    if ln > 200000:
                        buf = b""
                        break
                    if len(buf) < 5 + ln:
                        break
                    frame, buf = buf[:5 + ln], buf[5 + ln:]
                    state["frames"] += 1
                    summary = ""
                    if typ.startswith("05") and ln > 10:
                        try:
                            dec = await DeCode_PackEt(frame[5:].hex())
                            d = json.loads(dec) if dec else {}
                            fl = flat(d)
                            m = dict(fl)
                            if "5.11" in m:
                                state["team_code"] = str(m["5.11"]).zfill(7)
                            if "5.31" in m:
                                state["code"] = str(m["5.31"])
                            if "5.17" in m:
                                state["chatcode"] = str(m["5.17"])
                            if "5.14" in m:
                                state["group"] = str(m["5.14"])
                            if str(target) in [str(v) for _, v in fl]:
                                state["target_present"] = True
                                summary += f" TARGET_PRESENT len={ln}"
                        except Exception as e:
                            summary = f" decode_err={type(e).__name__}"
                    print("frame", typ, "len", ln, summary, flush=True)
        except asyncio.CancelledError:
            pass

    async def chat_collector():
        try:
            while True:
                data = await cr.read(65536)
                if not data:
                    print("chat EOF", flush=True)
                    return
                print("chat frame", data[:2].hex(), "len", len(data), flush=True)
        except asyncio.CancelledError:
            pass

    async def keepalive():
        try:
            while True:
                await asyncio.sleep(8)
                w.write(bytes.fromhex("0215"))
                await w.drain()
        except asyncio.CancelledError:
            pass

    tasks = [asyncio.create_task(collector()),
             asyncio.create_task(chat_collector()),
             asyncio.create_task(keepalive())]
    try:
        await asyncio.sleep(2)
        p = await CreateNewSquad(auth.key, auth.iv, args.region)
        w.write(bytes.fromhex(p) if isinstance(p, str) else p)
        await w.drain()
        print(">> create squad sent", flush=True)
        await asyncio.sleep(6)
        print("TEAM_CODE", state["team_code"], "CHAT_CODE", state["chatcode"],
              "GROUP", state["group"], flush=True)

        if state["chatcode"]:
            try:
                jc = await AutH_Chat(3, int(auth.account_uid), state["chatcode"],
                                     auth.key, auth.iv)
                cw.write(bytes.fromhex(jc) if isinstance(jc, str) else jc)
                await cw.drain()
                print(">> AutH_Chat squad sent", flush=True)
            except Exception as e:
                print("auth_chat err", type(e).__name__, flush=True)
        await asyncio.sleep(2)

        inv = await SendInvite(target, auth.key, auth.iv, args.region)
        w.write(bytes.fromhex(inv) if isinstance(inv, str) else inv)
        await w.drain()
        print(">> invite sent to", target, flush=True)

                                                                              
                                                                            
        elapsed = 0
        retried = False
        while elapsed < args.hold:
            await asyncio.sleep(10)
            elapsed += 10
            print(f"monitor {elapsed}s frames={state['frames']} "
                  f"target_present={state['target_present']}", flush=True)
            if (args.retry_glory and not retried and elapsed >= 60
                    and not state["target_present"]):
                retried = True
                inv = await glory_style_invite(target, auth.key, auth.iv, args.region)
                w.write(bytes.fromhex(inv) if isinstance(inv, str) else inv)
                await w.drain()
                print(">> glory-style invite sent", flush=True)

        print("FINAL team_code", state["team_code"],
              "target_present", state["target_present"],
              "frames", state["frames"], flush=True)
    finally:
        for t in tasks:
            t.cancel()
        w.close()
        cw.close()

if __name__ == "__main__":
    asyncio.run(main())
