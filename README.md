# Command Line Uno

A two-player command-line card game inspired by Uno, written in Python.

The project uses a client-server architecture implemented with TCP sockets,
supports concurrent execution via multithreading, and uses MongoDB for data storage such as usernames and game statistics.

## Features
- Two-player command-line gameplay
- Client-server communication via TCP sockets
- Multithreaded server to handle concurrent clients
- Persistent user data using MongoDB

## Project Files
- `client.py` : Client and user interaction logic
- `server.py` : Server networking, concurrency, and game coordination
- `game.py` : Game rules and logic
- `requirements.txt` : Python dependencies

MongoDB is required for this project. The server expects a `MONGO_URI` variable pointing to either:
- a local MongoDB instance, or
- a MongoDB Atlas cluster

## Running the Project
1. Install dependencies:
    ```bash
        pip install -r requirements.txt
    ```
2. Ensure MongoDB is running
3. Start the server:
    ```bash
        python server.py
    ```
4. Run two clients on separate terminals
    ```bash
        python client.py
    ```
5. Follow on-screen instructions to play the game