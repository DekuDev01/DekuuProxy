import socket
import select
import threading
import time
import re
####################################
def send_msg_clan(replay, packet):
	replay  = replay.encode('utf-8')
	replay = replay.hex()
	hd = packet[0:8]
	packetLength = packet[8:10] #
	paketBody = packet[10:32]
	pyloadbodyLength = packet[32:34]#
	pyloadbody2 = packet[34:64]
	if "googleusercontent" in str(bytes.fromhex(packet)):
		pyloadlength = packet[64:68]#
		pyloadtext  = re.findall(r'{}(.*?)28'.format(pyloadlength) , packet[50:])[0]
		Tipy = packet[int(int(len(pyloadtext))+68):]
	elif "https" in str(bytes.fromhex(packet)) and "googleusercontent" not in str(bytes.fromhex(packet)):
		pyloadlength = packet[64:68]#
		pyloadtext  = re.findall(r'{}(.*?)28'.format(pyloadlength) , packet[50:])[0]
		Tipy = packet[int(int(len(pyloadtext))+68):]
		print(bytes.fromhex(pyloadlength))
	else:
		pyloadlength = packet[64:66]#
		pyloadtext  = re.findall(r'{}(.*?)28'.format(pyloadlength) , packet[50:])[0]
		Tipy = packet[int(int(len(pyloadtext))+66):]
	NewTextLength = (hex((int(f'0x{pyloadlength}', 16) - int(len(pyloadtext)//2) ) + int(len(replay)//2))[2:])
	if len(NewTextLength) ==1:
		NewTextLength = "0"+str(NewTextLength)
	NewpaketLength = hex(((int(f'0x{packetLength}', 16) - int(len(pyloadtext)//2) ) - int(len(pyloadlength))) + int(len(replay)//2) + int(len(NewTextLength)))[2:]
	NewPyloadLength = hex(((int(f'0x{pyloadbodyLength}', 16) - int(len(pyloadtext)//2)) -int(len(pyloadlength)) )+ int(len(replay)//2) + int(len(NewTextLength)))[2:]
	st_pack = hd + NewpaketLength +paketBody + NewPyloadLength +pyloadbody2+NewTextLength+ replay + Tipy
	return st_pack
####################################
SOCKS5 = 5
username = "bot"
password = "bot"
clientC = None
start = False
id_add = None
####################################
def handle_client(connection):
    version, nmethods = connection.recv(2)
    methods = get_available_methods(nmethods, connection)
    if 2 not in set(methods):
        connection.close()
        return
    connection.sendall(bytes([SOCKS5, 2]))
    if not verify(connection):
        return
    version, cmd, _, address_type = connection.recv(4)    
    if address_type == 1:
        address = socket.inet_ntoa(connection.recv(4))
    elif address_type == 3:
        domain_length = connection.recv(1)[0]
        domain = connection.recv(domain_length).decode("utf-8")
        address = socket.gethostbyname(domain)
    port = int.from_bytes(connection.recv(2), "big", signed=False)
    port2 = port
    remote = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    remote.connect((address, port))    
    bind_address = remote.getsockname()
    addr = int.from_bytes(socket.inet_aton(bind_address[0]), "big", signed=False)
    port = bind_address[1]
    reply = b"".join([
        SOCKS5.to_bytes(1, "big"),
        int(0).to_bytes(1, "big"),
        int(0).to_bytes(1, "big"),
        int(1).to_bytes(1, "big"),
        addr.to_bytes(4, "big"),
        port.to_bytes(2, "big"),
    ])
    connection.sendall(reply)   
    bot_fox(remote, connection, port2)
def verify(connection):
    version = connection.recv(1)[0]
    username_len = connection.recv(1)[0]
    username_recved = connection.recv(username_len).decode("utf-8")
    password_len = connection.recv(1)[0]
    password_recved = connection.recv(password_len).decode("utf-8")    
    if username_recved == username and password_recved == password:
        connection.send(bytes([version, 0]))
        return True
    connection.send(bytes([version, 0xFF]))
    connection.close()
    return False
def get_available_methods(nmethods, connection):
    return [connection.recv(1)[0] for _ in range(nmethods)]
def bot_fox(remote, client, port):
    global clientC, start,id_add
    if port == 39699:
        clientC = client
    while True:
        r, w, e = select.select([client, remote], [], [])
        if client in r:
            dataC = client.recv(4096)
            if remote.send(dataC) <= 0:
                break
        if remote in r:
            dataS = remote.recv(4096)
            if b'/gold' in dataS:
            	id = dataS.hex()[12:22]
            	clientC.send(bytes.fromhex(f"080000001308{id}100820022a0708a6b10318fa01"))
            if b"/dm" in dataS:
            	getin = client
            	id = dataS.hex()[12:22]
            	dor = "080000001608a29b81aa22100820022a0a08e7be0110b24f18c801*"
            	raks = dor.replace('*', id)
            	clientC.send(bytes.fromhex(raks))
            if client.send(dataS) <= 0:
                break
def run(host, port):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((host, port))
        s.listen()
        print(f"Proxy running on ⟩⟩ : {host}, {port}")
        while True:
            conn, addr = s.accept()
            t = threading.Thread(target=handle_client, args=(conn,))
            t.start()
    except Exception as e:
        print(f"ERROR IN run: {e}")
if __name__ == "__main__":
    run("127.0.0.1", 6700)