import socket
import threading
import random
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.fernet import Fernet
import os
import re

os.system('')

YELLOW = '\033[93m'
RESET = '\033[0m'

clients = {} 
clients_lock = threading.Lock()
SESSION_KEY = Fernet.generate_key()
fernet = Fernet(SESSION_KEY)


def colorize_output(message):
    pattern = r"(\[[^\]]+\]|'[^']+'|\[\*\])"

    def color_match(match):
        return f"{YELLOW}{match.group(1)}{RESET}"

    return re.sub(pattern, color_match, message)


def broadcast(message, sender_socket=None):

    with clients_lock:
        for client_socket in list(clients.keys()):
            if client_socket != sender_socket:
                try:
                    client_socket.send(message)
                except socket.error:
                    cleanup_msg = f"[CLEANUP] Removing disconnected client: {clients.get(client_socket, 'Unknown')}"
                    print(colorize_output(cleanup_msg))
                    client_socket.close()
                    del clients[client_socket]

def handle_client(client_socket):
 
    username = None
    try:
        username = client_socket.recv(1024).decode('utf-8')
        
        if '-----BEGIN PUBLIC KEY-----' in username:
            rejection_msg = f"[CONNECTION REJECTED] Invalid username from {client_socket.getpeername()}. Client may be outdated."
            print(colorize_output(rejection_msg))
            client_socket.close()
            return
        
        client_socket.send(b"OK_USER")

        with clients_lock:
            clients[client_socket] = username
        
        connection_msg = f"[NEW CONNECTION] {YELLOW}'{username}'{RESET} connected from {client_socket.getpeername()}."
        print(connection_msg)
        
        join_msg = f"'{username}' has joined the chat."
        broadcast(fernet.encrypt(join_msg.encode('utf-8')), client_socket)


        public_key_pem = client_socket.recv(2048)
        client_public_key = serialization.load_pem_public_key(public_key_pem)


        encrypted_session_key = client_public_key.encrypt(
            SESSION_KEY,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        client_socket.send(encrypted_session_key)


        while True:
            encrypted_message = client_socket.recv(4096)
            if not encrypted_message:
                break
            
            try:
                decrypted_message = fernet.decrypt(encrypted_message).decode('utf-8')
                server_msg_display = f"[MESSAGE] From {YELLOW}'{username}'{RESET}: {decrypted_message}"
                print(server_msg_display)
                
                message_with_sender = f"<{username}> {decrypted_message}"
                encrypted_message_with_sender = fernet.encrypt(message_with_sender.encode('utf-8'))
                broadcast(encrypted_message_with_sender, client_socket)

            except Exception as e:
                fail_msg = f"[DECRYPTION FAILED] Could not decrypt message from '{username}'. Relaying anyway."
                print(colorize_output(fail_msg))
                broadcast(encrypted_message, client_socket)

    except Exception as e:
        error_msg = f"[ERROR] An error occurred with {clients.get(client_socket, 'Unknown')}: {e}"
        print(colorize_output(error_msg))
    finally:
        with clients_lock:
            if client_socket in clients:
                username = clients[client_socket]
                del clients[client_socket]
                leave_msg = f"'{username}' has left the chat."
                closed_msg = f"[CONNECTION CLOSED] '{username}' disconnected."
                print(colorize_output(closed_msg))
                broadcast(fernet.encrypt(leave_msg.encode('utf-8')))

        client_socket.close()


def write_server_messages():

    print("---------------------------------------------------------")
    print("Type a message and press Enter to broadcast to all clients.")
    while True:
        try:
            message = input()
            if message:
                full_message = f"[SERVER]: {message}"
                encrypted_message = fernet.encrypt(full_message.encode('utf-8'))
                broadcast_info = f"Broadcasting to all clients: {full_message}"
                print(colorize_output(broadcast_info))
                broadcast(encrypted_message)
        except EOFError:
            print(colorize_output("\n[SERVER] Closing message input."))
            break
        except Exception as e:
            print(colorize_output(f"[SERVER SEND ERROR] {e}"))


def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1))
        host_ip = s.getsockname()[0]
    except Exception:
        host_ip = '127.0.0.1'
    finally:
        s.close()

    while True:
        try:
            port = random.randint(1024, 49151)
            server.bind(('0.0.0.0', port))
            break
        except OSError:
            port_msg = f"[*] Port {port} is already in use. Trying another..."
            print(colorize_output(port_msg))
            continue

    server.listen(5)
    print(colorize_output(f"[*] Server successfully started!"))
    print(colorize_output(f"[*] To connect from another machine on the same network, use IP: {host_ip} and Port: {port}"))
    print(colorize_output(f"[*] To connect from this machine, use IP: 127.0.0.1 and Port: {port}"))
    print(colorize_output(f"[*] Waiting for connections..."))

    writer_thread = threading.Thread(target=write_server_messages)
    writer_thread.daemon = True
    writer_thread.start()

    while True:
        client_socket, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(client_socket,))
        thread.daemon = True
        thread.start()

if __name__ == "__main__":
    start_server()
