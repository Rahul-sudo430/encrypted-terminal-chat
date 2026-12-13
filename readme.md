# 🔐 Encrypted Terminal Chat Application

A lightweight, self-hosted, multi-client terminal chat application built in Python. Designed for developers, system administrators, and privacy-conscious users, this application operates entirely within the command-line interface (CLI) and enforces **security-by-default** using a hybrid RSA + AES encryption scheme.

---

## ✨ Features

* **Hybrid End-to-End Transport Encryption:** Combines **2048-bit RSA** (with OAEP SHA-256 padding) for secure session key exchange and **AES-128** (via Python's `Fernet` specification with HMAC-SHA256 authentication) for fast, tamper-proof message encryption.
* **Ephemeral Session Keys:** Clients generate fresh RSA key pairs in-memory upon every connection, ensuring forward secrecy without leaving key files on disk.
* **Multi-Client Concurrency:** Built on Python's `socket` and `threading` modules to handle multiple concurrent users smoothly without blocking.
* **Self-Hosted & Lightweight:** Zero external databases or heavy dependencies. Runs effortlessly on local networks, remote SSH sessions, or low-power devices like a Raspberry Pi.
* **Dynamic Port Allocation & Admin Controls:** The server automatically binds to an available high-numbered port, displays local/LAN connection details, logs real-time activity, and allows the server host to broadcast `[SERVER]` announcements.
* **Cross-Platform Terminal Highlighting:** Uses ANSI escape codes (with Windows terminal support enabled) to color-code usernames, tags, and server notices for effortless readability.

---

## 🛡️ How the Security Handshake Works

1. **Connection & Identification:** The client connects to the server via TCP/IP and sends a chosen username. The server validates the input and responds with an `OK_USER` acknowledgment.
2. **Public Key Exchange:** The client generates a 2048-bit RSA key pair in memory and transmits its PEM-encoded public key to the server.
3. **Session Key Delivery:** The server encrypts a shared `Fernet` (AES) session key using the client's RSA public key and sends the 256-byte ciphertext back to the client.
4. **Encrypted Messaging:** The client decrypts the session key using its private RSA key. All subsequent messages are encrypted and authenticated with AES before leaving the client or server.

---

## 📋 Prerequisites

* **Python:** Version 3.6 or higher
* **Operating System:** Windows, macOS, or Linux
* **External Library:** `cryptography`

---

## 🚀 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Rahul-sudo430/encrypted-terminal-chat.git
   cd encrypted-terminal-chat
   ```

2. **Install the required dependency:**
   ```bash
   pip install cryptography
   ```

---

## 💻 Usage

### 1. Start the Server
Run `server.py` on the host machine. The server will automatically detect your local IP address and select an open port.

```bash
python server.py
```

**Example Server Output:**
```text
[*] Server successfully started!
[*] To connect from another machine on the same network, use IP: 192.168.1.10 and Port: 24891
[*] To connect from this machine, use IP: 127.0.0.1 and Port: 24891
[*] Waiting for connections...
---------------------------------------------------------
Type a message and press Enter to broadcast to all clients.
```
*(Tip: Anything you type directly into the server terminal will be broadcast to all connected clients prefixed with `[SERVER]:`.)*

### 2. Connect Clients
Open a new terminal window (or use another machine on the same network) and run `client.py`:

```bash
python client.py
```

Enter the IP address, port number displayed by the server, and your desired username:
```text
Enter Server IP: 127.0.0.1
Enter Server Port: 24891
Enter your username: Alice
[*] Connected to server as 'Alice'. Performing key exchange...
[*] Key exchange successful. Secure session established.
---------------------------------------------------------
> Hello everyone!
```

---

## 📂 Project Structure

```text
├── server.py                      # Multi-threaded TCP server & key distribution hub
├── client.py                      # Terminal client with in-memory RSA generation & AES messaging
└── README.md                      # Project documentation
```

---

## 🔮 Future Scope

* Persistent user registration and salted password authentication (e.g., SQLite + `bcrypt`).
* Private one-to-one direct messaging commands (`/msg <user> <text>`).
* Support for multiple isolated chat rooms/channels.
* Encrypted chunked file transfers.

---