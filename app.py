import asyncio
import json
import os
import sys
import time
import uuid

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
os.chdir(BASE)

from aiohttp import web
from XCT_2216dbdc import GeNeRaTeAccEss
from XCT_2f838d41 import GetLoginData, MajorLogin, PingLogin
from XCT_d9924212 import xAuThSTarTuP
from XCT_8da53b03 import DecRypTLoGinDaTa, DecRypTMajoRLoGin
from XCT_f59af1b4 import EncRypTGetLoginData, EncRypTMajoRLoGin
from XCT_281f06d3 import AutH_Chat
from XCT_88b8a96f import CreateNewSquad
from XCT_2e7724e2 import DeCode_PackEt
from XCT_d9dd61f8 import SendInvite

ACCOUNTS_FILE = os.environ.get("XCT_ACCOUNTS_FILE", os.path.join(BASE, "XCT_accounts.json"))
API_KEY = os.environ.get("XCT_API_KEY", "")
HOST = os.environ.get("XCT_HOST", os.environ.get("HOST", "0.0.0.0"))
PORT = int(os.environ.get("PORT", os.environ.get("XCT_PORT", "8080")))
ACCOUNT_TIMEOUT = int(os.environ.get("XCT_ACCOUNT_TIMEOUT", "90"))
DEFAULT_WAIT_SECONDS = float(os.environ.get("XCT_WAIT_SECONDS", "0"))
DEFAULT_DELAY = float(os.environ.get("XCT_DELAY", "0"))
BATCH_SIZE = max(1, int(os.environ.get("XCT_BATCH_SIZE", "20")))
CONCURRENCY = max(1, int(os.environ.get("XCT_CONCURRENCY", str(BATCH_SIZE))))
MAX_STORED_RESULTS = max(100, int(os.environ.get("XCT_MAX_RESULTS", "500")))

JOBS = {}
RESULTS_LOCK = asyncio.Lock()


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


