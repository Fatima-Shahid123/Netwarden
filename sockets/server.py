"""
"Netwarden TCO SERVER:  tells each client whether it is LOCAL OR REMOTE"
Usage:
python server.py --host 127.0.0.1 #test 1 and 2
python server.py --host 0.0.0.0 test 3 and 4 
local =client IP is 127.0.0.1 or the server's own IP
REMOTE=ANY other IP
"""

import argparse
import json
import os
import socket
import threading
import urllib.request
from datetime import datetime

def classify(client_ip:str,server_ip:str)->str:
    """Local if the client is one the same PC,otherwise REMOTE"""
    if client_ip=="127.0.0.1" or client_ip==server_ip:
        return "LOCAL"
    return "REMOTE"

def report(url:str,key:str,client_ip:str,client_port:int,server_port:int,verdict:str)->None:
    """send the connection event to the API"""
    body=json.dumps({
        "client_ip":client_ip,
        "client_port":client_port,
        "server_port":server_port,
        "verdict":verdict,
    }).encode()
    req=urllib.request.Request(
        url,data=body,method="POST",
        headers={"Content-Type":"application/json","X-Reporter-Key":key},
    )
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            print(f"    reported to API (HTTP {resp.status})")
    except Exception as exc:  
        print(f"    could not report to API: {exc}")




def handle(conn:socket.socket,addr,args)->None:
    client_ip,client_port=addr[0],addr[1]
    #the address this connection arrived on is the server's own IP for this client
    server_ip,server_port=conn.getsockname()[0],conn.getsockname()[1]
    verdict=classify(client_ip,server_ip)
    stamp=datetime.now().strftime("%H:%M:%S")
    print(f"[{stamp}] Connection  client={client_ip}:{client_port}  "
          f"server={server_ip}:{server_port}  -> {verdict}")
    try:
        data=conn.recv(1024)
        if data:
            print(f"    message: {data.decode(errors='replace').strip()}")
        conn.sendall(verdict.encode())
        if args.report_url:
            report(args.report_url, os.getenv("REPORTER_KEY", ""),
                   client_ip, client_port, server_port, verdict)
       #keep the connection open until the client closes it,so that 
       # ss -tnp / netstat can show it while --hold is used on the client
        conn.settimeout(120)
        try:
            conn.recv(1)
        except OSError:
            pass
    finally:
        conn.close()




def main() -> None:
    parser=argparse.ArgumentParser(description="NetWarden LOCAL/REMOTE TCP server")
    parser.add_argument("--host",default="127.0.0.1",
                        help="address to bind: 127.0.0.1 (this PC only) or 0.0.0.0 (all interfaces)")
    parser.add_argument("--port",type=int,default=9000)
    parser.add_argument("--report-url",default=None,
                        help="optional API URL that receives each connection event")
    args = parser.parse_args()
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as listener:
        listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        listener.bind((args.host,args.port))
        listener.listen()
        print(f"Listening on {args.host}:{args.port}  (Ctrl+C to stop)")
        try:
            while True:
                conn, addr=listener.accept()
                  # returns a NEW connected socket
                threading.Thread(target=handle,args=(conn,addr,args),daemon=True).start()
        except KeyboardInterrupt:
            print("\nServer stopped.")


if __name__ == "__main__":
    main()



