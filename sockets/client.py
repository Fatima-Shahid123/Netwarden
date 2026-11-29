"Netwarden TCP client:connects to the server,sends a message,prints the reply"
"usage:"
"python client.py 127.0.0.1 , python client.py 192.168.1.20 --message ""hello from patner"

import argparse
import socket
import time 

def main()->None:
    parser=argparse.ArgumentParser(description="Netwarden TCP client")
    parser.add_argument("server_ip",help="IP address of the server")
    parser.add_argument("--port",type=int,default=9000)
    parser.add_argument("--message",default="hello from client")
    parser.add_argument("--hold", type=int, default=0,
                        help="seconds to keep the connection open after the reply "
                             "(use ~30 to capture ss -tnp / netstat output)")
    args = parser.parse_args()

    try:
        with socket.create_connection((args.server_ip,args.port),timeout=5) as sock:
            local_ip,local_port=sock.getsockname()
            print(f"Connected:{local_ip}:{local_port}->{args.server_ip}:{args.port}")
            sock.sendall(args.message.encode())
            reply=sock.recv(1024).decode()
            print(f"Server replied:{reply}")
            if args.hold:
                print(f"Holding the connection open for {args.hold}s -run ss -tnp / netstat now")
                time.sleep(args.hold)
    except ConnectionRefusedError:
        print(f"Connection refused by {args.server_ip:{args.port}}"
              "(nothing is listening on that address)")

    except OSError as exc:
        print(f"Connection failed:{exc}")


if __name__ == "__main__":
    main()