def load_accounts():
    if not os.path.exists(ACCOUNTS_FILE):
        return []
    with open(ACCOUNTS_FILE, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = data.get("accounts", [])
    return data if isinstance(data, list) else []


async def run_one_account(acc, target, region, wait_seconds):
    started = time.perf_counter()
    timings = {}
    result = {
        "name": acc.get("name", ""),
        "leader_id": None,
        "team_code": "",
        "invite_sent": False,
        "target_present": False,
        "ok": False,
        "error": None,
        "seconds": 0,
        "timings": timings,
    }
    w = None
    cw = None
    tasks = []
    try:
        if not acc.get("uid") or not acc.get("password"):
            raise ValueError("account missing uid/password")
        region = acc.get("region") or region

        t0 = time.perf_counter()
        open_id, access_token = await GeNeRaTeAccEss(acc["uid"], acc["password"])
        timings["oauth"] = round(time.perf_counter() - t0, 2)
        if not open_id or not access_token:
            raise RuntimeError("guest_oauth_failed")

        t0 = time.perf_counter()
        resp = await MajorLogin(await EncRypTMajoRLoGin(open_id, access_token, 2))
        if not resp or b"Protection Bypass" in resp:
            raise RuntimeError("major_login_rejected_or_banned")
        auth = await DecRypTMajoRLoGin(resp)
        await PingLogin()
        ld = await GetLoginData(
            auth.url,
            await EncRypTGetLoginData(open_id, access_token, 2),
            auth.token,
        )
        info = await DecRypTLoGinDaTa(ld)
        timings["login"] = round(time.perf_counter() - t0, 2)
        result["leader_id"] = int(auth.account_uid)

        t0 = time.perf_counter()
        cip, cport = info.AccountIP_Port.split(":")
        cpkt = await xAuThSTarTuP(
            int(auth.account_uid), auth.token, int(auth.timestamp),
            auth.key, auth.iv, chat=True
        )
        cr, cw = await asyncio.wait_for(asyncio.open_connection(cip, int(cport)), 15)
        cw.write(bytes.fromhex(cpkt))
        await cw.drain()

        ip, port = info.Online_IP_Port.split(":")
        pkt = await xAuThSTarTuP(
            int(auth.account_uid), auth.token, int(auth.timestamp),
            auth.key, auth.iv
        )
        r, w = await asyncio.wait_for(asyncio.open_connection(ip, int(port)), 15)
        w.write(bytes.fromhex(pkt))
        await w.drain()
        timings["connect"] = round(time.perf_counter() - t0, 2)

        team_ready = asyncio.Event()
        target_ready = asyncio.Event()
        state = {"team_code": "", "chatcode": "", "target_present": False, "frames": 0}

        async def collector():
            buf = b""
            try:
                while True:
                    data = await r.read(65536)
                    if not data:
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
                        if typ.startswith("05") and ln > 10:
                            try:
                                dec = await DeCode_PackEt(frame[5:].hex())
                                d = json.loads(dec) if dec else {}
                                fl = flat(d)
                                m = dict(fl)
                                if "5.11" in m:
                                    state["team_code"] = str(m["5.11"]).zfill(7)
                                if "5.17" in m:
                                    state["chatcode"] = str(m["5.17"])
                                if state["team_code"] and state["chatcode"]:
                                    team_ready.set()
                                if str(target) in [str(v) for _, v in fl]:
                                    state["target_present"] = True
                                    target_ready.set()
                            except Exception:
                                pass
            except asyncio.CancelledError:
                pass

        async def chat_collector():
            try:
                while True:
                    data = await cr.read(65536)
                    if not data:
                        return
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

        tasks = [
            asyncio.create_task(collector()),
            asyncio.create_task(chat_collector()),
            asyncio.create_task(keepalive()),
        ]

        t0 = time.perf_counter()
        p = await CreateNewSquad(auth.key, auth.iv, region)
        w.write(bytes.fromhex(p) if isinstance(p, str) else p)
        await w.drain()
        try:
            await asyncio.wait_for(team_ready.wait(), timeout=6.0)
        except asyncio.TimeoutError:
            pass
        timings["squad"] = round(time.perf_counter() - t0, 2)

        result["team_code"] = state["team_code"]
        if not state["team_code"]:
            raise RuntimeError("squad_create_no_team_code")

        if state["chatcode"]:
            try:
                jc = await AutH_Chat(
                    3, int(auth.account_uid), state["chatcode"], auth.key, auth.iv
                )
                cw.write(bytes.fromhex(jc) if isinstance(jc, str) else jc)
                await cw.drain()
            except Exception:
                pass

        t0 = time.perf_counter()
        inv = await SendInvite(target, auth.key, auth.iv, region)
        w.write(bytes.fromhex(inv) if isinstance(inv, str) else inv)
        await w.drain()
        timings["invite"] = round(time.perf_counter() - t0, 2)
        result["invite_sent"] = True
        result["ok"] = True

        if wait_seconds > 0:
            t0 = time.perf_counter()
            try:
                await asyncio.wait_for(target_ready.wait(), timeout=wait_seconds)
            except asyncio.TimeoutError:
                pass
            timings["wait_target"] = round(time.perf_counter() - t0, 2)

        result["target_present"] = state["target_present"]
        result["team_code"] = state["team_code"]
    except Exception as e:
        result["error"] = f"{type(e).__name__}: {e}"[:200]
        result["ok"] = bool(result["invite_sent"])
    finally:
        for t in tasks:
            t.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        if w is not None:
            w.close()
        if cw is not None:
            cw.close()
        result["seconds"] = round(time.perf_counter() - started, 2)
    return result


async def run_job(job):
    job["status"] = "running"
    job["started_at"] = int(time.time())
    sem = asyncio.Semaphore(CONCURRENCY)
    cursor = 0
    cycle = 0

    async def worker(global_idx, acc):
        if job.get("stop_requested"):
            return
        async with sem:
            if job.get("stop_requested"):
                return
            job["current"] = {"index": global_idx, "name": acc.get("name", "")}
            print(
                f"[{job['job_id']}] cycle={cycle} acc={global_idx} "
                f"{acc.get('name', '')} -> {job['uid']}",
                flush=True,
            )
            try:
                res = await asyncio.wait_for(
                    run_one_account(acc, job["uid"], job["region"], job["wait_seconds"]),
                    ACCOUNT_TIMEOUT,
                )
            except asyncio.TimeoutError:
                res = {
                    "name": acc.get("name", ""),
                    "leader_id": None,
                    "team_code": "",
                    "invite_sent": False,
                    "target_present": False,
                    "ok": False,
                    "error": "account_timeout",
                    "seconds": ACCOUNT_TIMEOUT,
                    "timings": {},
                }
            res["index"] = global_idx
            res["cycle"] = cycle
            async with RESULTS_LOCK:
                job["sent_count"] += 1
                if res["ok"]:
                    job["success_count"] += 1
                else:
                    job["failed_count"] += 1
                if res["target_present"]:
                    job["confirmed_count"] += 1
                job["results"].append(res)
                if len(job["results"]) > MAX_STORED_RESULTS:
                    del job["results"][:len(job["results"]) - MAX_STORED_RESULTS]
            print(
                f"[{job['job_id']}] acc={global_idx} ok={res['ok']} "
                f"sent={res['invite_sent']} team={res['team_code']} "
                f"sec={res['seconds']} timings={res.get('timings')} error={res['error']}",
                flush=True,
            )

    try:
        while not job.get("stop_requested"):
            accounts = load_accounts()
            if not accounts:
                job["status"] = "error"
                job["error"] = "no accounts in XCT_accounts.json"
                break

            cycle += 1
            job["cycle"] = cycle
            n = len(accounts)
            batch = [accounts[(cursor + k) % n] for k in range(min(BATCH_SIZE, n))]
            start_idx = cursor
            cursor = (cursor + len(batch)) % n

            gathered = await asyncio.gather(
                *(worker(start_idx + k + 1, acc) for k, acc in enumerate(batch)),
                return_exceptions=True,
            )
            for item in gathered:
                if isinstance(item, BaseException):
                    print(f"[{job['job_id']}] worker_exc={type(item).__name__}: {item}", flush=True)

            if job.get("stop_requested"):
                break
            if job["delay"] > 0:
                await asyncio.sleep(job["delay"])

        job["status"] = "stopped" if job.get("stop_requested") else job["status"]
    except Exception as e:
        job["status"] = "error"
        job["error"] = f"{type(e).__name__}: {e}"[:200]
    finally:
        job["current"] = None
        job["finished_at"] = int(time.time())


def public_job(job):
    results = job["results"]
    return {
        "ok": True,
        "job_id": job["job_id"],
        "uid": job["uid"],
        "status": job["status"],
        "mode": "continuous_batch",
        "batch_size": BATCH_SIZE,
        "cycle": job.get("cycle", 0),
        "done": job.get("sent_count", len(results)),
        "success": job.get("success_count", 0),
        "confirmed": job.get("confirmed_count", 0),
        "failed": job.get("failed_count", 0),
        "current": job["current"],
        "wait_seconds": job["wait_seconds"],
        "delay": job["delay"],
        "concurrency": CONCURRENCY,
        "results": results[-50:],
        "error": job.get("error"),
        "created_at": job["created_at"],
        "started_at": job["started_at"],
        "finished_at": job["finished_at"],
    }


def authorized(request):
    if not API_KEY:
        return True
    return request.headers.get("X-API-Key") == API_KEY or request.query.get("key") == API_KEY


def clamp_float(value, default, low, high):
    try:
        return max(low, min(high, float(value)))
    except (TypeError, ValueError):
        return default


async def health(request):
    try:
        count = len(load_accounts())
    except Exception:
        count = -1
    running = [j["job_id"] for j in JOBS.values() if j["status"] in ("queued", "running")]
    return web.json_response({
        "ok": True,
        "service": "XCT OB56 Invite API",
        "accounts": count,
        "batch_size": BATCH_SIZE,
        "concurrency": CONCURRENCY,
        "active_jobs": running,
    })


async def index(request):
    return web.json_response({
        "ok": True,
        "service": "XCT OB56 Invite API",
        "endpoints": {
            "health": "/health",
            "start_continuous_20": "/inv?uid=<PLAYER_ID>",
            "stop_job": "/inv/stop?job_id=<JOB_ID>",
            "stop_all": "/inv/stop",
            "job_status": "/inv/status?job_id=<JOB_ID>",
        },
    })


async def inv(request):
    if not authorized(request):
        return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
    uid_raw = request.query.get("uid", "").strip()
    if not uid_raw.isdigit() or not (5 <= len(uid_raw) <= 15):
        return web.json_response({"ok": False, "error": "uid must be 5-15 digits"}, status=400)
    try:
        accounts = load_accounts()
    except Exception as e:
        return web.json_response({"ok": False, "error": f"accounts_file_error: {e}"}, status=500)
    if not accounts:
        return web.json_response(
            {"ok": False, "error": "no accounts in XCT_accounts.json"}, status=500
        )

    job = {
        "job_id": uuid.uuid4().hex[:12],
        "uid": int(uid_raw),
        "region": request.query.get("region", "ME").upper()[:4] or "ME",
        "delay": clamp_float(request.query.get("delay"), DEFAULT_DELAY, 0, 30),
        "wait_seconds": clamp_float(request.query.get("wait_seconds"), DEFAULT_WAIT_SECONDS, 0, 30),
        "status": "queued",
        "cycle": 0,
        "sent_count": 0,
        "success_count": 0,
        "confirmed_count": 0,
        "failed_count": 0,
        "stop_requested": False,
        "current": None,
        "results": [],
        "error": None,
        "created_at": int(time.time()),
        "started_at": None,
        "finished_at": None,
    }
    JOBS[job["job_id"]] = job
    task = asyncio.create_task(run_job(job))
    job["_task"] = task
    data = public_job(job)
    data["status_url"] = f"/inv/status?job_id={job['job_id']}"
    data["stop_url"] = f"/inv/stop?job_id={job['job_id']}"
    return web.json_response(data, status=202)


async def inv_stop(request):
    if not authorized(request):
        return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
    job_id = request.query.get("job_id", "").strip()
    stopped = []
    if job_id:
        job = JOBS.get(job_id)
        if not job:
            return web.json_response({"ok": False, "error": "job_not_found"}, status=404)
        job["stop_requested"] = True
        stopped.append(job_id)
    else:
        for jid, job in JOBS.items():
            if job["status"] in ("queued", "running"):
                job["stop_requested"] = True
                stopped.append(jid)
    return web.json_response({"ok": True, "stopped": stopped})


async def inv_status(request):
    if not authorized(request):
        return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
    job = JOBS.get(request.query.get("job_id", ""))
    if not job:
        return web.json_response({"ok": False, "error": "job_not_found"}, status=404)
    return web.json_response(public_job(job))


def main():
    app = web.Application()
    app.router.add_get("/", index)
    app.router.add_get("/health", health)
    app.router.add_get("/inv", inv)
    app.router.add_get("/inv/stop", inv_stop)
    app.router.add_get("/inv/status", inv_status)
    print(
        f"XCT OB56 Invite API on http://{HOST}:{PORT} "
        f"accounts_file={ACCOUNTS_FILE} batch_size={BATCH_SIZE} concurrency={CONCURRENCY}",
        flush=True,
    )
    web.run_app(app, host=HOST, port=PORT)


if __name__ == "__main__":
    main()
