# 컴네 프로젝트 FTP 클라이언트 캡처용 테스트 서버
# 실행: python ftp_test_server.py
# 접속 정보: Website 127.0.0.1 / Username 아무거나 / Password 아무거나
# 종료: 이 창에서 Ctrl + C
import os
import socket
import threading

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ftp_root")


def prepare_root():
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "images"), exist_ok=True)
    sample = os.path.join(ROOT, "readme.txt")
    if not os.path.exists(sample):
        with open(sample, "w", encoding="utf-8") as f:
            f.write("FTP test file\n")


def handle(conn):
    cwd = ROOT
    data_listener = None

    def send(line):
        conn.sendall((line + "\r\n").encode("utf-8"))
        print("S>", line)

    def path(name):
        return os.path.abspath(os.path.join(cwd, name))

    reader = conn.makefile("rb")
    send("220 Test FTP server ready")
    while True:
        raw = reader.readline()
        if not raw:
            break
        line = raw.decode("utf-8", "replace").rstrip("\r\n")
        print("C>", line)
        cmd, _, arg = line.partition(" ")
        cmd = cmd.upper()
        try:
            if cmd == "USER":
                send("331 Password required")
            elif cmd == "PASS":
                send("230 Login successful")
            elif cmd == "TYPE":
                send("200 Type set to " + arg)
            elif cmd == "PASV":
                data_listener = socket.socket()
                data_listener.bind(("127.0.0.1", 0))
                data_listener.listen(1)
                port = data_listener.getsockname()[1]
                send(f"227 Entering Passive Mode (127,0,0,1,{port // 256},{port % 256})")
            elif cmd in ("LIST", "RETR", "STOR"):
                if data_listener is None:
                    send("425 Use PASV first")
                    continue
                if cmd == "RETR" and not os.path.isfile(path(arg)):
                    send("550 No such file")
                    continue
                data_conn, _ = data_listener.accept()
                send("150 Opening data connection")
                if cmd == "LIST":
                    lines = []
                    for name in sorted(os.listdir(cwd)):
                        full = os.path.join(cwd, name)
                        kind = "d" if os.path.isdir(full) else "-"
                        size = os.path.getsize(full)
                        lines.append(f"{kind}rw-r--r-- 1 ftp ftp {size:>8} {name}\r\n")
                    data_conn.sendall("".join(lines).encode("utf-8"))
                elif cmd == "RETR":
                    with open(path(arg), "rb") as f:
                        data_conn.sendall(f.read())
                else:
                    with open(path(arg), "wb") as f:
                        while True:
                            chunk = data_conn.recv(65536)
                            if not chunk:
                                break
                            f.write(chunk)
                data_conn.close()
                data_listener.close()
                data_listener = None
                send("226 Transfer complete")
            elif cmd == "CWD":
                target = path(arg)
                if os.path.isdir(target) and target.startswith(ROOT):
                    cwd = target
                    send("250 Directory changed")
                else:
                    send("550 No such directory")
            elif cmd == "MKD":
                os.mkdir(path(arg))
                send(f'257 "{arg}" created')
            elif cmd == "RMD":
                os.rmdir(path(arg))
                send("250 Directory removed")
            elif cmd == "DELE":
                os.remove(path(arg))
                send("250 File deleted")
            elif cmd == "QUIT":
                send("221 Goodbye")
                break
            else:
                send("502 Command not implemented")
        except OSError as e:
            send("550 " + str(e))
    conn.close()


if __name__ == "__main__":
    prepare_root()
    server = socket.socket()
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("127.0.0.1", 21))
    server.listen()
    print("테스트 FTP 서버 실행 중: 127.0.0.1:21 (종료: Ctrl + C)")
    print("파일 폴더:", ROOT)
    while True:
        client, _ = server.accept()
        threading.Thread(target=handle, args=(client,), daemon=True).start()
