import socket
import threading
import sys
import os
from game import Color, Card, Game, sample_deck
from pymongo.mongo_client import MongoClient

URI = os.getenv("MONGO_URI")
mongo_client = MongoClient(URI)
users_collection = mongo_client["unodb"]["users"]

# Global variables
clients_lock = threading.Lock()

turn_waiter = threading.Condition()
game_start = threading.Condition()
user_name_to_game_id = {}
clients = []
running = True

def get_player_name(id: int) -> str:
    for name, player_id in user_name_to_game_id.items():
        if id == player_id:
            return name
    return ""

def handle_client(client_socket, client_address, game):
    global clients, users_collection
    print(f"[+] New connection from {client_address}")

    with clients_lock:
        clients.append(client_socket)

    try:
        # Receive the client's name
        client_name = client_socket.recv(1024).decode('utf-8')

        # use json to check if the client's name is in the db
        found_user = users_collection.find_one({'user_name': client_name})

        while client_name in user_name_to_game_id:
            client_socket.send("Sorry but that name is taken. Pick something else".encode('utf-8'))        
            client_name = client_socket.recv(1024).decode('utf-8')
            found_user = users_collection.find_one({'user_name': client_name})

        user_name_to_game_id[client_name] = len(clients) - 1
        
        
        client_socket.send("Enter your password:".encode('utf-8'))
        entered_password = client_socket.recv(1024).decode('utf-8')
        if found_user:
            while entered_password != found_user['password']:
                client_socket.send("password was incorrect. Retry password:".encode('utf-8'))
                entered_password = client_socket.recv(1024).decode('utf-8')
        else: 
            # send a json message to mongo to create the account
            users_collection.insert_one({"user_name" : client_name, "password" : entered_password, "games_won" : 0})

        
        game.start()
        if found_user:
            client_socket.send(f"Games won: {found_user['games_won']}\n".encode('utf-8'))
        else:
            client_socket.send(f"Games won: 0\n".encode('utf-8'))
        client_socket.send("Waiting for game to start".encode('utf-8'))
        with game_start:     
            game_start.wait_for(lambda: len(clients)==2)
            game_start.notify_all()
        while True:

            if game.checkWin() != -1:
                winner_name = get_player_name(game.checkWin())
                # update here to add 1 in the db record for the player
                if winner_name == client_name:
                    current_score = users_collection.find_one({'user_name': winner_name})['games_won']
                    users_collection.update_one({'user_name' : winner_name}, {'$set': {'games_won' : current_score+1 }})
                broadcast(f"{winner_name} has won the game. YAY\n") 
                with turn_waiter:
                    turn_waiter.notify_all()
                break

            client_socket.send(game.getGameState(user_name_to_game_id[client_name]).encode('utf-8'))

            if game.player_turn == user_name_to_game_id[client_name]:
                client_socket.send("\nIt is your turn, what card would you like to play?:\nEnter -1 to if you would like to draw instead".encode('utf-8'))
                message = client_socket.recv(1024).decode('utf-8')
                if message.lower() == 'exit':  # Check if the client sent the exit command
                    farewell_message = f"{client_name} has left the game. GAME OVER"
                    print(farewell_message)
                    broadcast(farewell_message)  # Broadcast farewell message
                    with turn_waiter:   
                        turn_waiter.notify_all()
                    break
                
                split_message = message.split()
                card_played = split_message[0]
                if not is_valid_integer(card_played) or not game.makePlay(user_name_to_game_id[client_name], int(card_played)):
                    client_socket.send("THAT WAS AN INVALID PLAY. TRY AGAIN".encode('utf-8'))

                with turn_waiter:
                    turn_waiter.notify_all()
            else:
                client_socket.send(f"\nWait for your turn".encode("utf-8"))
                with turn_waiter:
                    turn_waiter.wait_for(lambda: user_name_to_game_id[client_name] == game.player_turn)
                    turn_waiter.notify_all()

    except ConnectionResetError:
        print(f"[-] Connection reset by {client_address}")
    finally:
        with clients_lock:
            if client_socket in clients:
                clients.remove(client_socket)
        client_socket.close()
        print(f"[-] Connection from {client_address} has been closed.")
        
def is_valid_integer(n) -> bool:
    try:
        number = int(n)
        if number < -2:
            return False
        return True
    except ValueError:
        return False

# Broadcast function to send messages to all clients except the sender
# reference on None: https://www.w3schools.com/python/ref_keyword_none.asp
def broadcast(message, sender_socket=None):
    global clients
    with clients_lock:
        for client in clients:
            if client != sender_socket:
                try:
                    client.send(message.encode('utf-8'))
                except Exception as e:
                    print(f"Error broadcasting message: {e}")
                    clients.remove(client)


def shutdown_server(server):
    global running, clients
    running = False
    # ensure that only one thread can execute the block of code under this statement at a time. 
    with clients_lock:
        for client in clients:
            client.send("Server is shutting down.".encode('utf-8'))
            client.close()

    server.close()
    print("[*] Server has been shut down.")
    sys.exit()
       

def main():
    global running
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # reference: https://ianfinlayson.net/class/cpsc414/notes/03-sockets
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    server_address = ('127.0.0.1', 12345)
    server.bind(server_address)
    server.listen(5)
    print('[*] Server is listening on ', server_address)

    # Thread to listen for shutdown command
    def listen_for_shutdown_command():
        global running
        while running:
            shutdown_command = input("Enter 'q' to quit: ")
            if shutdown_command.lower() == 'q':
                shutdown_server(server)

    shutdown_thread = threading.Thread(target=listen_for_shutdown_command)
    shutdown_thread.daemon = True
    shutdown_thread.start()

    game = Game(sample_deck(), 2)


    try:

        while running:

            client_socket, addr = server.accept()
            client_handler = threading.Thread(target=handle_client, args=(client_socket, addr, game))
            client_handler.daemon = True
            client_handler.start()

            print(f"client: {clients}")
    finally:
        if running:
            shutdown_server(server)

if __name__ == "__main__":
    main()