import socket
import threading
import sys

# Flag to control the client's main loop
running = True
user_name = None  # Global variable to store the user's name

def client(sock):
    while True:
        try:
            message = sock.recv(1024).decode('utf-8')
            print(message)
            
            
            if message.endswith('password:') or message.endswith('else'):
                input_msg = input()
                sock.send(input_msg.encode('utf-8'))

            if message.endswith("instead"):
                print("Enter -2 to see rules")
                input_msg = input()
                while input_msg == '-2':
                    print("1. To make a valid play, you must play a card with a matching color or number to the card in the pile\n2. To play a card, type the number in front of your card when it is your turn\n3. Your turn won't end until you play or draw a card\n4. Enter exit if you would like to exit the game (beware it will also exit the other player)\n")
                    input_msg = input()
                sock.send(input_msg.encode('utf-8'))
                
            if message.endswith("YAY\n"):
                print("Disconnecting from the server...")
                sock.close()
                sys.exit("Client terminated.")
            if message.endswith("OVER"):
                print("Disconnecting from the server...")
                sock.close()
                sys.exit("Client terminated.")
        except ConnectionResetError:
            print("The connection was lost.")
            running = False  # Signal the sending thread to stop
            break
        except Exception as e:
            print("What the sheesh.")
            break


def main():
    global user_name
    host = '127.0.0.1'
    port = 12345

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client_socket.connect((host, port))
    except ConnectionRefusedError:
        sys.exit("Server is not running.")

    user_name = input("Enter your name: ")

    # Send the user's name to the server
    client_socket.send(user_name.encode('utf-8'))
    
    client_thread = threading.Thread(target=client, args=(client_socket,))
    client_thread.daemon = False
    client_thread.start()


if __name__ == "__main__":
    main()