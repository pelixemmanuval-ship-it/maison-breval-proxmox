#!/usr/bin/env python3

import json
import ssl
import socket
import time
import urllib.request
import urllib.parse
import urllib.error

NODE = "pve"
TEMPLATE = 100
VMID = 513
NAME = "breval-caisse-auto"
STORAGE = "nfs-shared"
POOL = "breval-auto"

API = f"https://{socket.getfqdn()}:8006/api2/json"

with open("/root/breval-api-token.json") as f:
    token = json.load(f)["value"]

context = ssl.create_default_context(
    cafile="/etc/pve/pve-root-ca.pem"
)

def api(method, path, params=None):
    data = urllib.parse.urlencode(params).encode() if params else None
    request = urllib.request.Request(
        API + path,
        data=data,
        method=method,
        headers={
            "Authorization":
                "PVEAPIToken=breval-deploy@pve!automation=" + token
        }
    )
    try:
        with urllib.request.urlopen(request, context=context, timeout=60) as response:
            return json.load(response)["data"]
    except urllib.error.HTTPError as error:
        raise SystemExit(
            f"Erreur API {error.code}: {error.read().decode()}"
        )

def wait_task(upid):
    encoded = urllib.parse.quote(upid, safe="")
    deadline = time.monotonic() + 1200
    while time.monotonic() < deadline:
        status = api("GET", f"/nodes/{NODE}/tasks/{encoded}/status")
        if status["status"] == "stopped":
            if status.get("exitstatus") != "OK":
                raise SystemExit(status.get("exitstatus"))
            print("TASK OK")
            return
        time.sleep(3)
    raise SystemExit("Delai maximal depasse")

start = time.monotonic()

print("[1/4] Verification du template")
api("GET", f"/nodes/{NODE}/qemu/{TEMPLATE}/config")

print("[2/4] Clonage complet de la VM")
task = api("POST", f"/nodes/{NODE}/qemu/{TEMPLATE}/clone", {
    "newid": VMID,
    "name": NAME,
    "full": 1,
    "storage": STORAGE,
    "pool": POOL
})
wait_task(task)

print("[3/4] Configuration Cloud-Init")
api("PUT", f"/nodes/{NODE}/qemu/{VMID}/config", {
    "ciuser": "cloudadmin",
    "ipconfig0": "ip=dhcp",
    "cicustom": "vendor=nfs-shared:snippets/breval-caisse.yaml"
})

print("[4/4] Demarrage de la VM")
task = api("POST", f"/nodes/{NODE}/qemu/{VMID}/status/start")
wait_task(task)

print("DEPLOIEMENT API REUSSI")
print(f"VM : {VMID} - {NAME}")
print(f"Duree : {time.monotonic() - start:.1f} secondes")
