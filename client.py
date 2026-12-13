import socket
import threading
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes
from cryptography.fernet import Fernet
import time
import os
import re

os.system('')

YELLOW = '\033[93m'
RESET = '\033[0m'

KEY_SIZE_BYTES = 256

def colorize_sender(message):
    pattern = r"^(<[^>]+>|'[^']+'|\[SERVER\]:)"
    match = re.match(pattern, message)
    
    if match:
        sender = match.group(1)
        rest_of_message = message[len(sender):]
        return f"{YELLOW}{sender}{RESET}{rest_of_message}"
    
    return message

def receive_messages(client_socket, fernet_instance):
    while True:
        try:
            encrypted_message = client_socket.recv(4096)
            if not encrypted_message:
                print("\n[DISCONNECTED] Connection to server lost.")
                break
            
            decrypted_message = fernet_instance.decrypt(encrypted_message).decode('utf-8')
            
            colorized_message = colorize_sender(decrypted_message)
            
            print(f"\r{colorized_message}\n> ", end="")
        except Exception as e:
            if isinstance(e, ConnectionResetError):
                 print("\n[DISCONNECTED] Connection to server was forcibly closed.")
            else:
                print(f"\n[ERROR] An error occurred while receiving a message: {e}")
            break
    client_socket.close()

def send_messages(client_socket, fernet_instance):
    while True:
        try:
            message = input("> ")
            if message:
                encrypted_message = fernet_instance.encrypt(message.encode('utf-8'))
                client_socket.send(encrypted_message)
        except (EOFError, KeyboardInterrupt):
            print("\n[EXITING] You have left the chat.")
            break
        except Exception as e:
            print(f"\n[ERROR] Could not send message: {e}")
            break
    client_socket.close()


def start_client():
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    public_key = private_key.public_key()

    public_key_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    while True:
        try:
            server_ip = input("Enter Server IP: ")
            server_port = int(input("Enter Server Port: "))
            username = input("Enter your username: ")
            client.connect((server_ip, server_port))
            break
        except (ConnectionRefusedError, socket.gaierror, ValueError):
            print("[ERROR] Connection failed. Please check the IP/Port and try again.")
        except Exception as e:
            print(f"[ERROR] An unexpected error occurred: {e}")
            return 

    print(f"[*] Connected to server as '{username}'. Performing key exchange...")

    try:
        client.send(username.encode('utf-8'))
        
        ack = client.recv(1024).decode('utf-8')
        if ack != "OK_USER":
            raise Exception("Server did not acknowledge username. It might be full or running an old version.")

        client.send(public_key_pem)

        encrypted_session_key = client.recv(KEY_SIZE_BYTES)
        if len(encrypted_session_key) < KEY_SIZE_BYTES:
             raise Exception("Failed to receive the full session key. Server may have disconnected.")


        session_key = private_key.decrypt(
            encrypted_session_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        print("[*] Key exchange successful. Secure session established.")
        print("---------------------------------------------------------")
        fernet = Fernet(session_key)

        receive_thread = threading.Thread(target=receive_messages, args=(client, fernet))
        send_thread = threading.Thread(target=send_messages, args=(client, fernet))

        receive_thread.daemon = True
        send_thread.daemon = True

        receive_thread.start()
        send_thread.start()

        while send_thread.is_alive() and receive_thread.is_alive():
            send_thread.join(timeout=0.1)
            receive_thread.join(timeout=0.1)


    except Exception as e:
        print(f"[FATAL ERROR DURING SETUP] {e}")
    finally:
        print("[INFO] Closing client.")
        client.close()

if __name__ == "__main__":
    start_client()
