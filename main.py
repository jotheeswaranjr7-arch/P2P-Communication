# import asyncio
# import threading
# import websockets
# import pyperclip
# import flet as ft
# from flet_core.control_event import ControlEvent
# import socket  # To get the local IP address

# # Function to get the local IP address
# def get_local_ip():
#     with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
#         s.connect(("8.8.8.8", 80))  # Connecting to an external address
#         return s.getsockname()[0]

# # Server code
# connected_clients = set()

# async def broadcast(message, sender):
#     disconnected_clients = set()
#     for client in connected_clients:
#         if client != sender:
#             try:
#                 await client.send(message)
#             except websockets.ConnectionClosed:
#                 disconnected_clients.add(client)
#     connected_clients.difference_update(disconnected_clients)

# async def handle_client(websocket, path):
#     connected_clients.add(websocket)
#     print("A new client connected.")
#     try:
#         async for message in websocket:
#             sender, _, content = message.partition(":")
#             print(f"{sender}: {content}")
#             await broadcast(message, websocket)
#     except websockets.ConnectionClosed:
#         print("A client disconnected.")
#     finally:
#         connected_clients.remove(websocket)

# def start_server():
#     async def main():
#         local_ip = get_local_ip()  # Get the local IP address
#         port = 6789
#         print(f"Server running on ws://{local_ip}:{port}")
#         async with websockets.serve(handle_client, local_ip, port):
#             await asyncio.Future()  # Run forever

#     print("Starting WebSocket server...")
#     asyncio.run(main())


# class Message:
#     def __init__(self, user_name: str, text: str, message_type: str):
#         self.user_name = user_name
#         self.text = text
#         self.message_type = message_type

# class ChatMessage(ft.Row):
#     def __init__(self, message: Message):
#         super().__init__()
#         self.vertical_alignment = ft.CrossAxisAlignment.START
#         self.controls = [
#             ft.CircleAvatar(
#                 content=ft.Text(self.get_initials(message.user_name)),
#                 color=ft.colors.WHITE,
#                 bgcolor=self.get_avatar_color(message.user_name),
#             ),
#             ft.Column(
#                 [
#                     ft.Text(message.user_name, weight="bold"),
#                     ft.Text(message.text, selectable=True),
#                 ],
#                 tight=True,
#                 spacing=5,
#             ),
#         ]

#     def get_initials(self, user_name: str):
#         return user_name[:1].capitalize() if user_name else "?"

#     def get_avatar_color(self, user_name: str):
#         colors_lookup = [
#             ft.colors.AMBER, ft.colors.BLUE, ft.colors.BROWN, ft.colors.CYAN,
#             ft.colors.GREEN, ft.colors.INDIGO, ft.colors.LIME, ft.colors.ORANGE,
#             ft.colors.PINK, ft.colors.PURPLE, ft.colors.RED, ft.colors.TEAL,
#             ft.colors.YELLOW,
#         ]
#         return colors_lookup[hash(user_name) % len(colors_lookup)]

# unm = ""
# room_id = ""
# ws_link = ""
# websocket = None

# server_flag = False

# async def listen_to_server(websocket, page):
#     global server_flag
#     if server_flag:
#                 local_ip = get_local_ip()
#                 page.pubsub.send_all(
#                 Message(
#                     user_name="System",
#                     text=f"ws://{local_ip}:6789",
#                     message_type="ip_message",
#                 )
#             )
#     while True:
#         try:
#             message = await websocket.recv()
#             sender, _, content = message.partition(":")
#             page.pubsub.send_all(
#                 Message(user_name=sender, text=content, message_type="chat_message")
#             )
#         except websockets.ConnectionClosed:
#             page.pubsub.send_all(
#                 Message(
#                     user_name="System",
#                     text="Disconnected from the server.",
#                     message_type="system_message",
#                 )
#             )
#             break

# async def send_to_server(websocket, message, page):
#     if websocket is None:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text="WebSocket is not connected.",
#                 message_type="system_message",
#             )
#         )
#         return
#     try:
#         await websocket.send(f"{unm}:{message}")
#         page.pubsub.send_all(
#             Message(
#                 user_name=unm,
#                 text=message,
#                 message_type="chat_message",
#             )
#         )
#     except websockets.ConnectionClosed:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text="Connection lost.",
#                 message_type="system_message",
#             )
#         )

# async def chat_client(page):
#     global websocket
#     uri = ws_link
#     try:
#         async with websockets.connect(uri) as ws:
#             websocket = ws
#             tasks = [asyncio.create_task(listen_to_server(websocket, page))]
#             page.pubsub.subscribe(lambda msg: on_message(msg, page))
#             await asyncio.gather(*tasks)
#     except Exception as e:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"Connection failed: {e}",
#                 message_type="system_message",
#             )
#         )
# copy_to_clipboard = None
# def on_message(message: Message, page):
#     if message.message_type == "chat_message":
#         m = ChatMessage(message)
#     elif message.message_type == "system_message":
#         m = ft.Text(message.text, italic=True, color=ft.colors.BLACK45, size=12, selectable=True)
#     elif message.message_type == "ip_message":
#         m = ft.Container(
#     content=ft.Text(
#                 message.text,
#                 italic=True,
#                 color=ft.colors.BLACK45,
#                 size=12,
#                 selectable=True,  # Makes text selectable
#             ),
#             on_click=copy_to_clipboard,  # Click event handler
#             padding=5,  # Optional: Adds some padding for easier clicking
#             border_radius=5,  # Optional: Rounded corners
#             ink=True,  # Optional: Provides a ripple effect when clicked
#         )
#     chat.controls.append(m)
#     page.update()

# def main(page: ft.Page):
#     page.title = "WebSocket Chat"
#     page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH
#     page.theme_mode = ft.ThemeMode.LIGHT
#     global copy_to_clipboard
#     def copy_to_clipboard(e: ControlEvent):
#         global server_flag
#         if server_flag:
#             local_ip = get_local_ip()
#             generated_link = f"ws://{local_ip}:6789"
#             try: page.set_clipboard(generated_link)
#             except: pass
#             try: pyperclip.copy(generated_link)
#             except: pass
#             page.snack_bar = ft.SnackBar(ft.Text("Link copied to clipboard!"))
#             page.snack_bar.open = True
#             page.update()

#     def on_server_checkbox_change(e: ControlEvent):
#         global server_flag
#         if join_server.value:
#             server_flag = True
#             local_ip = get_local_ip()
#             generated_link = f"ws://{local_ip}:6789"
#             join_pass_code.value = generated_link
#             pyperclip.copy(generated_link)
#             page.snack_bar = ft.SnackBar(ft.Text("Link copied to clipboard!"))
#             page.snack_bar.open = True
#             page.update()

#     def join_chat_click(e: ControlEvent):
#         global unm, room_id, ws_link
#         if join_user_name.value and join_room_id.value and join_pass_code.value:
#             unm = join_user_name.value
#             room_id = join_room_id.value
#             ws_link = join_pass_code.value

#             if join_server.value:
#                 threading.Thread(target=start_server, daemon=True).start()

#             page.dialog.open = False
#             page.update()

#             def start_chat_client():
#                 asyncio.run(chat_client(page))

#             threading.Thread(target=start_chat_client, daemon=True).start()

#     def send_message_click(e):
#         message = new_message.value
#         if message:
#             asyncio.run(send_to_server(websocket, message, page))
#             new_message.value = ""
#             new_message.focus()
#             page.update()

#     join_user_name = ft.TextField(label="Username", autofocus=True, on_submit=join_chat_click)
#     join_room_id = ft.TextField(label="Room ID", on_submit=join_chat_click)
#     join_pass_code = ft.TextField(label="WS Link", read_only=False, on_submit=join_chat_click)
#     join_server = ft.Checkbox(label="Run as Server", value=False, on_change=on_server_checkbox_change)

#     page.dialog = ft.AlertDialog(
#         open=True,
#         modal=True,
#         title=ft.Text("Join Chat"),
#         content=ft.Column([join_user_name, join_room_id, join_pass_code, join_server], width=300, height=220, tight=True),
#         actions=[ft.ElevatedButton(text="Join Chat", on_click=join_chat_click)],
#         actions_alignment=ft.MainAxisAlignment.END,
#     )

#     global chat
#     chat = ft.ListView(expand=True, spacing=10, auto_scroll=True)
#     new_message = ft.TextField(hint_text="Write a message...",autofocus=True,
#         shift_enter=True,
#         min_lines=1,
#         max_lines=5,
#         filled=True, expand=True, on_submit=send_message_click)
#     page.add(
#         ft.Container(content=chat, expand=True, border_radius=5,
#             padding=10, border=ft.border.all(1, ft.colors.OUTLINE)),
#         ft.Row([new_message, ft.IconButton(icon=ft.icons.SEND, on_click=send_message_click)]),
#     )

# ft.app(target=main, assets_dir="assets")

# import asyncio
# import threading
# import websockets
# import pyperclip
# import flet as ft
# from flet_core.control_event import ControlEvent
# import socket

# # Function to get the local IP address
# def get_local_ip():
#     with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
#         s.connect(("8.8.8.8", 80))
#         return s.getsockname()[0]

# # Server code
# connected_clients = {}  # username -> websocket mapping

# async def broadcast(message, sender_ws=None):
#     disconnected_clients = []
#     for username, ws in connected_clients.items():
#         if ws != sender_ws:
#             try:
#                 await ws.send(message)
#             except websockets.ConnectionClosed:
#                 disconnected_clients.append(username)
#     for username in disconnected_clients:
#         del connected_clients[username]

# async def send_to_user(message, sender, target_username):
#     if target_username in connected_clients:
#         try:
#             await connected_clients[target_username].send(f"{sender} (private): {message}")
#         except websockets.ConnectionClosed:
#             del connected_clients[target_username]

# async def handle_client(websocket, path):
#     # Expect the first message to be username
#     try:
#         init_message = await websocket.recv()
#         username, _, _ = init_message.partition(":")
#         connected_clients[username] = websocket
#         print(f"{username} connected.")
#         await broadcast(f"System:{username} has joined the chat.", websocket)

#         async for message in websocket:
#             sender, _, content = message.partition(":")
#             if content.startswith("@"):  # Personal message format: @username:message
#                 target_name, _, msg = content[1:].partition(":")
#                 await send_to_user(msg, sender, target_name)
#             else:
#                 await broadcast(f"{sender}:{content}", websocket)
#     except websockets.ConnectionClosed:
#         print(f"{username} disconnected.")
#     finally:
#         if username in connected_clients:
#             del connected_clients[username]
#             await broadcast(f"System:{username} has left the chat.", websocket)

# def start_server():
#     async def main():
#         local_ip = get_local_ip()
#         port = 6789
#         print(f"Server running on ws://{local_ip}:{port}")
#         async with websockets.serve(handle_client, local_ip, port):
#             await asyncio.Future()  # run forever

#     print("Starting WebSocket server...")
#     asyncio.run(main())

# # Flet UI
# class Message:
#     def __init__(self, user_name: str, text: str, message_type: str):
#         self.user_name = user_name
#         self.text = text
#         self.message_type = message_type

# class ChatMessage(ft.Row):
#     def __init__(self, message: Message):
#         super().__init__()
#         self.vertical_alignment = ft.CrossAxisAlignment.START
#         self.controls = [
#             ft.CircleAvatar(
#                 content=ft.Text(self.get_initials(message.user_name)),
#                 color=ft.colors.WHITE,
#                 bgcolor=self.get_avatar_color(message.user_name),
#             ),
#             ft.Column(
#                 [
#                     ft.Text(message.user_name, weight="bold"),
#                     ft.Text(message.text, selectable=True),
#                 ],
#                 tight=True,
#                 spacing=5,
#             ),
#         ]

#     def get_initials(self, user_name: str):
#         return user_name[:1].capitalize() if user_name else "?"

#     def get_avatar_color(self, user_name: str):
#         colors_lookup = [
#             ft.colors.AMBER, ft.colors.BLUE, ft.colors.BROWN, ft.colors.CYAN,
#             ft.colors.GREEN, ft.colors.INDIGO, ft.colors.LIME, ft.colors.ORANGE,
#             ft.colors.PINK, ft.colors.PURPLE, ft.colors.RED, ft.colors.TEAL,
#             ft.colors.YELLOW,
#         ]
#         return colors_lookup[hash(user_name) % len(colors_lookup)]

# unm = ""
# room_id = ""
# ws_link = ""
# websocket = None
# server_flag = False

# async def listen_to_server(websocket, page):
#     global server_flag
#     if server_flag:
#         local_ip = get_local_ip()
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"ws://{local_ip}:6789",
#                 message_type="ip_message",
#             )
#         )
#     while True:
#         try:
#             message = await websocket.recv()
#             sender, _, content = message.partition(":")
#             page.pubsub.send_all(
#                 Message(user_name=sender, text=content, message_type="chat_message")
#             )
#         except websockets.ConnectionClosed:
#             page.pubsub.send_all(
#                 Message(
#                     user_name="System",
#                     text="Disconnected from the server.",
#                     message_type="system_message",
#                 )
#             )
#             break

# async def send_to_server(websocket, message, page):
#     if websocket is None:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text="WebSocket is not connected.",
#                 message_type="system_message",
#             )
#         )
#         return
#     try:
#         await websocket.send(f"{unm}:{message}")
#         page.pubsub.send_all(
#             Message(
#                 user_name=unm,
#                 text=message,
#                 message_type="chat_message",
#             )
#         )
#     except websockets.ConnectionClosed:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text="Connection lost.",
#                 message_type="system_message",
#             )
#         )

# async def chat_client(page):
#     global websocket
#     uri = ws_link
#     try:
#         async with websockets.connect(uri) as ws:
#             websocket = ws
#             tasks = [asyncio.create_task(listen_to_server(websocket, page))]
#             page.pubsub.subscribe(lambda msg: on_message(msg, page))
#             await asyncio.gather(*tasks)
#     except Exception as e:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"Connection failed: {e}",
#                 message_type="system_message",
#             )
#         )

# copy_to_clipboard = None

# def on_message(message: Message, page):
#     if message.message_type == "chat_message":
#         m = ChatMessage(message)
#     elif message.message_type == "system_message":
#         m = ft.Text(message.text, italic=True, color=ft.colors.BLACK45, size=12, selectable=True)
#     elif message.message_type == "ip_message":
#         m = ft.Container(
#             content=ft.Text(
#                 message.text,
#                 italic=True,
#                 color=ft.colors.BLACK45,
#                 size=12,
#                 selectable=True,
#             ),
#             on_click=copy_to_clipboard,
#             padding=5,
#             border_radius=5,
#             ink=True,
#         )
#     chat.controls.append(m)
#     page.update()

# def main(page: ft.Page):
#     page.title = "WebSocket Chat"
#     page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH
#     page.theme_mode = ft.ThemeMode.LIGHT
#     global copy_to_clipboard

#     def copy_to_clipboard(e: ControlEvent):
#         global server_flag
#         if server_flag:
#             local_ip = get_local_ip()
#             generated_link = f"ws://{local_ip}:6789"
#             try: page.set_clipboard(generated_link)
#             except: pass
#             try: pyperclip.copy(generated_link)
#             except: pass
#             page.snack_bar = ft.SnackBar(ft.Text("Link copied to clipboard!"))
#             page.snack_bar.open = True
#             page.update()

#     def on_server_checkbox_change(e: ControlEvent):
#         global server_flag
#         if join_server.value:
#             server_flag = True
#             local_ip = get_local_ip()
#             generated_link = f"ws://{local_ip}:6789"
#             join_pass_code.value = generated_link
#             pyperclip.copy(generated_link)
#             page.snack_bar = ft.SnackBar(ft.Text("Link copied to clipboard!"))
#             page.snack_bar.open = True
#             page.update()

#     def join_chat_click(e: ControlEvent):
#         global unm, room_id, ws_link
#         if join_user_name.value and join_room_id.value and join_pass_code.value:
#             unm = join_user_name.value
#             room_id = join_room_id.value
#             ws_link = join_pass_code.value

#             if join_server.value:
#                 threading.Thread(target=start_server, daemon=True).start()

#             page.dialog.open = False
#             page.update()

#             def start_chat_client():
#                 asyncio.run(chat_client(page))

#             threading.Thread(target=start_chat_client, daemon=True).start()

#     def send_message_click(e):
#         message = new_message.value
#         recipient = recipient_dropdown.value
#         if message:
#             if recipient == "All":
#                 asyncio.run(send_to_server(websocket, message, page))
#             else:
#                 asyncio.run(send_to_server(websocket, f"@{recipient}:{message}", page))
#             new_message.value = ""
#             new_message.focus()
#             page.update()

#     join_user_name = ft.TextField(label="Username", autofocus=True, on_submit=join_chat_click)
#     join_room_id = ft.TextField(label="Room ID", on_submit=join_chat_click)
#     join_pass_code = ft.TextField(label="WS Link", read_only=False, on_submit=join_chat_click)
#     join_server = ft.Checkbox(label="Run as Server", value=False, on_change=on_server_checkbox_change)

#     page.dialog = ft.AlertDialog(
#         open=True,
#         modal=True,
#         title=ft.Text("Join Chat"),
#         content=ft.Column([join_user_name, join_room_id, join_pass_code, join_server], width=300, height=220, tight=True),
#         actions=[ft.ElevatedButton(text="Join Chat", on_click=join_chat_click)],
#         actions_alignment=ft.MainAxisAlignment.END,
#     )

#     global chat, recipient_dropdown
#     chat = ft.ListView(expand=True, spacing=10, auto_scroll=True)
#     recipient_dropdown = ft.Dropdown(
#         label="Send To",
#         options=[ft.dropdown.Option("All")],  # default broadcast
#         value="All",
#         width=150
#     )
#     new_message = ft.TextField(
#         hint_text="Write a message...",
#         autofocus=True,
#         shift_enter=True,
#         min_lines=1,
#         max_lines=5,
#         filled=True,
#         expand=True,
#         on_submit=send_message_click
#     )
#     page.add(
#         ft.Container(
#             content=chat,
#             expand=True,
#             border_radius=5,
#             padding=10,
#             border=ft.border.all(1, ft.colors.OUTLINE)
#         ),
#         ft.Row([recipient_dropdown, new_message, ft.IconButton(icon=ft.icons.SEND, on_click=send_message_click)]),
#     )

# ft.app(target=main, assets_dir="assets")
# import asyncio
# import threading
# import websockets
# import pyperclip
# import flet as ft
# from flet_core.control_event import ControlEvent
# import socket
# import hashlib
# import json
# import time
# from datetime import datetime
# import random
# import math

# # Blockchain Implementation
# class Block:
#     def __init__(self, index, previous_hash, timestamp, data, hash, nonce=0):
#         self.index = index
#         self.previous_hash = previous_hash
#         self.timestamp = timestamp
#         self.data = data  # This will contain chat messages
#         self.hash = hash
#         self.nonce = nonce

# class Blockchain:
#     def __init__(self):
#         self.chain = [self.create_genesis_block()]
#         self.difficulty = 2
#         self.pending_transactions = []
        
#     def create_genesis_block(self):
#         return Block(0, "0", int(time.time()), "Genesis Block", self.calculate_hash(0, "0", int(time.time()), "Genesis Block", 0))
    
#     def calculate_hash(self, index, previous_hash, timestamp, data, nonce):
#         value = str(index) + str(previous_hash) + str(timestamp) + str(data) + str(nonce)
#         return hashlib.sha256(value.encode()).hexdigest()
    
#     def mine_block(self, data):
#         previous_block = self.chain[-1]
#         index = previous_block.index + 1
#         timestamp = int(time.time())
#         previous_hash = previous_block.hash
#         nonce = 0
        
#         while True:
#             hash = self.calculate_hash(index, previous_hash, timestamp, data, nonce)
#             if hash[:self.difficulty] == "0" * self.difficulty:
#                 break
#             nonce += 1
        
#         new_block = Block(index, previous_hash, timestamp, data, hash, nonce)
#         self.chain.append(new_block)
#         return new_block
    
#     def add_message(self, username, message):
#         message_data = {
#             "username": username,
#             "message": message,
#             "timestamp": datetime.now().isoformat()
#         }
#         block = self.mine_block(message_data)
#         return block
    
#     def is_chain_valid(self):
#         for i in range(1, len(self.chain)):
#             current_block = self.chain[i]
#             previous_block = self.chain[i-1]
            
#             # Check if current block hash is correct
#             if current_block.hash != self.calculate_hash(
#                 current_block.index, 
#                 current_block.previous_hash, 
#                 current_block.timestamp, 
#                 current_block.data, 
#                 current_block.nonce
#             ):
#                 return False
            
#             # Check if previous hash matches
#             if current_block.previous_hash != previous_block.hash:
#                 return False
        
#         return True
    
#     def get_chain_data(self):
#         chain_data = []
#         for block in self.chain:
#             chain_data.append({
#                 "index": block.index,
#                 "previous_hash": block.previous_hash[:10] + "...",
#                 "hash": block.hash[:10] + "...",
#                 "timestamp": datetime.fromtimestamp(block.timestamp).strftime("%Y-%m-%d %H:%M:%S"),
#                 "data": block.data,
#                 "nonce": block.nonce
#             })
#         return chain_data

# # Network Visualization Data
# class NetworkNode:
#     def __init__(self, id, name, x, y, is_server=False):
#         self.id = id
#         self.name = name
#         self.x = x
#         self.y = y
#         self.is_server = is_server
#         self.connections = []

# class NetworkVisualization:
#     def __init__(self):
#         self.nodes = []
#         self.connections = []
#         self.next_id = 1
    
#     def add_node(self, name, is_server=False):
#         # Position nodes in a circle
#         angle = 2 * math.pi * len(self.nodes) / max(1, len(self.nodes))
#         radius = 150
#         center_x, center_y = 300, 200
        
#         x = center_x + radius * math.cos(angle)
#         y = center_y + radius * math.sin(angle)
        
#         node = NetworkNode(self.next_id, name, x, y, is_server)
#         self.nodes.append(node)
#         self.next_id += 1
#         return node
    
#     def add_connection(self, from_node, to_node):
#         if to_node not in from_node.connections:
#             from_node.connections.append(to_node)
#         if from_node not in to_node.connections:
#             to_node.connections.append(from_node)
    
#     def remove_node(self, name):
#         self.nodes = [node for node in self.nodes if node.name != name]
#         # Remove connections to this node
#         for node in self.nodes:
#             node.connections = [conn for conn in node.connections if conn.name != name]
    
#     def get_visualization_data(self):
#         nodes_data = []
#         connections_data = []
        
#         for node in self.nodes:
#             nodes_data.append({
#                 "id": node.id,
#                 "name": node.name,
#                 "x": node.x,
#                 "y": node.y,
#                 "is_server": node.is_server
#             })
            
#             for connected_node in node.connections:
#                 connections_data.append({
#                     "from": node.id,
#                     "to": connected_node.id
#                 })
        
#         return {"nodes": nodes_data, "connections": connections_data}

# # Function to get the local IP address
# def get_local_ip():
#     with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
#         s.connect(("8.8.8.8", 80))
#         return s.getsockname()[0]

# # Global instances
# blockchain = Blockchain()
# network_viz = NetworkVisualization()

# # Server code
# connected_clients = {}  # username -> websocket mapping

# async def broadcast(message, sender_ws=None):
#     disconnected_clients = []
#     for username, ws in connected_clients.items():
#         if ws != sender_ws:
#             try:
#                 await ws.send(message)
#             except websockets.ConnectionClosed:
#                 disconnected_clients.append(username)
#     for username in disconnected_clients:
#         del connected_clients[username]

# async def send_user_list():
#     user_list = ",".join(connected_clients.keys())
#     message = f"System:__userlist__:{user_list}"
#     await broadcast(message)

# async def send_to_user(message, sender, target_username):
#     if target_username in connected_clients:
#         try:
#             await connected_clients[target_username].send(f"{sender} (private): {message}")
#         except websockets.ConnectionClosed:
#             del connected_clients[target_username]

# async def handle_client(websocket, path):
#     # Expect the first message to be username
#     try:
#         init_message = await websocket.recv()
#         username, _, _ = init_message.partition(":")
#         connected_clients[username] = websocket
#         print(f"{username} connected.")
        
#         # Add to network visualization
#         network_viz.add_node(username)
#         if len(network_viz.nodes) > 1:
#             # Connect to all existing nodes (simplified mesh)
#             new_node = network_viz.nodes[-1]
#             for existing_node in network_viz.nodes[:-1]:
#                 network_viz.add_connection(new_node, existing_node)
        
#         await broadcast(f"System:{username} has joined the chat.", websocket)
#         await send_user_list()  # send updated user list

#         async for message in websocket:
#             sender, _, content = message.partition(":")
#             if content.startswith("@"):  # Personal message format: @username:message
#                 target_name, _, msg = content[1:].partition(":")
#                 await send_to_user(msg, sender, target_name)
#             else:
#                 # Add message to blockchain
#                 blockchain.add_message(sender, content)
#                 await broadcast(f"{sender}:{content}", websocket)
#     except websockets.ConnectionClosed:
#         print(f"{username} disconnected.")
#     finally:
#         if username in connected_clients:
#             del connected_clients[username]
#             # Remove from network visualization
#             network_viz.remove_node(username)
#             await broadcast(f"System:{username} has left the chat.", websocket)
#             await send_user_list()  # send updated user list

# def start_server():
#     async def main():
#         local_ip = get_local_ip()
#         port = 6789
#         print(f"Server running on ws://{local_ip}:{port}")
        
#         # Add server node to visualization
#         network_viz.add_node("Server", is_server=True)
        
#         async with websockets.serve(handle_client, local_ip, port):
#             await asyncio.Future()  # run forever

#     print("Starting WebSocket server...")
#     asyncio.run(main())

# # Flet UI
# class Message:
#     def __init__(self, user_name: str, text: str, message_type: str):
#         self.user_name = user_name
#         self.text = text
#         self.message_type = message_type

# class ChatMessage(ft.Row):
#     def __init__(self, message: Message):
#         super().__init__()
#         self.vertical_alignment = ft.CrossAxisAlignment.START
#         self.controls = [
#             ft.CircleAvatar(
#                 content=ft.Text(self.get_initials(message.user_name)),
#                 color=ft.colors.WHITE,
#                 bgcolor=self.get_avatar_color(message.user_name),
#             ),
#             ft.Column(
#                 [
#                     ft.Text(message.user_name, weight="bold"),
#                     ft.Text(message.text, selectable=True),
#                 ],
#                 tight=True,
#                 spacing=5,
#             ),
#         ]

#     def get_initials(self, user_name: str):
#         return user_name[:1].capitalize() if user_name else "?"

#     def get_avatar_color(self, user_name: str):
#         colors_lookup = [
#             ft.colors.AMBER, ft.colors.BLUE, ft.colors.BROWN, ft.colors.CYAN,
#             ft.colors.GREEN, ft.colors.INDIGO, ft.colors.LIME, ft.colors.ORANGE,
#             ft.colors.PINK, ft.colors.PURPLE, ft.colors.RED, ft.colors.TEAL,
#             ft.colors.YELLOW,
#         ]
#         return colors_lookup[hash(user_name) % len(colors_lookup)]

# unm = ""
# room_id = ""
# ws_link = ""
# websocket = None
# server_flag = False

# async def listen_to_server(websocket, page):
#     global server_flag
#     if server_flag:
#         local_ip = get_local_ip()
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"ws://{local_ip}:6789",
#                 message_type="ip_message",
#             )
#         )
#     while True:
#         try:
#             message = await websocket.recv()
#             sender, _, content = message.partition(":")
#             if content.startswith("__userlist__:"):
#                 # update dropdown
#                 users = content.split(":", 1)[1].split(",")
#                 recipient_dropdown.options = [ft.dropdown.Option("All")] + [ft.dropdown.Option(u) for u in users]
#                 if recipient_dropdown.value not in users:
#                     recipient_dropdown.value = "All"
#                 page.update()
#             else:
#                 page.pubsub.send_all(
#                     Message(user_name=sender, text=content, message_type="chat_message")
#                 )
#         except websockets.ConnectionClosed:
#             page.pubsub.send_all(
#                 Message(
#                     user_name="System",
#                     text="Disconnected from the server.",
#                     message_type="system_message",
#                 )
#             )
#             break

# async def send_to_server(websocket, message, page):
#     if websocket is None:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text="WebSocket is not connected.",
#                 message_type="system_message",
#             )
#         )
#         return
#     try:
#         await websocket.send(f"{unm}:{message}")
#         page.pubsub.send_all(
#             Message(
#                 user_name=unm,
#                 text=message,
#                 message_type="chat_message",
#             )
#         )
#     except websockets.ConnectionClosed:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text="Connection lost.",
#                 message_type="system_message",
#             )
#         )

# async def chat_client(page):
#     global websocket
#     uri = ws_link
#     try:
#         async with websockets.connect(uri) as ws:
#             websocket = ws
#             tasks = [asyncio.create_task(listen_to_server(websocket, page))]
#             page.pubsub.subscribe(lambda msg: on_message(msg, page))
#             await asyncio.gather(*tasks)
#     except Exception as e:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"Connection failed: {e}",
#                 message_type="system_message",
#             )
#         )

# copy_to_clipboard = None

# def on_message(message: Message, page):
#     if message.message_type == "chat_message":
#         m = ChatMessage(message)
#     elif message.message_type == "system_message":
#         m = ft.Text(message.text, italic=True, color=ft.colors.BLACK45, size=12, selectable=True)
#     elif message.message_type == "ip_message":
#         m = ft.Container(
#             content=ft.Text(
#                 message.text,
#                 italic=True,
#                 color=ft.colors.BLACK45,
#                 size=12,
#                 selectable=True,
#             ),
#             on_click=copy_to_clipboard,
#             padding=5,
#             border_radius=5,
#             ink=True,
#         )
#     chat.controls.append(m)
#     page.update()

# # Blockchain Tab Functions
# def update_blockchain_display(page):
#     chain_data = blockchain.get_chain_data()
#     blockchain_list.controls.clear()
    
#     for block in chain_data:
#         block_card = ft.Card(
#             content=ft.Container(
#                 content=ft.Column([
#                     ft.ListTile(
#                         leading=ft.Icon(ft.icons.BLOCK),
#                         title=ft.Text(f"Block #{block['index']}"),
#                         subtitle=ft.Text(f"Hash: {block['hash']}"),
#                     ),
#                     ft.Container(
#                         content=ft.Column([
#                             ft.Text(f"Previous Hash: {block['previous_hash']}"),
#                             ft.Text(f"Timestamp: {block['timestamp']}"),
#                             ft.Text(f"Nonce: {block['nonce']}"),
#                             ft.Text(f"Data: {json.dumps(block['data'], indent=2)}"),
#                         ], spacing=5),
#                         padding=10
#                     )
#                 ]),
#                 padding=10
#             )
#         )
#         blockchain_list.controls.append(block_card)
    
#     # Update chain validity status
#     validity_status.value = "✓ Chain is valid" if blockchain.is_chain_valid() else "✗ Chain is invalid"
#     validity_status.color = ft.colors.GREEN if blockchain.is_chain_valid() else ft.colors.RED
    
#     page.update()

# # Network Visualization Tab Functions
# def create_network_canvas():
#     return ft.Container(
#         width=600,
#         height=400,
#         bgcolor=ft.colors.BLUE_GREY_50,
#         border_radius=10,
#         content=ft.Stack([]),
#         key="network_canvas"
#     )

# def update_network_visualization(page):
#     network_data = network_viz.get_visualization_data()
#     canvas = page.controls[0].content.controls[2].content.controls[0].content  # Navigate to the canvas
    
#     # Clear existing elements
#     canvas.controls.clear()
    
#     # Draw connections
#     for connection in network_data["connections"]:
#         from_node = next((n for n in network_data["nodes"] if n["id"] == connection["from"]), None)
#         to_node = next((n for n in network_data["nodes"] if n["id"] == connection["to"]), None)
        
#         if from_node and to_node:
#             line = ft.Container(
#                 width=abs(to_node["x"] - from_node["x"]),
#                 height=2,
#                 bgcolor=ft.colors.BLUE_300,
#                 left=min(from_node["x"], to_node["x"]),
#                 top=(from_node["y"] + to_node["y"]) / 2,
#             )
#             canvas.controls.append(line)
    
#     # Draw nodes
#     for node in network_data["nodes"]:
#         node_color = ft.colors.RED if node["is_server"] else ft.colors.GREEN
#         node_circle = ft.Container(
#             width=40,
#             height=40,
#             border_radius=20,
#             bgcolor=node_color,
#             left=node["x"] - 20,
#             top=node["y"] - 20,
#             content=ft.Text(node["name"][:3], color=ft.colors.WHITE, weight="bold"),
#             alignment=ft.alignment.center,
#         )
#         canvas.controls.append(node_circle)
        
#         # Node label
#         label = ft.Text(
#             node["name"],
#             size=10,
#             left=node["x"] - 20,
#             top=node["y"] + 25,
#             width=40,
#             text_align=ft.TextAlign.CENTER
#         )
#         canvas.controls.append(label)
    
#     page.update()

# def main(page: ft.Page):
#     page.title = "P2Peek - Secure P2P Communication"
#     page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH
#     page.theme_mode = ft.ThemeMode.LIGHT
#     global copy_to_clipboard, recipient_dropdown, chat, blockchain_list, validity_status
    
#     # Tab controls
#     def change_tabs(e):
#         index = e.control.selected_index
#         content_area.content = tab_contents.controls[index]
#         page.update()
        
#         # Update specific tab content when selected
#         if index == 1:  # Blockchain tab
#             update_blockchain_display(page)
#         elif index == 2:  # Network tab
#             update_network_visualization(page)

#     # Tabs
#     tabs = ft.Tabs(
#         selected_index=0,
#         on_change=change_tabs,
#         tabs=[
#             ft.Tab(text="Chat"),
#             ft.Tab(text="Blockchain"),
#             ft.Tab(text="Network"),
#         ],
#     )

#     # Tab contents
#     # Chat Tab
#     chat_tab_content = ft.Column()
    
#     # Blockchain Tab
#     blockchain_list = ft.ListView(expand=True, spacing=10)
#     validity_status = ft.Text("", size=16, weight="bold")
    
#     blockchain_tab_content = ft.Column([
#         ft.Row([
#             validity_status,
#             ft.ElevatedButton("Refresh", on_click=lambda e: update_blockchain_display(page)),
#         ]),
#         ft.Container(
#             content=blockchain_list,
#             expand=True,
#             border_radius=5,
#             padding=10,
#             border=ft.border.all(1, ft.colors.OUTLINE)
#         )
#     ])
    
#     # Network Tab
#     network_tab_content = ft.Column([
#         ft.Text("Network Topology Visualization", size=20, weight="bold"),
#         create_network_canvas(),
#         ft.ElevatedButton("Refresh Visualization", 
#                          on_click=lambda e: update_network_visualization(page)),
#         ft.Text("Legend:", size=16, weight="bold"),
#         ft.Row([
#             ft.Container(width=20, height=20, bgcolor=ft.colors.RED, border_radius=10),
#             ft.Text("Server Node"),
#             ft.Container(width=20, height=20, bgcolor=ft.colors.GREEN, border_radius=10, margin=ft.margin.only(left=20)),
#             ft.Text("Client Node"),
#         ])
#     ])
    
#     tab_contents = ft.Column(controls=[chat_tab_content, blockchain_tab_content, network_tab_content])
#     content_area = ft.Container(content=tab_contents, expand=True)

#     def copy_to_clipboard(e: ControlEvent):
#         global server_flag
#         if server_flag:
#             local_ip = get_local_ip()
#             generated_link = f"ws://{local_ip}:6789"
#             try: page.set_clipboard(generated_link)
#             except: pass
#             try: pyperclip.copy(generated_link)
#             except: pass
#             page.snack_bar = ft.SnackBar(ft.Text("Link copied to clipboard!"))
#             page.snack_bar.open = True
#             page.update()

#     def on_server_checkbox_change(e: ControlEvent):
#         global server_flag
#         if join_server.value:
#             server_flag = True
#             local_ip = get_local_ip()
#             generated_link = f"ws://{local_ip}:6789"
#             join_pass_code.value = generated_link
#             pyperclip.copy(generated_link)
#             page.snack_bar = ft.SnackBar(ft.Text("Link copied to clipboard!"))
#             page.snack_bar.open = True
#             page.update()

#     def join_chat_click(e: ControlEvent):
#         global unm, room_id, ws_link
#         if join_user_name.value and join_room_id.value and join_pass_code.value:
#             unm = join_user_name.value
#             room_id = join_room_id.value
#             ws_link = join_pass_code.value

#             if join_server.value:
#                 threading.Thread(target=start_server, daemon=True).start()

#             page.dialog.open = False
#             page.update()

#             def start_chat_client():
#                 asyncio.run(chat_client(page))

#             threading.Thread(target=start_chat_client, daemon=True).start()

#     def send_message_click(e):
#         message = new_message.value
#         recipient = recipient_dropdown.value
#         if message:
#             if recipient == "All":
#                 asyncio.run(send_to_server(websocket, message, page))
#             else:
#                 asyncio.run(send_to_server(websocket, f"@{recipient}:{message}", page))
#             new_message.value = ""
#             new_message.focus()
#             page.update()
            
#             # Update blockchain display if we're on that tab
#             if tabs.selected_index == 1:
#                 update_blockchain_display(page)

#     # Chat UI components
#     join_user_name = ft.TextField(label="Username", autofocus=True, on_submit=join_chat_click)
#     join_room_id = ft.TextField(label="Room ID", on_submit=join_chat_click)
#     join_pass_code = ft.TextField(label="WS Link", read_only=False, on_submit=join_chat_click)
#     join_server = ft.Checkbox(label="Run as Server", value=False, on_change=on_server_checkbox_change)

#     page.dialog = ft.AlertDialog(
#         open=True,
#         modal=True,
#         title=ft.Text("Join P2Peek Chat"),
#         content=ft.Column([join_user_name, join_room_id, join_pass_code, join_server], width=300, height=220, tight=True),
#         actions=[ft.ElevatedButton(text="Join Chat", on_click=join_chat_click)],
#         actions_alignment=ft.MainAxisAlignment.END,
#     )

#     chat = ft.ListView(expand=True, spacing=10, auto_scroll=True)
#     recipient_dropdown = ft.Dropdown(
#         label="Send To",
#         options=[ft.dropdown.Option("All")],  # default broadcast
#         value="All",
#         width=150
#     )
#     new_message = ft.TextField(
#         hint_text="Write a message...",
#         autofocus=True,
#         shift_enter=True,
#         min_lines=1,
#         max_lines=5,
#         filled=True,
#         expand=True,
#         on_submit=send_message_click
#     )
    
#     # Build chat tab content
#     chat_tab_content.controls.extend([
#         ft.Container(
#             content=chat,
#             expand=True,
#             border_radius=5,
#             padding=10,
#             border=ft.border.all(1, ft.colors.OUTLINE)
#         ),
#         ft.Row([recipient_dropdown, new_message, ft.IconButton(icon=ft.icons.SEND, on_click=send_message_click)]),
#     ])

#     # Main layout
#     page.add(
#         ft.Column([
#             ft.Text("P2Peek - Secure P2P Communication", size=24, weight="bold"),
#             tabs,
#             content_area
#         ], expand=True)
#     )

# ft.app(target=main, assets_dir="assets")

# import asyncio
# import threading
# import websockets
# import pyperclip
# import flet as ft
# from flet_core.control_event import ControlEvent
# import socket
# import hashlib
# import json
# import time
# from datetime import datetime
# import random
# import math

# # Blockchain Implementation
# class Block:
#     def __init__(self, index, previous_hash, timestamp, data, hash, nonce=0):
#         self.index = index
#         self.previous_hash = previous_hash
#         self.timestamp = timestamp
#         self.data = data  # This will contain chat messages
#         self.hash = hash
#         self.nonce = nonce

# class Blockchain:
#     def __init__(self):
#         self.chain = [self.create_genesis_block()]
#         self.difficulty = 2
#         self.pending_transactions = []
        
#     def create_genesis_block(self):
#         return Block(0, "0", int(time.time()), "Genesis Block", self.calculate_hash(0, "0", int(time.time()), "Genesis Block", 0))
    
#     def calculate_hash(self, index, previous_hash, timestamp, data, nonce):
#         value = str(index) + str(previous_hash) + str(timestamp) + str(data) + str(nonce)
#         return hashlib.sha256(value.encode()).hexdigest()
    
#     def mine_block(self, data):
#         previous_block = self.chain[-1]
#         index = previous_block.index + 1
#         timestamp = int(time.time())
#         previous_hash = previous_block.hash
#         nonce = 0
        
#         while True:
#             hash = self.calculate_hash(index, previous_hash, timestamp, data, nonce)
#             if hash[:self.difficulty] == "0" * self.difficulty:
#                 break
#             nonce += 1
        
#         new_block = Block(index, previous_hash, timestamp, data, hash, nonce)
#         self.chain.append(new_block)
#         return new_block
    
#     def add_message(self, username, message):
#         message_data = {
#             "username": username,
#             "message": message,
#             "timestamp": datetime.now().isoformat()
#         }
#         block = self.mine_block(message_data)
#         return block
    
#     def is_chain_valid(self):
#         for i in range(1, len(self.chain)):
#             current_block = self.chain[i]
#             previous_block = self.chain[i-1]
            
#             # Check if current block hash is correct
#             if current_block.hash != self.calculate_hash(
#                 current_block.index, 
#                 current_block.previous_hash, 
#                 current_block.timestamp, 
#                 current_block.data, 
#                 current_block.nonce
#             ):
#                 return False
            
#             # Check if previous hash matches
#             if current_block.previous_hash != previous_block.hash:
#                 return False
        
#         return True
    
#     def get_chain_data(self):
#         chain_data = []
#         for block in self.chain:
#             chain_data.append({
#                 "index": block.index,
#                 "previous_hash": block.previous_hash[:10] + "...",
#                 "hash": block.hash[:10] + "...",
#                 "timestamp": datetime.fromtimestamp(block.timestamp).strftime("%Y-%m-%d %H:%M:%S"),
#                 "data": block.data,
#                 "nonce": block.nonce
#             })
#         return chain_data

# # Network Visualization Data
# class NetworkNode:
#     def __init__(self, id, name, x, y, is_server=False):
#         self.id = id
#         self.name = name
#         self.x = x
#         self.y = y
#         self.is_server = is_server
#         self.connections = []

# class NetworkVisualization:
#     def __init__(self):
#         self.nodes = []
#         self.connections = []
#         self.next_id = 1
    
#     def add_node(self, name, is_server=False):
#         # Position nodes in a circle
#         angle = 2 * math.pi * len(self.nodes) / max(1, len(self.nodes))
#         radius = 150
#         center_x, center_y = 300, 200
        
#         x = center_x + radius * math.cos(angle)
#         y = center_y + radius * math.sin(angle)
        
#         node = NetworkNode(self.next_id, name, x, y, is_server)
#         self.nodes.append(node)
#         self.next_id += 1
#         return node
    
#     def add_connection(self, from_node, to_node):
#         if to_node not in from_node.connections:
#             from_node.connections.append(to_node)
#         if from_node not in to_node.connections:
#             to_node.connections.append(from_node)
    
#     def remove_node(self, name):
#         self.nodes = [node for node in self.nodes if node.name != name]
#         # Remove connections to this node
#         for node in self.nodes:
#             node.connections = [conn for conn in node.connections if conn.name != name]
    
#     def get_visualization_data(self):
#         nodes_data = []
#         connections_data = []
        
#         for node in self.nodes:
#             nodes_data.append({
#                 "id": node.id,
#                 "name": node.name,
#                 "x": node.x,
#                 "y": node.y,
#                 "is_server": node.is_server
#             })
            
#             for connected_node in node.connections:
#                 connections_data.append({
#                     "from": node.id,
#                     "to": connected_node.id
#                 })
        
#         return {"nodes": nodes_data, "connections": connections_data}

# # Function to get the local IP address
# def get_local_ip():
#     with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
#         s.connect(("8.8.8.8", 80))
#         return s.getsockname()[0]

# # Global instances
# blockchain = Blockchain()
# network_viz = NetworkVisualization()

# # Server code
# connected_clients = {}  # username -> websocket mapping

# async def broadcast(message, sender_ws=None):
#     disconnected_clients = []
#     for username, ws in connected_clients.items():
#         if ws != sender_ws:
#             try:
#                 await ws.send(message)
#             except websockets.ConnectionClosed:
#                 disconnected_clients.append(username)
#     for username in disconnected_clients:
#         del connected_clients[username]

# async def send_user_list():
#     user_list = ",".join(connected_clients.keys())
#     message = f"System:__userlist__:{user_list}"
#     await broadcast(message)

# async def send_to_user(message, sender, target_username):
#     if target_username in connected_clients:
#         try:
#             await connected_clients[target_username].send(f"{sender} (private): {message}")
#         except websockets.ConnectionClosed:
#             del connected_clients[target_username]

# async def handle_client(websocket, path):
#     # Expect the first message to be username
#     try:
#         init_message = await websocket.recv()
#         username, _, _ = init_message.partition(":")
#         connected_clients[username] = websocket
#         print(f"{username} connected.")
        
#         # Add to network visualization
#         network_viz.add_node(username)
#         if len(network_viz.nodes) > 1:
#             # Connect to all existing nodes (simplified mesh)
#             new_node = network_viz.nodes[-1]
#             for existing_node in network_viz.nodes[:-1]:
#                 network_viz.add_connection(new_node, existing_node)
        
#         await broadcast(f"System:{username} has joined the chat.", websocket)
#         await send_user_list()  # send updated user list

#         async for message in websocket:
#             sender, _, content = message.partition(":")
#             if content.startswith("@"):  # Personal message format: @username:message
#                 target_name, _, msg = content[1:].partition(":")
#                 await send_to_user(msg, sender, target_name)
#             else:
#                 # Add message to blockchain
#                 blockchain.add_message(sender, content)
#                 await broadcast(f"{sender}:{content}", websocket)
#     except websockets.ConnectionClosed:
#         print(f"{username} disconnected.")
#     finally:
#         if username in connected_clients:
#             del connected_clients[username]
#             # Remove from network visualization
#             network_viz.remove_node(username)
#             await broadcast(f"System:{username} has left the chat.", websocket)
#             await send_user_list()  # send updated user list

# def start_server():
#     async def main():
#         local_ip = get_local_ip()
#         port = 6789
#         print(f"Server running on ws://{local_ip}:{port}")
        
#         # Add server node to visualization
#         network_viz.add_node("Server", is_server=True)
        
#         async with websockets.serve(handle_client, local_ip, port):
#             await asyncio.Future()  # run forever

#     print("Starting WebSocket server...")
#     asyncio.run(main())

# # Flet UI
# class Message:
#     def __init__(self, user_name: str, text: str, message_type: str):
#         self.user_name = user_name
#         self.text = text
#         self.message_type = message_type

# class ChatMessage(ft.Row):
#     def __init__(self, message: Message):
#         super().__init__()
#         self.vertical_alignment = ft.CrossAxisAlignment.START
#         self.controls = [
#             ft.CircleAvatar(
#                 content=ft.Text(self.get_initials(message.user_name)),
#                 color=ft.colors.WHITE,
#                 bgcolor=self.get_avatar_color(message.user_name),
#             ),
#             ft.Column(
#                 [
#                     ft.Text(message.user_name, weight="bold"),
#                     ft.Text(message.text, selectable=True),
#                 ],
#                 tight=True,
#                 spacing=5,
#             ),
#         ]

#     def get_initials(self, user_name: str):
#         return user_name[:1].capitalize() if user_name else "?"

#     def get_avatar_color(self, user_name: str):
#         colors_lookup = [
#             ft.colors.AMBER, ft.colors.BLUE, ft.colors.BROWN, ft.colors.CYAN,
#             ft.colors.GREEN, ft.colors.INDIGO, ft.colors.LIME, ft.colors.ORANGE,
#             ft.colors.PINK, ft.colors.PURPLE, ft.colors.RED, ft.colors.TEAL,
#             ft.colors.YELLOW,
#         ]
#         return colors_lookup[hash(user_name) % len(colors_lookup)]

# unm = ""
# room_id = ""
# ws_link = ""
# websocket = None
# server_flag = False

# async def listen_to_server(websocket, page):
#     global server_flag
#     if server_flag:
#         local_ip = get_local_ip()
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"ws://{local_ip}:6789",
#                 message_type="ip_message",
#             )
#         )
#     while True:
#         try:
#             message = await websocket.recv()
#             sender, _, content = message.partition(":")
#             if content.startswith("__userlist__:"):
#                 # update dropdown
#                 users = content.split(":", 1)[1].split(",")
#                 recipient_dropdown.options = [ft.dropdown.Option("All")] + [ft.dropdown.Option(u) for u in users]
#                 if recipient_dropdown.value not in users:
#                     recipient_dropdown.value = "All"
#                 page.update()
#             else:
#                 page.pubsub.send_all(
#                     Message(user_name=sender, text=content, message_type="chat_message")
#                 )
#         except websockets.ConnectionClosed:
#             page.pubsub.send_all(
#                 Message(
#                     user_name="System",
#                     text="Disconnected from the server.",
#                     message_type="system_message",
#                 )
#             )
#             break

# async def send_to_server(websocket, message, page):
#     if websocket is None:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text="WebSocket is not connected.",
#                 message_type="system_message",
#             )
#         )
#         return
#     try:
#         await websocket.send(f"{unm}:{message}")
#         page.pubsub.send_all(
#             Message(
#                 user_name=unm,
#                 text=message,
#                 message_type="chat_message",
#             )
#         )
#     except websockets.ConnectionClosed:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text="Connection lost.",
#                 message_type="system_message",
#             )
#         )

# async def chat_client(page):
#     global websocket
#     uri = ws_link
#     try:
#         async with websockets.connect(uri) as ws:
#             websocket = ws
#             tasks = [asyncio.create_task(listen_to_server(websocket, page))]
#             page.pubsub.subscribe(lambda msg: on_message(msg, page))
#             await asyncio.gather(*tasks)
#     except Exception as e:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"Connection failed: {e}",
#                 message_type="system_message",
#             )
#         )

# copy_to_clipboard = None

# def on_message(message: Message, page):
#     if message.message_type == "chat_message":
#         m = ChatMessage(message)
#     elif message.message_type == "system_message":
#         m = ft.Text(message.text, italic=True, color=ft.colors.BLACK45, size=12, selectable=True)
#     elif message.message_type == "ip_message":
#         m = ft.Container(
#             content=ft.Text(
#                 message.text,
#                 italic=True,
#                 color=ft.colors.BLACK45,
#                 size=12,
#                 selectable=True,
#             ),
#             on_click=copy_to_clipboard,
#             padding=5,
#             border_radius=5,
#             ink=True,
#         )
#     chat.controls.append(m)
#     page.update()

# # Blockchain Tab Functions
# def update_blockchain_display():
#     chain_data = blockchain.get_chain_data()
#     blockchain_list.controls.clear()
    
#     for block in chain_data:
#         block_card = ft.Card(
#             content=ft.Container(
#                 content=ft.Column([
#                     ft.ListTile(
#                         leading=ft.Icon(ft.icons.BLOCK),
#                         title=ft.Text(f"Block #{block['index']}"),
#                         subtitle=ft.Text(f"Hash: {block['hash']}"),
#                     ),
#                     ft.Container(
#                         content=ft.Column([
#                             ft.Text(f"Previous Hash: {block['previous_hash']}"),
#                             ft.Text(f"Timestamp: {block['timestamp']}"),
#                             ft.Text(f"Nonce: {block['nonce']}"),
#                             ft.Text(f"Data: {json.dumps(block['data'], indent=2)}"),
#                         ], spacing=5),
#                         padding=10
#                     )
#                 ]),
#                 padding=10
#             )
#         )
#         blockchain_list.controls.append(block_card)
    
#     # Update chain validity status
#     validity_status.value = "✓ Chain is valid" if blockchain.is_chain_valid() else "✗ Chain is invalid"
#     validity_status.color = ft.colors.GREEN if blockchain.is_chain_valid() else ft.colors.RED
    
#     blockchain_list.update()

# # Network Visualization Tab Functions - Fixed implementation
# class NetworkCanvas(ft.UserControl):
#     def __init__(self):
#         super().__init__()
#         self.canvas = ft.Stack(width=600, height=400)
        
#     def build(self):
#         return ft.Container(
#             width=600,
#             height=400,
#             bgcolor=ft.colors.BLUE_GREY_50,
#             border_radius=10,
#             content=self.canvas
#         )
    
#     def update_visualization(self):
#         self.canvas.controls.clear()
#         network_data = network_viz.get_visualization_data()
        
#         # Draw connections first (so they appear behind nodes)
#         for connection in network_data["connections"]:
#             from_node = next((n for n in network_data["nodes"] if n["id"] == connection["from"]), None)
#             to_node = next((n for n in network_data["nodes"] if n["id"] == connection["to"]), None)
            
#             if from_node and to_node:
#                 # Calculate line position and angle
#                 x1, y1 = from_node["x"], from_node["y"]
#                 x2, y2 = to_node["x"], to_node["y"]
                
#                 # Create a container that acts as a line
#                 line_length = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
#                 angle = math.degrees(math.atan2(y2 - y1, x2 - x1))
                
#                 line = ft.Container(
#                     width=line_length,
#                     height=2,
#                     bgcolor=ft.colors.BLUE_300,
#                     left=x1,
#                     top=y1,
#                     rotate=ft.Rotate(angle, alignment=ft.alignment.center_left),
#                 )
#                 self.canvas.controls.append(line)
        
#         # Draw nodes
#         for node in network_data["nodes"]:
#             node_color = ft.colors.RED if node["is_server"] else ft.colors.GREEN
#             node_circle = ft.Container(
#                 width=40,
#                 height=40,
#                 border_radius=20,
#                 bgcolor=node_color,
#                 left=node["x"] - 20,
#                 top=node["y"] - 20,
#                 content=ft.Text(
#                     node["name"][:3] if len(node["name"]) > 3 else node["name"],
#                     color=ft.colors.WHITE,
#                     weight="bold",
#                     size=12
#                 ),
#                 alignment=ft.alignment.center,
#             )
#             self.canvas.controls.append(node_circle)
            
#             # Node label
#             label = ft.Text(
#                 node["name"],
#                 size=10,
#                 left=node["x"] - 20,
#                 top=node["y"] + 25,
#                 width=40,
#                 text_align=ft.TextAlign.CENTER
#             )
#             self.canvas.controls.append(label)
        
#         self.update()

# def main(page: ft.Page):
#     page.title = "P2Peek - Secure P2P Communication"
#     page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH
#     page.theme_mode = ft.ThemeMode.LIGHT
    
#     # Set window size - FIXED: Use page.window.width instead of page.window_width
#     # page.window.width = 900
#     # page.window.height = 700

#     page.window_width = 900  # optional
#     page.window_height = 700  # optional
#     # page.window.min_width = 800
#     # page.window.min_height = 600
    
#     global copy_to_clipboard, recipient_dropdown, chat, blockchain_list, validity_status
    
#     # Create network canvas
#     network_canvas = NetworkCanvas()
    
#     # Tab controls
#     def change_tabs(e):
#         index = e.control.selected_index
#         content_area.content = tab_contents.controls[index]
        
#         # Update specific tab content when selected
#         if index == 1:  # Blockchain tab
#             update_blockchain_display()
#         elif index == 2:  # Network tab
#             network_canvas.update_visualization()
        
#         page.update()

#     # Tabs
#     tabs = ft.Tabs(
#         selected_index=0,
#         on_change=change_tabs,
#         tabs=[
#             ft.Tab(text="Chat"),
#             ft.Tab(text="Blockchain"),
#             ft.Tab(text="Network"),
#         ],
#     )

#     # Tab contents
#     # Chat Tab
#     chat_tab_content = ft.Column()
    
#     # Blockchain Tab
#     blockchain_list = ft.ListView(expand=True, spacing=10)
#     validity_status = ft.Text("", size=16, weight="bold")
    
#     blockchain_tab_content = ft.Column([
#         ft.Row([
#             validity_status,
#             ft.ElevatedButton("Refresh", on_click=lambda e: update_blockchain_display()),
#         ]),
#         ft.Container(
#             content=blockchain_list,
#             expand=True,
#             border_radius=5,
#             padding=10,
#             border=ft.border.all(1, ft.colors.OUTLINE)
#         )
#     ])
    
#     # Network Tab
#     network_tab_content = ft.Column([
#         ft.Text("Network Topology Visualization", size=20, weight="bold"),
#         network_canvas,
#         ft.Row([
#             ft.ElevatedButton("Refresh Visualization", 
#                              on_click=lambda e: network_canvas.update_visualization()),
#             ft.Container(width=20, height=20, bgcolor=ft.colors.RED, border_radius=10),
#             ft.Text("Server Node"),
#             ft.Container(width=20, height=20, bgcolor=ft.colors.GREEN, border_radius=10, margin=ft.margin.only(left=20)),
#             ft.Text("Client Node"),
#         ]),
#         ft.Text("Nodes are automatically added/removed when users join/leave", size=12, color=ft.colors.GREY)
#     ])
    
#     tab_contents = ft.Column(controls=[chat_tab_content, blockchain_tab_content, network_tab_content])
#     content_area = ft.Container(content=tab_contents, expand=True)

#     def copy_to_clipboard(e: ControlEvent):
#         global server_flag
#         if server_flag:
#             local_ip = get_local_ip()
#             generated_link = f"ws://{local_ip}:6789"
#             try: 
#                 page.set_clipboard(generated_link)
#             except: 
#                 pass
#             try: 
#                 pyperclip.copy(generated_link)
#             except: 
#                 pass
#             page.snack_bar = ft.SnackBar(ft.Text("Link copied to clipboard!"))
#             page.snack_bar.open = True
#             page.update()

#     def on_server_checkbox_change(e: ControlEvent):
#         global server_flag
#         if join_server.value:
#             server_flag = True
#             local_ip = get_local_ip()
#             generated_link = f"ws://{local_ip}:6789"
#             join_pass_code.value = generated_link
#             try:
#                 pyperclip.copy(generated_link)
#             except:
#                 pass
#             page.snack_bar = ft.SnackBar(ft.Text("Link copied to clipboard!"))
#             page.snack_bar.open = True
#             page.update()
#         else:
#             server_flag = False

#     def join_chat_click(e: ControlEvent):
#         global unm, room_id, ws_link
#         if join_user_name.value and join_room_id.value and join_pass_code.value:
#             unm = join_user_name.value
#             room_id = join_room_id.value
#             ws_link = join_pass_code.value

#             if join_server.value:
#                 # Add server to network visualization
#                 network_viz.add_node("Server", is_server=True)
#                 network_canvas.update_visualization()
#                 threading.Thread(target=start_server, daemon=True).start()

#             page.dialog.open = False
#             page.update()

#             def start_chat_client():
#                 asyncio.run(chat_client(page))

#             threading.Thread(target=start_chat_client, daemon=True).start()

#     def send_message_click(e):
#         message = new_message.value
#         recipient = recipient_dropdown.value
#         if message:
#             if recipient == "All":
#                 asyncio.run(send_to_server(websocket, message, page))
#             else:
#                 asyncio.run(send_to_server(websocket, f"@{recipient}:{message}", page))
#             new_message.value = ""
#             new_message.focus()
#             page.update()
            
#             # Update blockchain display if we're on that tab
#             if tabs.selected_index == 1:
#                 update_blockchain_display()

#     # Chat UI components
#     join_user_name = ft.TextField(label="Username", autofocus=True, on_submit=join_chat_click)
#     join_room_id = ft.TextField(label="Room ID", on_submit=join_chat_click)
#     join_pass_code = ft.TextField(label="WS Link", read_only=False, on_submit=join_chat_click)
#     join_server = ft.Checkbox(label="Run as Server", value=False, on_change=on_server_checkbox_change)

#     page.dialog = ft.AlertDialog(
#         open=True,
#         modal=True,
#         title=ft.Text("Join P2Peek Chat"),
#         content=ft.Column([join_user_name, join_room_id, join_pass_code, join_server], width=300, height=220, tight=True),
#         actions=[ft.ElevatedButton(text="Join Chat", on_click=join_chat_click)],
#         actions_alignment=ft.MainAxisAlignment.END,
#     )

#     chat = ft.ListView(expand=True, spacing=10, auto_scroll=True)
#     recipient_dropdown = ft.Dropdown(
#         label="Send To",
#         options=[ft.dropdown.Option("All")],  # default broadcast
#         value="All",
#         width=150
#     )
#     new_message = ft.TextField(
#         hint_text="Write a message...",
#         autofocus=True,
#         shift_enter=True,
#         min_lines=1,
#         max_lines=5,
#         filled=True,
#         expand=True,
#         on_submit=send_message_click
#     )
    
#     # Build chat tab content
#     chat_tab_content.controls.extend([
#         ft.Container(
#             content=chat,
#             expand=True,
#             border_radius=5,
#             padding=10,
#             border=ft.border.all(1, ft.colors.OUTLINE)
#         ),
#         ft.Row([recipient_dropdown, new_message, ft.IconButton(icon=ft.icons.SEND, on_click=send_message_click)]),
#     ])

#     # Main layout
#     page.add(
#         ft.Column([
#             ft.Text("P2Peek - Secure P2P Communication", size=24, weight="bold"),
#             tabs,
#             content_area
#         ], expand=True)
#     )

# ft.app(target=main, assets_dir="assets")



# import asyncio
# import threading
# import websockets
# import pyperclip
# import flet as ft
# from flet_core.control_event import ControlEvent
# import socket
# import hashlib
# import json
# import time
# from datetime import datetime
# import random
# import math

# # ==============================
# # BLOCKCHAIN IMPLEMENTATION
# # ==============================

# class Block:
#     def __init__(self, index, previous_hash, timestamp, data, hash, nonce=0):
#         self.index = index
#         self.previous_hash = previous_hash
#         self.timestamp = timestamp
#         self.data = data  # This should be a dictionary
#         self.hash = hash
#         self.nonce = nonce

# class Blockchain:
#     def __init__(self):
#         self.chain = [self.create_genesis_block()]
#         self.difficulty = 2
#         self.pending_transactions = []
        
#     def create_genesis_block(self):
#         genesis_data = {
#             "username": "System",
#             "message": "Genesis Block - P2Peek Blockchain Started",
#             "timestamp": datetime.now().isoformat()
#         }
#         return Block(0, "0", int(time.time()), genesis_data, 
#                     self.calculate_hash(0, "0", int(time.time()), genesis_data, 0))
    
#     def calculate_hash(self, index, previous_hash, timestamp, data, nonce):
#         # Ensure data is properly serialized
#         if isinstance(data, dict):
#             data_str = json.dumps(data, sort_keys=True)
#         else:
#             data_str = str(data)
#         value = str(index) + str(previous_hash) + str(timestamp) + data_str + str(nonce)
#         return hashlib.sha256(value.encode()).hexdigest()
    
#     def mine_block(self, data):
#         previous_block = self.chain[-1]
#         index = previous_block.index + 1
#         timestamp = int(time.time())
#         previous_hash = previous_block.hash
#         nonce = 0
        
#         while True:
#             hash = self.calculate_hash(index, previous_hash, timestamp, data, nonce)
#             if hash[:self.difficulty] == "0" * self.difficulty:
#                 break
#             nonce += 1
        
#         new_block = Block(index, previous_hash, timestamp, data, hash, nonce)
#         self.chain.append(new_block)
#         return new_block
    
#     def add_message(self, username, message):
#         message_data = {
#             "username": username,
#             "message": message,
#             "timestamp": datetime.now().isoformat()
#         }
#         block = self.mine_block(message_data)
#         return block
    
#     def is_chain_valid(self):
#         for i in range(1, len(self.chain)):
#             current_block = self.chain[i]
#             previous_block = self.chain[i-1]
            
#             # Recalculate current block's hash
#             current_hash = self.calculate_hash(
#                 current_block.index, 
#                 current_block.previous_hash, 
#                 current_block.timestamp, 
#                 current_block.data, 
#                 current_block.nonce
#             )
#             if current_hash != current_block.hash:
#                 return False
            
#             # Check if previous hash matches
#             if current_block.previous_hash != previous_block.hash:
#                 return False
        
#         return True
    
#     def get_chain_data(self):
#         chain_data = []
#         for block in self.chain:
#             # Handle both dictionary and string data formats
#             if isinstance(block.data, dict):
#                 data_display = block.data
#             else:
#                 # Try to parse string as JSON, fallback to raw string
#                 try:
#                     data_display = json.loads(block.data)
#                 except:
#                     data_display = {"message": str(block.data), "username": "Unknown", "timestamp": "Unknown"}
            
#             chain_data.append({
#                 "index": block.index,
#                 "previous_hash": block.previous_hash[:16] + "...",
#                 "hash": block.hash[:16] + "...",
#                 "timestamp": datetime.fromtimestamp(block.timestamp).strftime("%Y-%m-%d %H:%M:%S"),
#                 "data": data_display,
#                 "nonce": block.nonce
#             })
#         return chain_data

#     def get_chain_length(self):
#         return len(self.chain)

# # ==============================
# # NETWORK VISUALIZATION
# # ==============================

# class NetworkNode:
#     def __init__(self, id, name, x, y, is_server=False):
#         self.id = id
#         self.name = name
#         self.x = x
#         self.y = y
#         self.is_server = is_server
#         self.connections = []

# class NetworkVisualization:
#     def __init__(self):
#         self.nodes = []
#         self.connections = []
#         self.next_id = 1
    
#     def add_node(self, name, is_server=False):
#         if len(self.nodes) == 0:
#             # First node goes in center
#             x, y = 300, 200
#         else:
#             # Position nodes in a circle around center
#             angle = 2 * math.pi * len(self.nodes) / max(1, len(self.nodes))
#             radius = 150
#             center_x, center_y = 300, 200
#             x = center_x + radius * math.cos(angle)
#             y = center_y + radius * math.sin(angle)
        
#         node = NetworkNode(self.next_id, name, x, y, is_server)
#         self.nodes.append(node)
#         self.next_id += 1
#         return node
    
#     def add_connection(self, from_node, to_node):
#         if to_node not in from_node.connections:
#             from_node.connections.append(to_node)
#         if from_node not in to_node.connections:
#             to_node.connections.append(from_node)
    
#     def remove_node(self, name):
#         self.nodes = [node for node in self.nodes if node.name != name]
#         for node in self.nodes:
#             node.connections = [conn for conn in node.connections if conn.name != name]
    
#     def get_visualization_data(self):
#         nodes_data = []
#         connections_data = []
        
#         for node in self.nodes:
#             nodes_data.append({
#                 "id": node.id,
#                 "name": node.name,
#                 "x": node.x,
#                 "y": node.y,
#                 "is_server": node.is_server
#             })
            
#             for connected_node in node.connections:
#                 connections_data.append({
#                     "from": node.id,
#                     "to": connected_node.id
#                 })
        
#         return {"nodes": nodes_data, "connections": connections_data}
    
#     def get_node_count(self):
#         return len(self.nodes)
    
#     def get_connection_count(self):
#         return sum(len(node.connections) for node in self.nodes) // 2

# # ==============================
# # P2P SERVER IMPLEMENTATION
# # ==============================

# def get_local_ip():
#     try:
#         with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
#             s.connect(("8.8.8.8", 80))
#             return s.getsockname()[0]
#     except:
#         return "127.0.0.1"

# # Global instances
# blockchain = Blockchain()
# network_viz = NetworkVisualization()
# connected_clients = {}

# async def broadcast(message, sender_ws=None):
#     disconnected_clients = []
#     for username, ws in connected_clients.items():
#         if ws != sender_ws:
#             try:
#                 await ws.send(message)
#             except websockets.ConnectionClosed:
#                 disconnected_clients.append(username)
#     for username in disconnected_clients:
#         del connected_clients[username]

# async def send_user_list():
#     user_list = ",".join(connected_clients.keys())
#     message = f"System:__userlist__:{user_list}"
#     await broadcast(message)

# async def send_to_user(message, sender, target_username):
#     if target_username in connected_clients:
#         try:
#             await connected_clients[target_username].send(f"{sender} (private): {message}")
#         except websockets.ConnectionClosed:
#             del connected_clients[target_username]

# async def handle_client(websocket, path):
#     username = None
#     try:
#         init_message = await websocket.recv()
#         username, _, _ = init_message.partition(":")
#         connected_clients[username] = websocket
#         print(f"{username} connected.")
        
#         # Add to network visualization
#         network_viz.add_node(username)
#         if len(network_viz.nodes) > 1:
#             new_node = network_viz.nodes[-1]
#             for existing_node in network_viz.nodes[:-1]:
#                 network_viz.add_connection(new_node, existing_node)
        
#         await broadcast(f"System:{username} has joined the chat.", websocket)
#         await send_user_list()

#         async for message in websocket:
#             sender, _, content = message.partition(":")
#             if content.startswith("@"):
#                 target_name, _, msg = content[1:].partition(":")
#                 await send_to_user(msg, sender, target_name)
#             else:
#                 # Add message to blockchain
#                 blockchain.add_message(sender, content)
#                 await broadcast(f"{sender}:{content}", websocket)
#     except websockets.ConnectionClosed:
#         print(f"{username} disconnected." if username else "Unknown user disconnected.")
#     finally:
#         if username and username in connected_clients:
#             del connected_clients[username]
#             network_viz.remove_node(username)
#             await broadcast(f"System:{username} has left the chat.", websocket)
#             await send_user_list()

# def start_server():
#     async def main():
#         local_ip = get_local_ip()
#         port = 6789
#         print(f"Server running on ws://{local_ip}:{port}")
        
#         # Add server node to visualization
#         network_viz.add_node("Server", is_server=True)
        
#         async with websockets.serve(handle_client, local_ip, port):
#             await asyncio.Future()

#     print("Starting WebSocket server...")
#     asyncio.run(main())

# # ==============================
# # FLET UI COMPONENTS
# # ==============================

# class Message:
#     def __init__(self, user_name: str, text: str, message_type: str):
#         self.user_name = user_name
#         self.text = text
#         self.message_type = message_type

# class ChatMessage(ft.Row):
#     def __init__(self, message: Message):
#         super().__init__()
#         self.vertical_alignment = ft.CrossAxisAlignment.START
#         self.controls = [
#             ft.CircleAvatar(
#                 content=ft.Text(self.get_initials(message.user_name)),
#                 color=ft.colors.WHITE,
#                 bgcolor=self.get_avatar_color(message.user_name),
#             ),
#             ft.Column(
#                 [
#                     ft.Text(message.user_name, weight="bold"),
#                     ft.Text(message.text, selectable=True),
#                 ],
#                 tight=True,
#                 spacing=5,
#             ),
#         ]

#     def get_initials(self, user_name: str):
#         return user_name[:1].capitalize() if user_name else "?"

#     def get_avatar_color(self, user_name: str):
#         colors_lookup = [
#             ft.colors.AMBER, ft.colors.BLUE, ft.colors.BROWN, ft.colors.CYAN,
#             ft.colors.GREEN, ft.colors.INDIGO, ft.colors.LIME, ft.colors.ORANGE,
#             ft.colors.PINK, ft.colors.PURPLE, ft.colors.RED, ft.colors.TEAL,
#             ft.colors.YELLOW,
#         ]
#         return colors_lookup[hash(user_name) % len(colors_lookup)]

# class NetworkCanvas(ft.Container):
#     def __init__(self):
#         super().__init__()
#         self.width = 600
#         self.height = 400
#         self.bgcolor = ft.colors.BLUE_GREY_50
#         self.border_radius = 10
#         self.canvas = ft.Stack()
#         self.content = self.canvas
    
#     def update_visualization(self, page):
#         self.canvas.controls.clear()
#         network_data = network_viz.get_visualization_data()
        
#         # Draw connections
#         for connection in network_data["connections"]:
#             from_node = next((n for n in network_data["nodes"] if n["id"] == connection["from"]), None)
#             to_node = next((n for n in network_data["nodes"] if n["id"] == connection["to"]), None)
            
#             if from_node and to_node:
#                 # Create connection line
#                 line = ft.Container(
#                     width=abs(to_node["x"] - from_node["x"]),
#                     height=3,
#                     bgcolor=ft.colors.BLUE_400,
#                     left=min(from_node["x"], to_node["x"]),
#                     top=(from_node["y"] + to_node["y"]) / 2,
#                     border_radius=2,
#                 )
#                 self.canvas.controls.append(line)
        
#         # Draw nodes
#         for node in network_data["nodes"]:
#             node_color = ft.colors.RED_600 if node["is_server"] else ft.colors.GREEN_600
#             node_size = 50 if node["is_server"] else 40
            
#             node_circle = ft.Container(
#                 width=node_size,
#                 height=node_size,
#                 border_radius=node_size/2,
#                 bgcolor=node_color,
#                 left=node["x"] - node_size/2,
#                 top=node["y"] - node_size/2,
#                 content=ft.Text(
#                     node["name"][:3] if len(node["name"]) > 3 else node["name"],
#                     color=ft.colors.WHITE,
#                     weight="bold",
#                     size=14 if node["is_server"] else 12
#                 ),
#                 alignment=ft.alignment.center,
#                 shadow=ft.BoxShadow(blur_radius=8, color=ft.colors.BLACK54),
#             )
#             self.canvas.controls.append(node_circle)
            
#             # Node label
#             label = ft.Container(
#                 content=ft.Text(
#                     node["name"],
#                     size=11,
#                     weight="bold",
#                     color=ft.colors.BLACK87
#                 ),
#                 padding=5,
#                 bgcolor=ft.colors.WHITE,
#                 border_radius=5,
#                 left=node["x"] - 25,
#                 top=node["y"] + node_size/2 + 5,
#                 width=50,
#             )
#             self.canvas.controls.append(label)
        
#         page.update()

# # ==============================
# # MAIN APPLICATION
# # ==============================

# # Global variables
# unm = ""
# room_id = ""
# ws_link = ""
# websocket = None
# server_flag = False
# chat = None
# recipient_dropdown = None
# new_message = None
# blockchain_list = None
# validity_status = None

# async def listen_to_server(websocket, page):
#     global server_flag
#     if server_flag:
#         local_ip = get_local_ip()
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"Server started at: ws://{local_ip}:6789",
#                 message_type="system_message",
#             )
#         )
    
#     while True:
#         try:
#             message = await websocket.recv()
#             sender, _, content = message.partition(":")
            
#             if content.startswith("__userlist__:"):
#                 users = content.split(":", 1)[1].split(",")
#                 if recipient_dropdown:
#                     recipient_dropdown.options = [ft.dropdown.Option("All")] + [ft.dropdown.Option(u) for u in users if u]
#                     if recipient_dropdown.value not in [u for u in users if u]:
#                         recipient_dropdown.value = "All"
#                     page.update()
#             else:
#                 page.pubsub.send_all(
#                     Message(user_name=sender, text=content, message_type="chat_message")
#                 )
#         except websockets.ConnectionClosed:
#             page.pubsub.send_all(
#                 Message(
#                     user_name="System",
#                     text="Disconnected from the server.",
#                     message_type="system_message",
#                 )
#             )
#             break
#         except Exception as e:
#             print(f"Error in listen_to_server: {e}")
#             break

# async def send_to_server(websocket, message, page):
#     if websocket is None or websocket.closed:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text="WebSocket is not connected.",
#                 message_type="system_message",
#             )
#         )
#         return
    
#     try:
#         await websocket.send(f"{unm}:{message}")
#     except websockets.ConnectionClosed:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text="Connection lost while sending message.",
#                 message_type="system_message",
#             )
#         )
#     except Exception as e:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"Error sending message: {e}",
#                 message_type="system_message",
#             )
#         )

# async def chat_client(page):
#     global websocket
#     uri = ws_link
#     try:
#         async with websockets.connect(uri) as ws:
#             websocket = ws
#             # Send username to server
#             await websocket.send(f"{unm}:joined")
            
#             # Start listening for messages
#             await listen_to_server(websocket, page)
#     except Exception as e:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"Connection failed: {e}",
#                 message_type="system_message",
#             )
#         )

# def on_message(message: Message, page):
#     global chat
#     if not chat:
#         return
        
#     if message.message_type == "chat_message":
#         m = ChatMessage(message)
#     elif message.message_type == "system_message":
#         m = ft.Text(message.text, italic=True, color=ft.colors.BLUE_700, size=12, selectable=True)
#     elif message.message_type == "ip_message":
#         m = ft.Container(
#             content=ft.Text(
#                 message.text,
#                 italic=True,
#                 color=ft.colors.GREEN_700,
#                 size=12,
#                 selectable=True,
#             ),
#             padding=5,
#             border_radius=5,
#             bgcolor=ft.colors.GREEN_50,
#         )
#     else:
#         m = ft.Text(message.text, color=ft.colors.BLACK45, size=12, selectable=True)
    
#     chat.controls.append(m)
#     page.update()

# def update_blockchain_display(page):
#     global blockchain_list, validity_status
#     if not blockchain_list:
#         return
        
#     chain_data = blockchain.get_chain_data()
#     blockchain_list.controls.clear()
    
#     for block in chain_data:
#         # FIXED: Properly handle data format
#         data = block['data']
        
#         # Extract data safely
#         if isinstance(data, dict):
#             username = data.get('username', 'Unknown')
#             message_text = data.get('message', 'No message')
#             timestamp = data.get('timestamp', 'Unknown')
#         else:
#             # Handle case where data is a string
#             username = 'System'
#             message_text = str(data)
#             timestamp = 'Unknown'
        
#         data_text = f"User: {username}\nMessage: {message_text}\nTime: {timestamp}"
        
#         block_card = ft.Card(
#             content=ft.Container(
#                 content=ft.Column([
#                     ft.ListTile(
#                         leading=ft.Icon(ft.icons.BLOCK, color=ft.colors.BLUE),
#                         title=ft.Text(f"Block #{block['index']}", weight="bold"),
#                         subtitle=ft.Text(f"Hash: {block['hash']}"),
#                     ),
#                     ft.Divider(),
#                     ft.Container(
#                         content=ft.Column([
#                             ft.Text(f"Previous Hash: {block['previous_hash']}", size=12),
#                             ft.Text(f"Timestamp: {block['timestamp']}", size=12),
#                             ft.Text(f"Nonce: {block['nonce']}", size=12),
#                             ft.Text("Data:", weight="bold", size=12),
#                             ft.Text(data_text, size=11, selectable=True),
#                         ], spacing=8),
#                         padding=10,
#                         bgcolor=ft.colors.GREY_50,
#                         border_radius=5,
#                     )
#                 ]),
#                 padding=10,
#                 margin=5,
#             ),
#             elevation=5,
#         )
#         blockchain_list.controls.append(block_card)
    
#     # Update chain validity status
#     if validity_status:
#         validity_status.value = f"Blockchain Status: {'✓ Valid' if blockchain.is_chain_valid() else '✗ Invalid'} | Blocks: {blockchain.get_chain_length()}"
#         validity_status.color = ft.colors.GREEN if blockchain.is_chain_valid() else ft.colors.RED
    
#     page.update()

# def update_network_stats(page):
#     network_data = network_viz.get_visualization_data()
#     node_count = len(network_data["nodes"])
#     connection_count = len(network_data["connections"]) // 2
    
#     stats_text = f"Network Stats: {node_count} Nodes, {connection_count} Connections"
#     print(stats_text)

# def main(page: ft.Page):
#     # Window configuration
#     try:
#         page.window.width = 1000
#         page.window.height = 800
#         page.window.min_width = 900
#         page.window.min_height = 700
#         page.window.title = "P2Peek - Secure P2P Communication"
#     except:
#         # Fallback for older Flet versions
#         page.window_width = 1000
#         page.window_height = 800
#         page.window_min_width = 900
#         page.window_min_height = 700
    
#     page.title = "P2Peek - Secure P2P Communication"
#     page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH
#     page.theme_mode = ft.ThemeMode.LIGHT
#     page.padding = 20
    
#     # Global references
#     global chat, recipient_dropdown, new_message, blockchain_list, validity_status
    
#     # ==============================
#     # UI COMPONENTS
#     # ==============================
    
#     # Network Canvas
#     network_canvas = NetworkCanvas()
    
#     # Tab change handler
#     def change_tabs(e):
#         index = e.control.selected_index
#         content_area.content = tab_contents.controls[index]
        
#         # Update tab content when selected
#         if index == 1:  # Blockchain tab
#             update_blockchain_display(page)
#         elif index == 2:  # Network tab
#             network_canvas.update_visualization(page)
#             update_network_stats(page)
        
#         page.update()
    
#     # Tabs
#     tabs = ft.Tabs(
#         selected_index=0,
#         on_change=change_tabs,
#         tabs=[
#             ft.Tab(text="💬 Chat", icon=ft.icons.CHAT),
#             ft.Tab(text="⛓️ Blockchain", icon=ft.icons.LINK),
#             ft.Tab(text="🌐 Network", icon=ft.icons.NETWORK_CHECK),
#         ],
#     )
    
#     # Chat Tab Components
#     chat = ft.ListView(expand=True, spacing=10, auto_scroll=True, padding=10)
    
#     recipient_dropdown = ft.Dropdown(
#         label="Send To",
#         options=[ft.dropdown.Option("All")],
#         value="All",
#         width=150,
#         icon=ft.icons.PERSON
#     )
    
#     new_message = ft.TextField(
#         hint_text="Type your message here...",
#         autofocus=True,
#         shift_enter=True,
#         min_lines=1,
#         max_lines=5,
#         filled=True,
#         expand=True,
#         on_submit=lambda e: send_message_click(e, page),
#         suffix=ft.IconButton(icon=ft.icons.SEND, on_click=lambda e: send_message_click(e, page))
#     )
    
#     # Blockchain Tab Components
#     blockchain_list = ft.ListView(expand=True, spacing=10, padding=10)
#     validity_status = ft.Text("Blockchain Status: Loading...", size=16, weight="bold")
    
#     # Tab Contents
#     chat_tab_content = ft.Column([
#         ft.Container(
#             content=chat,
#             expand=True,
#             border_radius=10,
#             padding=10,
#             border=ft.border.all(2, ft.colors.BLUE_100),
#             bgcolor=ft.colors.GREY_50,
#         ),
#         ft.Row([
#             recipient_dropdown,
#             new_message,
#         ], spacing=10),
#     ])
    
#     blockchain_tab_content = ft.Column([
#         ft.Card(
#             content=ft.Container(
#                 content=ft.Column([
#                     ft.Row([
#                         validity_status,
#                         ft.ElevatedButton(
#                             "Refresh Blockchain", 
#                             icon=ft.icons.REFRESH,
#                             on_click=lambda e: update_blockchain_display(page)
#                         ),
#                     ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
#                     ft.Divider(),
#                 ]),
#                 padding=15,
#             )
#         ),
#         ft.Container(
#             content=blockchain_list,
#             expand=True,
#             border_radius=10,
#             padding=10,
#             border=ft.border.all(2, ft.colors.GREEN_100),
#         )
#     ])
    
#     network_tab_content = ft.Column([
#         ft.Card(
#             content=ft.Container(
#                 content=ft.Column([
#                     ft.Row([
#                         ft.Text("Network Topology Visualization", size=20, weight="bold"),
#                         ft.ElevatedButton(
#                             "Refresh View", 
#                             icon=ft.icons.REFRESH,
#                             on_click=lambda e: network_canvas.update_visualization(page)
#                         ),
#                     ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
#                     ft.Row([
#                         ft.Container(width=20, height=20, bgcolor=ft.colors.RED_600, border_radius=10),
#                         ft.Text("Server Node", weight="bold"),
#                         ft.Container(width=20, height=20, bgcolor=ft.colors.GREEN_600, border_radius=10, margin=ft.margin.only(left=20)),
#                         ft.Text("Client Node", weight="bold"),
#                     ]),
#                 ]),
#                 padding=15,
#             )
#         ),
#         network_canvas,
#         ft.Text("💡 Nodes and connections update automatically when users join/leave", 
#                size=12, color=ft.colors.GREY_600, italic=True),
#     ])
    
#     tab_contents = ft.Column(controls=[chat_tab_content, blockchain_tab_content, network_tab_content])
#     content_area = ft.Container(content=tab_contents, expand=True)
    
#     # ==============================
#     # EVENT HANDLERS
#     # ==============================
    
#     def copy_to_clipboard(e, page):
#         global server_flag
#         if server_flag:
#             local_ip = get_local_ip()
#             generated_link = f"ws://{local_ip}:6789"
#             try: 
#                 page.set_clipboard(generated_link)
#                 pyperclip.copy(generated_link)
#             except: 
#                 pass
#             page.snack_bar = ft.SnackBar(ft.Text("✅ Server link copied to clipboard!"))
#             page.snack_bar.open = True
#             page.update()
    
#     def on_server_checkbox_change(e):
#         global server_flag
#         server_flag = join_server.value
#         if server_flag:
#             local_ip = get_local_ip()
#             generated_link = f"ws://{local_ip}:6789"
#             join_pass_code.value = generated_link
#             try:
#                 pyperclip.copy(generated_link)
#             except:
#                 pass
#             page.snack_bar = ft.SnackBar(ft.Text("✅ Server mode activated! Link copied to clipboard."))
#             page.snack_bar.open = True
#         page.update()
    
#     def join_chat_click(e):
#         global unm, room_id, ws_link, server_flag
#         if not join_user_name.value.strip():
#             page.snack_bar = ft.SnackBar(ft.Text("❌ Please enter a username"))
#             page.snack_bar.open = True
#             page.update()
#             return
            
#         if not join_pass_code.value.strip() and not server_flag:
#             page.snack_bar = ft.SnackBar(ft.Text("❌ Please enter a WS Link or run as server"))
#             page.snack_bar.open = True
#             page.update()
#             return
        
#         unm = join_user_name.value.strip()
#         room_id = join_room_id.value.strip() if join_room_id.value.strip() else "default-room"
#         ws_link = join_pass_code.value.strip() if join_pass_code.value.strip() else f"ws://{get_local_ip()}:6789"
        
#         if server_flag:
#             # Add server to network visualization
#             network_viz.add_node("Server", is_server=True)
#             network_canvas.update_visualization(page)
#             threading.Thread(target=start_server, daemon=True).start()
#             page.pubsub.send_all(
#                 Message(
#                     user_name="System",
#                     text="🚀 Starting P2P server...",
#                     message_type="system_message",
#                 )
#             )
        
#         page.dialog.open = False
#         page.update()
        
#         def start_chat_client():
#             asyncio.run(chat_client(page))
        
#         threading.Thread(target=start_chat_client, daemon=True).start()
    
#     def send_message_click(e, page):
#         message = new_message.value.strip()
#         if not message:
#             return
            
#         recipient = recipient_dropdown.value if recipient_dropdown else "All"
        
#         if recipient == "All":
#             asyncio.run(send_to_server(websocket, message, page))
#         else:
#             asyncio.run(send_to_server(websocket, f"@{recipient}:{message}", page))
        
#         new_message.value = ""
#         new_message.focus()
#         page.update()
        
#         # Update blockchain display if we're on that tab
#         if tabs.selected_index == 1:
#             update_blockchain_display(page)
    
#     # ==============================
#     # JOIN DIALOG
#     # ==============================
    
#     join_user_name = ft.TextField(
#         label="Username", 
#         autofocus=True, 
#         on_submit=join_chat_click,
#         icon=ft.icons.PERSON
#     )
    
#     join_room_id = ft.TextField(
#         label="Room ID (Optional)", 
#         on_submit=join_chat_click,
#         value="default-room",
#         icon=ft.icons.GROUP
#     )
    
#     join_pass_code = ft.TextField(
#         label="WS Link", 
#         on_submit=join_chat_click,
#         hint_text="ws://ip:port",
#         icon=ft.icons.LINK
#     )
    
#     join_server = ft.Checkbox(
#         label="Run as Server (Host this chat room)", 
#         value=False, 
#         on_change=on_server_checkbox_change
#     )
    
#     page.dialog = ft.AlertDialog(
#         open=True,
#         modal=True,
#         title=ft.Text("🚀 Join P2Peek Chat", size=20, weight="bold"),
#         content=ft.Column([
#             join_user_name, 
#             join_room_id, 
#             join_pass_code, 
#             join_server,
#             ft.Text("💡 Running as server will host the chat room for others to join", 
#                    size=12, color=ft.colors.GREY_600)
#         ], width=350, height=250, tight=True),
#         actions=[
#             ft.TextButton(text="Cancel", on_click=lambda e: setattr(page.dialog, "open", False)),
#             ft.ElevatedButton(text="Join Chat", icon=ft.icons.LOGIN, on_click=join_chat_click)
#         ],
#         actions_alignment=ft.MainAxisAlignment.END,
#     )
    
#     # ==============================
#     # MAIN LAYOUT
#     # ==============================
    
#     # Subscribe to messages
#     page.pubsub.subscribe(lambda message: on_message(message, page))
    
#     page.add(
#         ft.Column([
#             ft.Container(
#                 content=ft.Column([
#                     ft.Row([
#                         ft.Icon(ft.icons.SECURITY, color=ft.colors.BLUE, size=30),
#                         ft.Text("P2Peek - Secure P2P Communication", size=28, weight="bold", color=ft.colors.BLUE_900),
#                     ], alignment=ft.MainAxisAlignment.CENTER),
#                     ft.Text("Blockchain-powered secure peer-to-peer messaging", 
#                            size=14, color=ft.colors.BLUE_700, text_align=ft.TextAlign.CENTER),
#                 ]),
#                 padding=20,
#                 margin=ft.margin.only(bottom=10),
#                 bgcolor=ft.colors.BLUE_50,
#                 border_radius=15,
#             ),
#             tabs,
#             content_area
#         ], expand=True)
#     )

# # ==============================
# # APPLICATION ENTRY POINT
# # ==============================

# if __name__ == "__main__":
#     print("🚀 Starting P2Peek Application...")
#     print("💡 Features: P2P Chat + Blockchain + Network Visualization")
#     print("📱 Server: WebSocket-based P2P communication")
#     print("⛓️  Blockchain: Immutable message storage")
#     print("🌐 Network: Real-time topology visualization")
#     ft.app(target=main, assets_dir="assets")
# import asyncio
# import threading
# import websockets
# import pyperclip
# import flet as ft
# from flet_core.control_event import ControlEvent
# import socket
# import hashlib
# import json
# import time
# from datetime import datetime
# import random
# import math
# import base64
# import sys

# # ==============================
# # CRYPTOGRAPHY (RSA) – optional feature
# # ==============================
# try:
#     import rsa
#     CRYPTO_AVAILABLE = True
# except ImportError:
#     CRYPTO_AVAILABLE = False
#     print("WARNING: 'rsa' library not installed. Encryption disabled. Install with: pip install rsa")

# # ==============================
# # BLOCKCHAIN IMPLEMENTATION (Enhanced)
# # ==============================

# class Block:
#     def __init__(self, index, previous_hash, timestamp, data, hash, nonce=0):
#         self.index = index
#         self.previous_hash = previous_hash
#         self.timestamp = timestamp
#         self.data = data  # This should be a dictionary (now with signature and optional encryption)
#         self.hash = hash
#         self.nonce = nonce

# class Blockchain:
#     def __init__(self):
#         self.chain = [self.create_genesis_block()]
#         self.difficulty = 2
#         self.pending_transactions = []
        
#     def create_genesis_block(self):
#         genesis_data = {
#             "type": "system",
#             "sender": "System",
#             "recipient": None,
#             "content": "Genesis Block - P2Peek Blockchain Started",
#             "signature": None,
#             "timestamp": datetime.now().isoformat()
#         }
#         return Block(0, "0", int(time.time()), genesis_data, 
#                     self.calculate_hash(0, "0", int(time.time()), genesis_data, 0))
    
#     def calculate_hash(self, index, previous_hash, timestamp, data, nonce):
#         # Ensure data is properly serialized
#         if isinstance(data, dict):
#             data_str = json.dumps(data, sort_keys=True)
#         else:
#             data_str = str(data)
#         value = str(index) + str(previous_hash) + str(timestamp) + data_str + str(nonce)
#         return hashlib.sha256(value.encode()).hexdigest()
    
#     def mine_block(self, data):
#         previous_block = self.chain[-1]
#         index = previous_block.index + 1
#         timestamp = int(time.time())
#         previous_hash = previous_block.hash
#         nonce = 0
        
#         while True:
#             hash = self.calculate_hash(index, previous_hash, timestamp, data, nonce)
#             if hash[:self.difficulty] == "0" * self.difficulty:
#                 break
#             nonce += 1
        
#         new_block = Block(index, previous_hash, timestamp, data, hash, nonce)
#         self.chain.append(new_block)
#         return new_block
    
#     def add_message(self, sender, message, msg_type="public", recipient=None, signature=None):
#         """
#         Add a message to the blockchain.
#         - For public messages: message is plaintext.
#         - For private messages: message is encrypted (ciphertext as base64) and recipient is set.
#         - signature: base64-encoded signature of the plaintext (or encrypted content? We sign plaintext).
#         """
#         message_data = {
#             "type": msg_type,
#             "sender": sender,
#             "recipient": recipient,
#             "content": message,  # For private, this is encrypted data (JSON string)
#             "signature": signature,
#             "timestamp": datetime.now().isoformat()
#         }
#         block = self.mine_block(message_data)
#         return block
    
#     def is_chain_valid(self):
#         for i in range(1, len(self.chain)):
#             current_block = self.chain[i]
#             previous_block = self.chain[i-1]
            
#             # Recalculate current block's hash
#             current_hash = self.calculate_hash(
#                 current_block.index, 
#                 current_block.previous_hash, 
#                 current_block.timestamp, 
#                 current_block.data, 
#                 current_block.nonce
#             )
#             if current_hash != current_block.hash:
#                 return False
            
#             # Check if previous hash matches
#             if current_block.previous_hash != previous_block.hash:
#                 return False
        
#         return True
    
#     def get_chain_data(self):
#         chain_data = []
#         for block in self.chain:
#             data = block.data
#             # Ensure data is dict
#             if not isinstance(data, dict):
#                 try:
#                     data = json.loads(data)
#                 except:
#                     data = {"content": str(data), "sender": "Unknown", "type": "unknown"}
            
#             # Format for display
#             content_display = data.get('content', '')
#             if data.get('type') == 'private':
#                 # Show that it's encrypted
#                 content_display = "🔒 Encrypted private message"
#             elif len(content_display) > 50:
#                 content_display = content_display[:50] + "..."
            
#             chain_data.append({
#                 "index": block.index,
#                 "previous_hash": block.previous_hash[:16] + "...",
#                 "hash": block.hash[:16] + "...",
#                 "timestamp": datetime.fromtimestamp(block.timestamp).strftime("%Y-%m-%d %H:%M:%S"),
#                 "data": {
#                     "type": data.get('type', 'unknown'),
#                     "sender": data.get('sender', 'Unknown'),
#                     "recipient": data.get('recipient', 'all'),
#                     "content": content_display,
#                     "signature": "✓" if data.get('signature') else "✗"
#                 },
#                 "nonce": block.nonce
#             })
#         return chain_data

#     def get_chain_length(self):
#         return len(self.chain)

# # ==============================
# # NETWORK VISUALIZATION (unchanged)
# # ==============================

# class NetworkNode:
#     def __init__(self, id, name, x, y, is_server=False):
#         self.id = id
#         self.name = name
#         self.x = x
#         self.y = y
#         self.is_server = is_server
#         self.connections = []

# class NetworkVisualization:
#     def __init__(self):
#         self.nodes = []
#         self.connections = []
#         self.next_id = 1
    
#     def add_node(self, name, is_server=False):
#         if len(self.nodes) == 0:
#             x, y = 300, 200
#         else:
#             angle = 2 * math.pi * len(self.nodes) / max(1, len(self.nodes))
#             radius = 150
#             center_x, center_y = 300, 200
#             x = center_x + radius * math.cos(angle)
#             y = center_y + radius * math.sin(angle)
        
#         node = NetworkNode(self.next_id, name, x, y, is_server)
#         self.nodes.append(node)
#         self.next_id += 1
#         return node
    
#     def add_connection(self, from_node, to_node):
#         if to_node not in from_node.connections:
#             from_node.connections.append(to_node)
#         if from_node not in to_node.connections:
#             to_node.connections.append(from_node)
    
#     def remove_node(self, name):
#         self.nodes = [node for node in self.nodes if node.name != name]
#         for node in self.nodes:
#             node.connections = [conn for conn in node.connections if conn.name != name]
    
#     def get_visualization_data(self):
#         nodes_data = []
#         connections_data = []
        
#         for node in self.nodes:
#             nodes_data.append({
#                 "id": node.id,
#                 "name": node.name,
#                 "x": node.x,
#                 "y": node.y,
#                 "is_server": node.is_server
#             })
            
#             for connected_node in node.connections:
#                 connections_data.append({
#                     "from": node.id,
#                     "to": connected_node.id
#                 })
        
#         return {"nodes": nodes_data, "connections": connections_data}
    
#     def get_node_count(self):
#         return len(self.nodes)
    
#     def get_connection_count(self):
#         return sum(len(node.connections) for node in self.nodes) // 2

# # ==============================
# # P2P SERVER IMPLEMENTATION (Enhanced with blockchain storage for private msgs)
# # ==============================

# def get_local_ip():
#     try:
#         with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
#             s.connect(("8.8.8.8", 80))
#             return s.getsockname()[0]
#     except:
#         return "127.0.0.1"

# # Global instances
# blockchain = Blockchain()
# network_viz = NetworkVisualization()
# connected_clients = {}          # username -> websocket
# public_keys = {}                 # username -> public key (PEM string)

# async def broadcast(message, sender_ws=None):
#     disconnected_clients = []
#     for username, ws in connected_clients.items():
#         if ws != sender_ws:
#             try:
#                 await ws.send(message)
#             except websockets.ConnectionClosed:
#                 disconnected_clients.append(username)
#     for username in disconnected_clients:
#         del connected_clients[username]

# async def send_user_list():
#     user_list = ",".join(connected_clients.keys())
#     message = f"System:__userlist__:{user_list}"
#     await broadcast(message)

# async def send_public_keys():
#     """Broadcast all known public keys to all clients."""
#     keys_data = {user: pubkey for user, pubkey in public_keys.items()}
#     message = f"System:__pubkeys__:{json.dumps(keys_data)}"
#     await broadcast(message)

# async def send_to_user(message, sender, target_username):
#     if target_username in connected_clients:
#         try:
#             await connected_clients[target_username].send(f"{sender} (private): {message}")
#         except websockets.ConnectionClosed:
#             del connected_clients[target_username]

# async def handle_client(websocket, path):
#     username = None
#     try:
#         init_message = await websocket.recv()
#         username, _, _ = init_message.partition(":")
#         connected_clients[username] = websocket
#         print(f"{username} connected.")
        
#         # Add to network visualization
#         network_viz.add_node(username)
#         if len(network_viz.nodes) > 1:
#             new_node = network_viz.nodes[-1]
#             for existing_node in network_viz.nodes[:-1]:
#                 network_viz.add_connection(new_node, existing_node)
        
#         await broadcast(f"System:{username} has joined the chat.", websocket)
#         await send_user_list()
#         await send_public_keys()   # Send current public keys to new user

#         async for message in websocket:
#             sender, _, content = message.partition(":")
#             if content.startswith("@"):
#                 # Private message
#                 target_name, _, msg = content[1:].partition(":")
#                 await send_to_user(msg, sender, target_name)
#                 # Store in blockchain (encrypted message stored as is)
#                 # msg is the encrypted content (string)
#                 # We'll add a signature field if present? Currently not.
#                 # For simplicity, we store the encrypted message as content.
#                 # In a full implementation, the client would send a JSON with encrypted content and signature.
#                 # We'll assume the client sends a JSON string as msg.
#                 blockchain.add_message(sender, msg, msg_type="private", recipient=target_name, signature=None)
#             elif content.startswith("__pubkey__:"):
#                 # Public key exchange: format: __pubkey__:username:pubkey_pem
#                 _, key_username, pubkey_pem = content.split(":", 2)
#                 public_keys[key_username] = pubkey_pem
#                 await send_public_keys()   # Broadcast updated key list
#             else:
#                 # Public message – add to blockchain
#                 blockchain.add_message(sender, content, msg_type="public", recipient=None, signature=None)
#                 await broadcast(f"{sender}:{content}", websocket)
#     except websockets.ConnectionClosed:
#         print(f"{username} disconnected." if username else "Unknown user disconnected.")
#     finally:
#         if username and username in connected_clients:
#             del connected_clients[username]
#             if username in public_keys:
#                 del public_keys[username]
#             network_viz.remove_node(username)
#             await broadcast(f"System:{username} has left the chat.", websocket)
#             await send_user_list()
#             await send_public_keys()

# def start_server():
#     async def main():
#         local_ip = get_local_ip()
#         port = 6789
#         print(f"Server running on ws://{local_ip}:{port}")
        
#         # Add server node to visualization
#         network_viz.add_node("Server", is_server=True)
        
#         async with websockets.serve(handle_client, local_ip, port):
#             await asyncio.Future()

#     print("Starting WebSocket server...")
#     asyncio.run(main())

# # ==============================
# # FLET UI COMPONENTS (Enhanced)
# # ==============================

# class Message:
#     def __init__(self, user_name: str, text: str, message_type: str, encrypted: bool = False):
#         self.user_name = user_name
#         self.text = text
#         self.message_type = message_type
#         self.encrypted = encrypted

# class ChatMessage(ft.Row):
#     def __init__(self, message: Message):
#         super().__init__()
#         self.vertical_alignment = ft.CrossAxisAlignment.START
#         # Show lock icon if encrypted
#         if message.encrypted:
#             prefix = ft.Icon(ft.icons.LOCK, color=ft.colors.GREEN, size=16)
#         else:
#             prefix = ft.Container(width=0, height=0)
#         self.controls = [
#             ft.CircleAvatar(
#                 content=ft.Text(self.get_initials(message.user_name)),
#                 color=ft.colors.WHITE,
#                 bgcolor=self.get_avatar_color(message.user_name),
#             ),
#             ft.Column(
#                 [
#                     ft.Row([prefix, ft.Text(message.user_name, weight="bold")]),
#                     ft.Text(message.text, selectable=True),
#                 ],
#                 tight=True,
#                 spacing=5,
#             ),
#         ]

#     def get_initials(self, user_name: str):
#         return user_name[:1].capitalize() if user_name else "?"

#     def get_avatar_color(self, user_name: str):
#         colors_lookup = [
#             ft.colors.AMBER, ft.colors.BLUE, ft.colors.BROWN, ft.colors.CYAN,
#             ft.colors.GREEN, ft.colors.INDIGO, ft.colors.LIME, ft.colors.ORANGE,
#             ft.colors.PINK, ft.colors.PURPLE, ft.colors.RED, ft.colors.TEAL,
#             ft.colors.YELLOW,
#         ]
#         return colors_lookup[hash(user_name) % len(colors_lookup)]

# class NetworkCanvas(ft.Container):
#     def __init__(self):
#         super().__init__()
#         self.width = 600
#         self.height = 400
#         self.bgcolor = ft.colors.BLUE_GREY_50
#         self.border_radius = 10
#         self.canvas = ft.Stack()
#         self.content = self.canvas
    
#     def update_visualization(self, page):
#         self.canvas.controls.clear()
#         network_data = network_viz.get_visualization_data()
        
#         # Draw connections
#         for connection in network_data["connections"]:
#             from_node = next((n for n in network_data["nodes"] if n["id"] == connection["from"]), None)
#             to_node = next((n for n in network_data["nodes"] if n["id"] == connection["to"]), None)
            
#             if from_node and to_node:
#                 # Simplified line (just a placeholder; better to draw actual lines)
#                 line = ft.Container(
#                     width=abs(to_node["x"] - from_node["x"]),
#                     height=3,
#                     bgcolor=ft.colors.BLUE_400,
#                     left=min(from_node["x"], to_node["x"]),
#                     top=(from_node["y"] + to_node["y"]) / 2,
#                     border_radius=2,
#                 )
#                 self.canvas.controls.append(line)
        
#         # Draw nodes
#         for node in network_data["nodes"]:
#             node_color = ft.colors.RED_600 if node["is_server"] else ft.colors.GREEN_600
#             node_size = 50 if node["is_server"] else 40
            
#             node_circle = ft.Container(
#                 width=node_size,
#                 height=node_size,
#                 border_radius=node_size/2,
#                 bgcolor=node_color,
#                 left=node["x"] - node_size/2,
#                 top=node["y"] - node_size/2,
#                 content=ft.Text(
#                     node["name"][:3] if len(node["name"]) > 3 else node["name"],
#                     color=ft.colors.WHITE,
#                     weight="bold",
#                     size=14 if node["is_server"] else 12
#                 ),
#                 alignment=ft.alignment.center,
#                 shadow=ft.BoxShadow(blur_radius=8, color=ft.colors.BLACK54),
#             )
#             self.canvas.controls.append(node_circle)
            
#             # Node label
#             label = ft.Container(
#                 content=ft.Text(
#                     node["name"],
#                     size=11,
#                     weight="bold",
#                     color=ft.colors.BLACK87
#                 ),
#                 padding=5,
#                 bgcolor=ft.colors.WHITE,
#                 border_radius=5,
#                 left=node["x"] - 25,
#                 top=node["y"] + node_size/2 + 5,
#                 width=50,
#             )
#             self.canvas.controls.append(label)
        
#         page.update()

# # ==============================
# # MAIN APPLICATION (with encryption)
# # ==============================

# # Global variables
# unm = ""
# room_id = ""
# ws_link = ""
# websocket = None
# server_flag = False
# chat = None
# recipient_dropdown = None
# new_message = None
# blockchain_list = None
# validity_status = None

# # Encryption globals
# private_key = None
# public_key = None
# public_key_pem = None
# peer_public_keys = {}   # username -> PublicKey object

# # Generate RSA keys if crypto available
# if CRYPTO_AVAILABLE:
#     (public_key, private_key) = rsa.newkeys(512)   # 512 bits for demo (use 2048 in production)
#     public_key_pem = public_key.save_pkcs1().decode('utf8')
#     print("RSA keys generated.")

# async def listen_to_server(websocket, page):
#     global server_flag, peer_public_keys
#     if server_flag:
#         local_ip = get_local_ip()
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"Server started at: ws://{local_ip}:6789",
#                 message_type="system_message",
#             )
#         )
    
#     while True:
#         try:
#             message = await websocket.recv()
#             sender, _, content = message.partition(":")
            
#             if content.startswith("__userlist__:"):
#                 users = content.split(":", 1)[1].split(",")
#                 if recipient_dropdown:
#                     recipient_dropdown.options = [ft.dropdown.Option("All")] + [ft.dropdown.Option(u) for u in users if u and u != unm]
#                     if recipient_dropdown.value not in [u for u in users if u] and recipient_dropdown.value != "All":
#                         recipient_dropdown.value = "All"
#                     page.update()
#             elif content.startswith("__pubkeys__:"):
#                 # Update public keys
#                 keys_json = content.split(":", 1)[1]
#                 keys_data = json.loads(keys_json)
#                 for username, pubkey_pem in keys_data.items():
#                     if username != unm and CRYPTO_AVAILABLE:
#                         try:
#                             peer_public_keys[username] = rsa.PublicKey.load_pkcs1(pubkey_pem.encode('utf8'))
#                         except:
#                             print(f"Failed to load public key for {username}")
#                 page.pubsub.send_all(
#                     Message(
#                         user_name="System",
#                         text=f"🔑 Public keys updated for {len(keys_data)} users",
#                         message_type="system_message",
#                     )
#                 )
#                 page.update()
#             else:
#                 # Normal chat message
#                 # Check if it's a private message (contains "(private)" in sender)
#                 is_private = "(private)" in sender
#                 actual_sender = sender.replace(" (private)", "")
                
#                 # Try to decrypt if it's a private message and crypto available
#                 if is_private and CRYPTO_AVAILABLE and actual_sender in peer_public_keys:
#                     # Attempt to decrypt content
#                     try:
#                         # The content should be a JSON string with encrypted data
#                         # Format: {"ciphertext": base64, "signature": base64?}
#                         data = json.loads(content)
#                         ciphertext_b64 = data.get('ciphertext')
#                         signature_b64 = data.get('signature')
#                         if ciphertext_b64 and signature_b64:
#                             ciphertext = base64.b64decode(ciphertext_b64)
#                             # Decrypt using private key
#                             decrypted = rsa.decrypt(ciphertext, private_key).decode('utf8')
#                             # Verify signature using sender's public key
#                             sig = base64.b64decode(signature_b64)
#                             try:
#                                 rsa.verify(decrypted.encode('utf8'), sig, peer_public_keys[actual_sender])
#                                 verified = "✓ Verified"
#                             except rsa.VerificationError:
#                                 verified = "⚠️ Invalid signature!"
#                             # Display decrypted message with verification
#                             display_text = f"{decrypted} [{verified}]"
#                             page.pubsub.send_all(
#                                 Message(
#                                     user_name=actual_sender,
#                                     text=display_text,
#                                     message_type="chat_message",
#                                     encrypted=False   # Now decrypted
#                                 )
#                             )
#                         else:
#                             # Fallback to raw
#                             page.pubsub.send_all(
#                                 Message(
#                                     user_name=actual_sender,
#                                     text=content,
#                                     message_type="chat_message",
#                                     encrypted=True
#                                 )
#                             )
#                     except Exception as e:
#                         # Decryption failed, show encrypted placeholder
#                         page.pubsub.send_all(
#                             Message(
#                                 user_name=actual_sender,
#                                 text="🔒 Encrypted message (cannot decrypt)",
#                                 message_type="chat_message",
#                                 encrypted=True
#                             )
#                         )
#                 else:
#                     # Public message or crypto not available
#                     page.pubsub.send_all(
#                         Message(
#                             user_name=sender.replace(" (private)", ""),
#                             text=content,
#                             message_type="chat_message",
#                             encrypted=False
#                         )
#                     )
#         except websockets.ConnectionClosed:
#             page.pubsub.send_all(
#                 Message(
#                     user_name="System",
#                     text="Disconnected from the server.",
#                     message_type="system_message",
#                 )
#             )
#             break
#         except Exception as e:
#             print(f"Error in listen_to_server: {e}")
#             break

# async def send_to_server(websocket, message, page):
#     global unm, peer_public_keys, private_key
#     if websocket is None or websocket.closed:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text="WebSocket is not connected.",
#                 message_type="system_message",
#             )
#         )
#         return
    
#     try:
#         # Check if it's a private message
#         if message.startswith("@"):
#             # Extract recipient and actual message
#             parts = message[1:].split(":", 1)
#             if len(parts) != 2:
#                 await websocket.send(f"{unm}:{message}")
#                 return
#             recipient, msg_content = parts
#             # If crypto available and we have recipient's public key, encrypt
#             if CRYPTO_AVAILABLE and recipient in peer_public_keys:
#                 # Encrypt msg_content with recipient's public key
#                 ciphertext = rsa.encrypt(msg_content.encode('utf8'), peer_public_keys[recipient])
#                 ciphertext_b64 = base64.b64encode(ciphertext).decode('utf8')
#                 # Sign the original message with our private key
#                 signature = rsa.sign(msg_content.encode('utf8'), private_key, 'SHA-256')
#                 signature_b64 = base64.b64encode(signature).decode('utf8')
#                 # Package as JSON
#                 payload = json.dumps({"ciphertext": ciphertext_b64, "signature": signature_b64})
#                 # Send as private message
#                 await websocket.send(f"{unm}:@{recipient}:{payload}")
#                 # Also add to local display (since server won't broadcast)
#                 page.pubsub.send_all(
#                     Message(
#                         user_name=unm,
#                         text=f"[To {recipient} (encrypted)]: {msg_content}",
#                         message_type="chat_message",
#                         encrypted=True
#                     )
#                 )
#             else:
#                 # Fallback to plaintext if crypto not available or key missing
#                 if CRYPTO_AVAILABLE and recipient not in peer_public_keys:
#                     page.pubsub.send_all(
#                         Message(
#                             user_name="System",
#                             text=f"⚠️ Public key for {recipient} not found. Sending in plaintext.",
#                             message_type="system_message",
#                         )
#                     )
#                 await websocket.send(f"{unm}:{message}")
#                 # Also show in local chat (it will come back from server? Actually private messages are not broadcast, so we need to echo locally)
#                 page.pubsub.send_all(
#                     Message(
#                         user_name=unm,
#                         text=f"[To {recipient}]: {msg_content}",
#                         message_type="chat_message",
#                         encrypted=False
#                     )
#                 )
#         else:
#             # Public message – just send
#             await websocket.send(f"{unm}:{message}")
#             # Local echo (server will broadcast back)
#             # page.pubsub.send_all(Message(user_name=unm, text=message, message_type="chat_message", encrypted=False))
#     except websockets.ConnectionClosed:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text="Connection lost while sending message.",
#                 message_type="system_message",
#             )
#         )
#     except Exception as e:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"Error sending message: {e}",
#                 message_type="system_message",
#             )
#         )

# async def chat_client(page):
#     global websocket
#     uri = ws_link
#     try:
#         async with websockets.connect(uri) as ws:
#             websocket = ws
#             # Send username to server
#             await websocket.send(f"{unm}:joined")
            
#             # Send public key if crypto available
#             if CRYPTO_AVAILABLE and public_key_pem:
#                 await websocket.send(f"{unm}:__pubkey__:{unm}:{public_key_pem}")
            
#             # Start listening for messages
#             await listen_to_server(websocket, page)
#     except Exception as e:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"Connection failed: {e}",
#                 message_type="system_message",
#             )
#         )

# def on_message(message: Message, page):
#     global chat
#     if not chat:
#         return
        
#     if message.message_type == "chat_message":
#         m = ChatMessage(message)
#     elif message.message_type == "system_message":
#         m = ft.Text(message.text, italic=True, color=ft.colors.BLUE_700, size=12, selectable=True)
#     elif message.message_type == "ip_message":
#         m = ft.Container(
#             content=ft.Text(
#                 message.text,
#                 italic=True,
#                 color=ft.colors.GREEN_700,
#                 size=12,
#                 selectable=True,
#             ),
#             padding=5,
#             border_radius=5,
#             bgcolor=ft.colors.GREEN_50,
#         )
#     else:
#         m = ft.Text(message.text, color=ft.colors.BLACK45, size=12, selectable=True)
    
#     chat.controls.append(m)
#     page.update()

# def update_blockchain_display(page):
#     global blockchain_list, validity_status
#     if not blockchain_list:
#         return
        
#     chain_data = blockchain.get_chain_data()
#     blockchain_list.controls.clear()
    
#     for block in chain_data:
#         data = block['data']
        
#         # Build data text
#         if data['type'] == 'private':
#             data_text = f"🔒 Private from {data['sender']} to {data['recipient']}\nContent: {data['content']}\nSignature: {data['signature']}"
#         elif data['type'] == 'system':
#             data_text = f"System: {data['content']}"
#         else:
#             data_text = f"Public from {data['sender']}\nMessage: {data['content']}\nSignature: {data['signature']}"
        
#         block_card = ft.Card(
#             content=ft.Container(
#                 content=ft.Column([
#                     ft.ListTile(
#                         leading=ft.Icon(ft.icons.BLOCK, color=ft.colors.BLUE),
#                         title=ft.Text(f"Block #{block['index']}", weight="bold"),
#                         subtitle=ft.Text(f"Hash: {block['hash']}"),
#                     ),
#                     ft.Divider(),
#                     ft.Container(
#                         content=ft.Column([
#                             ft.Text(f"Previous Hash: {block['previous_hash']}", size=12),
#                             ft.Text(f"Timestamp: {block['timestamp']}", size=12),
#                             ft.Text(f"Nonce: {block['nonce']}", size=12),
#                             ft.Text("Data:", weight="bold", size=12),
#                             ft.Text(data_text, size=11, selectable=True),
#                         ], spacing=8),
#                         padding=10,
#                         bgcolor=ft.colors.GREY_50,
#                         border_radius=5,
#                     )
#                 ]),
#                 padding=10,
#                 margin=5,
#             ),
#             elevation=5,
#         )
#         blockchain_list.controls.append(block_card)
    
#     # Update chain validity status
#     if validity_status:
#         validity_status.value = f"Blockchain Status: {'✓ Valid' if blockchain.is_chain_valid() else '✗ Invalid'} | Blocks: {blockchain.get_chain_length()}"
#         validity_status.color = ft.colors.GREEN if blockchain.is_chain_valid() else ft.colors.RED
    
#     page.update()

# def update_network_stats(page):
#     network_data = network_viz.get_visualization_data()
#     node_count = len(network_data["nodes"])
#     connection_count = len(network_data["connections"]) // 2
    
#     stats_text = f"Network Stats: {node_count} Nodes, {connection_count} Connections"
#     print(stats_text)

# def main(page: ft.Page):
#     # Window configuration
#     try:
#         page.window.width = 1000
#         page.window.height = 800
#         page.window.min_width = 900
#         page.window.min_height = 700
#         page.window.title = "P2Peek - Secure P2P Communication with Encryption"
#     except:
#         # Fallback for older Flet versions
#         page.window_width = 1000
#         page.window_height = 800
#         page.window_min_width = 900
#         page.window_min_height = 700
    
#     page.title = "P2Peek - Secure P2P Communication with Encryption"
#     page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH
#     page.theme_mode = ft.ThemeMode.LIGHT
#     page.padding = 20
    
#     # Global references
#     global chat, recipient_dropdown, new_message, blockchain_list, validity_status
    
#     # ==============================
#     # UI COMPONENTS
#     # ==============================
    
#     # Network Canvas
#     network_canvas = NetworkCanvas()
    
#     # Tab change handler
#     def change_tabs(e):
#         index = e.control.selected_index
#         content_area.content = tab_contents.controls[index]
        
#         # Update tab content when selected
#         if index == 1:  # Blockchain tab
#             update_blockchain_display(page)
#         elif index == 2:  # Network tab
#             network_canvas.update_visualization(page)
#             update_network_stats(page)
        
#         page.update()
    
#     # Tabs
#     tabs = ft.Tabs(
#         selected_index=0,
#         on_change=change_tabs,
#         tabs=[
#             ft.Tab(text="💬 Chat", icon=ft.icons.CHAT),
#             ft.Tab(text="⛓️ Blockchain", icon=ft.icons.LINK),
#             ft.Tab(text="🌐 Network", icon=ft.icons.NETWORK_CHECK),
#         ],
#     )
    
#     # Chat Tab Components
#     chat = ft.ListView(expand=True, spacing=10, auto_scroll=True, padding=10)
    
#     recipient_dropdown = ft.Dropdown(
#         label="Send To",
#         options=[ft.dropdown.Option("All")],
#         value="All",
#         width=150,
#         icon=ft.icons.PERSON
#     )
    
#     new_message = ft.TextField(
#         hint_text="Type your message here...",
#         autofocus=True,
#         shift_enter=True,
#         min_lines=1,
#         max_lines=5,
#         filled=True,
#         expand=True,
#         on_submit=lambda e: send_message_click(e, page),
#         suffix=ft.IconButton(icon=ft.icons.SEND, on_click=lambda e: send_message_click(e, page))
#     )
    
#     # Blockchain Tab Components
#     blockchain_list = ft.ListView(expand=True, spacing=10, padding=10)
#     validity_status = ft.Text("Blockchain Status: Loading...", size=16, weight="bold")
    
#     # Tab Contents
#     chat_tab_content = ft.Column([
#         ft.Container(
#             content=chat,
#             expand=True,
#             border_radius=10,
#             padding=10,
#             border=ft.border.all(2, ft.colors.BLUE_100),
#             bgcolor=ft.colors.GREY_50,
#         ),
#         ft.Row([
#             recipient_dropdown,
#             new_message,
#         ], spacing=10),
#     ])
    
#     blockchain_tab_content = ft.Column([
#         ft.Card(
#             content=ft.Container(
#                 content=ft.Column([
#                     ft.Row([
#                         validity_status,
#                         ft.ElevatedButton(
#                             "Refresh Blockchain", 
#                             icon=ft.icons.REFRESH,
#                             on_click=lambda e: update_blockchain_display(page)
#                         ),
#                     ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
#                     ft.Divider(),
#                 ]),
#                 padding=15,
#             )
#         ),
#         ft.Container(
#             content=blockchain_list,
#             expand=True,
#             border_radius=10,
#             padding=10,
#             border=ft.border.all(2, ft.colors.GREEN_100),
#         )
#     ])
    
#     network_tab_content = ft.Column([
#         ft.Card(
#             content=ft.Container(
#                 content=ft.Column([
#                     ft.Row([
#                         ft.Text("Network Topology Visualization", size=20, weight="bold"),
#                         ft.ElevatedButton(
#                             "Refresh View", 
#                             icon=ft.icons.REFRESH,
#                             on_click=lambda e: network_canvas.update_visualization(page)
#                         ),
#                     ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
#                     ft.Row([
#                         ft.Container(width=20, height=20, bgcolor=ft.colors.RED_600, border_radius=10),
#                         ft.Text("Server Node", weight="bold"),
#                         ft.Container(width=20, height=20, bgcolor=ft.colors.GREEN_600, border_radius=10, margin=ft.margin.only(left=20)),
#                         ft.Text("Client Node", weight="bold"),
#                     ]),
#                 ]),
#                 padding=15,
#             )
#         ),
#         network_canvas,
#         ft.Text("💡 Nodes and connections update automatically when users join/leave", 
#                size=12, color=ft.colors.GREY_600, italic=True),
#     ])
    
#     tab_contents = ft.Column(controls=[chat_tab_content, blockchain_tab_content, network_tab_content])
#     content_area = ft.Container(content=tab_contents, expand=True)
    
#     # ==============================
#     # EVENT HANDLERS
#     # ==============================
    
#     def copy_to_clipboard(e, page):
#         global server_flag
#         if server_flag:
#             local_ip = get_local_ip()
#             generated_link = f"ws://{local_ip}:6789"
#             try: 
#                 page.set_clipboard(generated_link)
#                 pyperclip.copy(generated_link)
#             except: 
#                 pass
#             page.snack_bar = ft.SnackBar(ft.Text("✅ Server link copied to clipboard!"))
#             page.snack_bar.open = True
#             page.update()
    
#     def on_server_checkbox_change(e):
#         global server_flag
#         server_flag = join_server.value
#         if server_flag:
#             local_ip = get_local_ip()
#             generated_link = f"ws://{local_ip}:6789"
#             join_pass_code.value = generated_link
#             try:
#                 pyperclip.copy(generated_link)
#             except:
#                 pass
#             page.snack_bar = ft.SnackBar(ft.Text("✅ Server mode activated! Link copied to clipboard."))
#             page.snack_bar.open = True
#         page.update()
    
#     def join_chat_click(e):
#         global unm, room_id, ws_link, server_flag
#         if not join_user_name.value.strip():
#             page.snack_bar = ft.SnackBar(ft.Text("❌ Please enter a username"))
#             page.snack_bar.open = True
#             page.update()
#             return
            
#         if not join_pass_code.value.strip() and not server_flag:
#             page.snack_bar = ft.SnackBar(ft.Text("❌ Please enter a WS Link or run as server"))
#             page.snack_bar.open = True
#             page.update()
#             return
        
#         unm = join_user_name.value.strip()
#         room_id = join_room_id.value.strip() if join_room_id.value.strip() else "default-room"
#         ws_link = join_pass_code.value.strip() if join_pass_code.value.strip() else f"ws://{get_local_ip()}:6789"
        
#         if server_flag:
#             # Add server to network visualization
#             network_viz.add_node("Server", is_server=True)
#             network_canvas.update_visualization(page)
#             threading.Thread(target=start_server, daemon=True).start()
#             page.pubsub.send_all(
#                 Message(
#                     user_name="System",
#                     text="🚀 Starting P2P server...",
#                     message_type="system_message",
#                 )
#             )
        
#         page.dialog.open = False
#         page.update()
        
#         def start_chat_client():
#             asyncio.run(chat_client(page))
        
#         threading.Thread(target=start_chat_client, daemon=True).start()
    
#     def send_message_click(e, page):
#         message = new_message.value.strip()
#         if not message:
#             return
            
#         recipient = recipient_dropdown.value if recipient_dropdown else "All"
        
#         if recipient == "All":
#             asyncio.run(send_to_server(websocket, message, page))
#         else:
#             asyncio.run(send_to_server(websocket, f"@{recipient}:{message}", page))
        
#         new_message.value = ""
#         new_message.focus()
#         page.update()
        
#         # Update blockchain display if we're on that tab
#         if tabs.selected_index == 1:
#             update_blockchain_display(page)
    
#     # ==============================
#     # JOIN DIALOG (with encryption status)
#     # ==============================
    
#     join_user_name = ft.TextField(
#         label="Username", 
#         autofocus=True, 
#         on_submit=join_chat_click,
#         icon=ft.icons.PERSON
#     )
    
#     join_room_id = ft.TextField(
#         label="Room ID (Optional)", 
#         on_submit=join_chat_click,
#         value="default-room",
#         icon=ft.icons.GROUP
#     )
    
#     join_pass_code = ft.TextField(
#         label="WS Link", 
#         on_submit=join_chat_click,
#         hint_text="ws://ip:port",
#         icon=ft.icons.LINK
#     )
    
#     join_server = ft.Checkbox(
#         label="Run as Server (Host this chat room)", 
#         value=False, 
#         on_change=on_server_checkbox_change
#     )
    
#     crypto_status = ft.Text(
#         f"🔐 Encryption: {'Available (RSA 512)' if CRYPTO_AVAILABLE else 'Not available (install rsa)'}",
#         size=12,
#         color=ft.colors.GREEN if CRYPTO_AVAILABLE else ft.colors.RED
#     )
    
#     page.dialog = ft.AlertDialog(
#         open=True,
#         modal=True,
#         title=ft.Text("🚀 Join P2Peek Chat", size=20, weight="bold"),
#         content=ft.Column([
#             join_user_name, 
#             join_room_id, 
#             join_pass_code, 
#             join_server,
#             crypto_status,
#             ft.Text("💡 Running as server will host the chat room for others to join", 
#                    size=12, color=ft.colors.GREY_600)
#         ], width=350, height=280, tight=True),
#         actions=[
#             ft.TextButton(text="Cancel", on_click=lambda e: setattr(page.dialog, "open", False)),
#             ft.ElevatedButton(text="Join Chat", icon=ft.icons.LOGIN, on_click=join_chat_click)
#         ],
#         actions_alignment=ft.MainAxisAlignment.END,
#     )
    
#     # ==============================
#     # MAIN LAYOUT
#     # ==============================
    
#     # Subscribe to messages
#     page.pubsub.subscribe(lambda message: on_message(message, page))
    
#     page.add(
#         ft.Column([
#             ft.Container(
#                 content=ft.Column([
#                     ft.Row([
#                         ft.Icon(ft.icons.SECURITY, color=ft.colors.BLUE, size=30),
#                         ft.Text("P2Peek - Secure P2P Communication", size=28, weight="bold", color=ft.colors.BLUE_900),
#                     ], alignment=ft.MainAxisAlignment.CENTER),
#                     ft.Text("Blockchain-powered secure peer-to-peer messaging with End-to-End Encryption", 
#                            size=14, color=ft.colors.BLUE_700, text_align=ft.TextAlign.CENTER),
#                 ]),
#                 padding=20,
#                 margin=ft.margin.only(bottom=10),
#                 bgcolor=ft.colors.BLUE_50,
#                 border_radius=15,
#             ),
#             tabs,
#             content_area
#         ], expand=True)
#     )

# # ==============================
# # APPLICATION ENTRY POINT
# # ==============================

# if __name__ == "__main__":
#     print("🚀 Starting P2Peek Application...")
#     print("💡 Features: P2P Chat + Blockchain + Network Visualization + End-to-End Encryption")
#     print("📱 Server: WebSocket-based P2P communication")
#     print("⛓️  Blockchain: Immutable message storage (public and encrypted private)")
#     print("🔐 Encryption: RSA 512-bit (optional, install rsa)")
#     print("🌐 Network: Real-time topology visualization")
#     ft.app(target=main, assets_dir="assets")
# import asyncio
# import threading
# import websockets
# import pyperclip
# import flet as ft
# from flet_core.control_event import ControlEvent
# import socket
# import hashlib
# import json
# import time
# from datetime import datetime
# import random
# import math
# import base64
# import sys
# import os
# from pathlib import Path

# # ==============================
# # CRYPTOGRAPHY (RSA) – optional feature
# # ==============================
# try:
#     import rsa
#     CRYPTO_AVAILABLE = True
# except ImportError:
#     CRYPTO_AVAILABLE = False
#     print("WARNING: 'rsa' library not installed. Encryption disabled. Install with: pip install rsa")

# # ==============================
# # FILE SHARING UTILITIES
# # ==============================

# def calculate_file_hash(file_path):
#     """Calculate SHA-256 hash of a file"""
#     sha256_hash = hashlib.sha256()
#     with open(file_path, "rb") as f:
#         for byte_block in iter(lambda: f.read(4096), b""):
#             sha256_hash.update(byte_block)
#     return sha256_hash.hexdigest()

# def encode_file_to_base64(file_path):
#     """Encode file to base64 string for transmission"""
#     try:
#         with open(file_path, "rb") as file:
#             file_content = file.read()
#             # Limit file size to 10MB for practical transmission
#             if len(file_content) > 10 * 1024 * 1024:
#                 raise Exception("File too large (max 10MB)")
#             return base64.b64encode(file_content).decode('utf-8')
#     except Exception as e:
#         raise Exception(f"Error encoding file: {e}")

# def decode_file_from_base64(base64_string, output_path):
#     """Decode base64 string to file"""
#     try:
#         file_content = base64.b64decode(base64_string)
#         with open(output_path, "wb") as file:
#             file.write(file_content)
#         return True
#     except Exception as e:
#         raise Exception(f"Error decoding file: {e}")

# def get_file_size_str(size_bytes):
#     """Convert bytes to human readable string"""
#     for unit in ['B', 'KB', 'MB', 'GB']:
#         if size_bytes < 1024.0:
#             return f"{size_bytes:.1f} {unit}"
#         size_bytes /= 1024.0
#     return f"{size_bytes:.1f} TB"

# # ==============================
# # BLOCKCHAIN IMPLEMENTATION (Enhanced with file support)
# # ==============================

# class Block:
#     def __init__(self, index, previous_hash, timestamp, data, hash, nonce=0):
#         self.index = index
#         self.previous_hash = previous_hash
#         self.timestamp = timestamp
#         self.data = data  # This should be a dictionary
#         self.hash = hash
#         self.nonce = nonce

# class Blockchain:
#     def __init__(self):
#         self.chain = [self.create_genesis_block()]
#         self.difficulty = 2
#         self.pending_transactions = []
        
#     def create_genesis_block(self):
#         genesis_data = {
#             "type": "system",
#             "sender": "System",
#             "recipient": None,
#             "content": "Genesis Block - P2Peek Blockchain Started",
#             "file_info": None,
#             "signature": None,
#             "timestamp": datetime.now().isoformat()
#         }
#         return Block(0, "0", int(time.time()), genesis_data, 
#                     self.calculate_hash(0, "0", int(time.time()), genesis_data, 0))
    
#     def calculate_hash(self, index, previous_hash, timestamp, data, nonce):
#         # Ensure data is properly serialized
#         if isinstance(data, dict):
#             data_str = json.dumps(data, sort_keys=True)
#         else:
#             data_str = str(data)
#         value = str(index) + str(previous_hash) + str(timestamp) + data_str + str(nonce)
#         return hashlib.sha256(value.encode()).hexdigest()
    
#     def mine_block(self, data):
#         previous_block = self.chain[-1]
#         index = previous_block.index + 1
#         timestamp = int(time.time())
#         previous_hash = previous_block.hash
#         nonce = 0
        
#         while True:
#             hash = self.calculate_hash(index, previous_hash, timestamp, data, nonce)
#             if hash[:self.difficulty] == "0" * self.difficulty:
#                 break
#             nonce += 1
        
#         new_block = Block(index, previous_hash, timestamp, data, hash, nonce)
#         self.chain.append(new_block)
#         return new_block
    
#     def add_message(self, sender, message, msg_type="public", recipient=None, signature=None, file_info=None):
#         """
#         Add a message to the blockchain.
#         - msg_type: "public", "private", "file", "system"
#         - file_info: dict with filename, filesize, filehash (if type is "file")
#         """
#         message_data = {
#             "type": msg_type,
#             "sender": sender,
#             "recipient": recipient,
#             "content": message,
#             "file_info": file_info,
#             "signature": signature,
#             "timestamp": datetime.now().isoformat()
#         }
#         block = self.mine_block(message_data)
#         return block
    
#     def is_chain_valid(self):
#         for i in range(1, len(self.chain)):
#             current_block = self.chain[i]
#             previous_block = self.chain[i-1]
            
#             # Recalculate current block's hash
#             current_hash = self.calculate_hash(
#                 current_block.index, 
#                 current_block.previous_hash, 
#                 current_block.timestamp, 
#                 current_block.data, 
#                 current_block.nonce
#             )
#             if current_hash != current_block.hash:
#                 return False
            
#             # Check if previous hash matches
#             if current_block.previous_hash != previous_block.hash:
#                 return False
        
#         return True
    
#     def get_chain_data(self):
#         chain_data = []
#         for block in self.chain:
#             data = block.data
#             # Ensure data is dict
#             if not isinstance(data, dict):
#                 try:
#                     data = json.loads(data)
#                 except:
#                     data = {"content": str(data), "sender": "Unknown", "type": "unknown"}
            
#             # Format for display
#             content_display = data.get('content', '')
#             if data.get('type') == 'private':
#                 content_display = "🔒 Encrypted private message"
#             elif data.get('type') == 'file':
#                 file_info = data.get('file_info', {})
#                 content_display = f"📁 File: {file_info.get('filename', 'Unknown')} ({file_info.get('filesize', 0)} bytes)"
#             elif len(content_display) > 50:
#                 content_display = content_display[:50] + "..."
            
#             chain_data.append({
#                 "index": block.index,
#                 "previous_hash": block.previous_hash[:16] + "...",
#                 "hash": block.hash[:16] + "...",
#                 "timestamp": datetime.fromtimestamp(block.timestamp).strftime("%Y-%m-%d %H:%M:%S"),
#                 "data": {
#                     "type": data.get('type', 'unknown'),
#                     "sender": data.get('sender', 'Unknown'),
#                     "recipient": data.get('recipient', 'all'),
#                     "content": content_display,
#                     "file_info": data.get('file_info'),
#                     "signature": "✓" if data.get('signature') else "✗"
#                 },
#                 "nonce": block.nonce
#             })
#         return chain_data

#     def get_chain_length(self):
#         return len(self.chain)

# # ==============================
# # NETWORK VISUALIZATION
# # ==============================

# class NetworkNode:
#     def __init__(self, id, name, x, y, is_server=False):
#         self.id = id
#         self.name = name
#         self.x = x
#         self.y = y
#         self.is_server = is_server
#         self.connections = []

# class NetworkVisualization:
#     def __init__(self):
#         self.nodes = []
#         self.connections = []
#         self.next_id = 1
    
#     def add_node(self, name, is_server=False):
#         if len(self.nodes) == 0:
#             x, y = 300, 200
#         else:
#             angle = 2 * math.pi * len(self.nodes) / max(1, len(self.nodes))
#             radius = 150
#             center_x, center_y = 300, 200
#             x = center_x + radius * math.cos(angle)
#             y = center_y + radius * math.sin(angle)
        
#         node = NetworkNode(self.next_id, name, x, y, is_server)
#         self.nodes.append(node)
#         self.next_id += 1
#         return node
    
#     def add_connection(self, from_node, to_node):
#         if to_node not in from_node.connections:
#             from_node.connections.append(to_node)
#         if from_node not in to_node.connections:
#             to_node.connections.append(from_node)
    
#     def remove_node(self, name):
#         self.nodes = [node for node in self.nodes if node.name != name]
#         for node in self.nodes:
#             node.connections = [conn for conn in node.connections if conn.name != name]
    
#     def get_visualization_data(self):
#         nodes_data = []
#         connections_data = []
        
#         for node in self.nodes:
#             nodes_data.append({
#                 "id": node.id,
#                 "name": node.name,
#                 "x": node.x,
#                 "y": node.y,
#                 "is_server": node.is_server
#             })
            
#             for connected_node in node.connections:
#                 connections_data.append({
#                     "from": node.id,
#                     "to": connected_node.id
#                 })
        
#         return {"nodes": nodes_data, "connections": connections_data}
    
#     def get_node_count(self):
#         return len(self.nodes)
    
#     def get_connection_count(self):
#         return sum(len(node.connections) for node in self.nodes) // 2

# # ==============================
# # P2P SERVER IMPLEMENTATION (Enhanced with file sharing)
# # ==============================

# def get_local_ip():
#     try:
#         with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
#             s.connect(("8.8.8.8", 80))
#             return s.getsockname()[0]
#     except:
#         return "127.0.0.1"

# # Global instances
# blockchain = Blockchain()
# network_viz = NetworkVisualization()
# connected_clients = {}          # username -> websocket
# public_keys = {}                 # username -> public key (PEM string)

# async def broadcast(message, sender_ws=None):
#     disconnected_clients = []
#     for username, ws in connected_clients.items():
#         if ws != sender_ws:
#             try:
#                 await ws.send(message)
#             except websockets.ConnectionClosed:
#                 disconnected_clients.append(username)
#     for username in disconnected_clients:
#         del connected_clients[username]

# async def send_user_list():
#     user_list = ",".join(connected_clients.keys())
#     message = f"System:__userlist__:{user_list}"
#     await broadcast(message)

# async def send_public_keys():
#     """Broadcast all known public keys to all clients."""
#     keys_data = {user: pubkey for user, pubkey in public_keys.items()}
#     message = f"System:__pubkeys__:{json.dumps(keys_data)}"
#     await broadcast(message)

# async def send_to_user(message, sender, target_username):
#     if target_username in connected_clients:
#         try:
#             await connected_clients[target_username].send(f"{sender} (private): {message}")
#         except websockets.ConnectionClosed:
#             del connected_clients[target_username]

# async def handle_client(websocket, path):
#     username = None
#     try:
#         init_message = await websocket.recv()
#         username, _, _ = init_message.partition(":")
#         connected_clients[username] = websocket
#         print(f"{username} connected.")
        
#         # Add to network visualization
#         network_viz.add_node(username)
#         if len(network_viz.nodes) > 1:
#             new_node = network_viz.nodes[-1]
#             for existing_node in network_viz.nodes[:-1]:
#                 network_viz.add_connection(new_node, existing_node)
        
#         await broadcast(f"System:{username} has joined the chat.", websocket)
#         await send_user_list()
#         await send_public_keys()   # Send current public keys to new user

#         async for message in websocket:
#             sender, _, content = message.partition(":")
            
#             # Handle file transfer
#             if content.startswith("__file__:"):
#                 # Format: __file__:target:filename:filesize:filedata_base64
#                 parts = content.split(":", 4)
#                 if len(parts) >= 5:
#                     _, target, filename, filesize, filedata = parts
#                     file_info = {
#                         "filename": filename,
#                         "filesize": filesize,
#                         "timestamp": datetime.now().isoformat()
#                     }
                    
#                     if target == "all":
#                         # Broadcast file to all (except sender)
#                         await broadcast(f"{sender}:📁 Shared file: {filename} ({filesize})", websocket)
#                         # Also send the file data
#                         await broadcast(f"{sender}:__file_data__:{filename}:{filesize}:{filedata}", websocket)
#                         # Store in blockchain
#                         blockchain.add_message(sender, f"Shared file: {filename}", msg_type="file", file_info=file_info)
#                     else:
#                         # Send to specific user
#                         await send_to_user(f"📁 File: {filename} ({filesize})", sender, target)
#                         await send_to_user(f"__file_data__:{filename}:{filesize}:{filedata}", sender, target)
#                         blockchain.add_message(sender, f"Sent file {filename} to {target}", msg_type="file", file_info=file_info)
            
#             elif content.startswith("@"):
#                 # Private message (may contain file)
#                 target_name, _, msg = content[1:].partition(":")
#                 await send_to_user(msg, sender, target_name)
#                 # Store in blockchain (encrypted message stored as is)
#                 blockchain.add_message(sender, msg, msg_type="private", recipient=target_name, signature=None)
                
#             elif content.startswith("__pubkey__:"):
#                 # Public key exchange: format: __pubkey__:username:pubkey_pem
#                 _, key_username, pubkey_pem = content.split(":", 2)
#                 public_keys[key_username] = pubkey_pem
#                 await send_public_keys()   # Broadcast updated key list
                
#             else:
#                 # Public text message
#                 blockchain.add_message(sender, content, msg_type="public", recipient=None, signature=None)
#                 await broadcast(f"{sender}:{content}", websocket)
                
#     except websockets.ConnectionClosed:
#         print(f"{username} disconnected." if username else "Unknown user disconnected.")
#     finally:
#         if username and username in connected_clients:
#             del connected_clients[username]
#             if username in public_keys:
#                 del public_keys[username]
#             network_viz.remove_node(username)
#             await broadcast(f"System:{username} has left the chat.", websocket)
#             await send_user_list()
#             await send_public_keys()

# def start_server():
#     async def main():
#         local_ip = get_local_ip()
#         port = 6789
#         print(f"Server running on ws://{local_ip}:{port}")
        
#         # Add server node to visualization
#         network_viz.add_node("Server", is_server=True)
        
#         async with websockets.serve(handle_client, local_ip, port):
#             await asyncio.Future()

#     print("Starting WebSocket server...")
#     asyncio.run(main())

# # ==============================
# # FLET UI COMPONENTS (Enhanced with file sharing)
# # ==============================

# class Message:
#     def __init__(self, user_name: str, text: str, message_type: str, encrypted: bool = False, file_info=None):
#         self.user_name = user_name
#         self.text = text
#         self.message_type = message_type
#         self.encrypted = encrypted
#         self.file_info = file_info

# class ChatMessage(ft.Row):
#     def __init__(self, message: Message, on_download=None):
#         super().__init__()
#         self.vertical_alignment = ft.CrossAxisAlignment.START
#         self.on_download = on_download
#         self.message = message
        
#         # Determine prefix icon
#         if message.encrypted:
#             prefix = ft.Icon(ft.icons.LOCK, color=ft.colors.GREEN, size=16)
#         elif message.message_type == "file":
#             prefix = ft.Icon(ft.icons.ATTACH_FILE, color=ft.colors.BLUE, size=16)
#         else:
#             prefix = ft.Container(width=0, height=0)
        
#         # Build controls
#         controls = [
#             ft.CircleAvatar(
#                 content=ft.Text(self.get_initials(message.user_name)),
#                 color=ft.colors.WHITE,
#                 bgcolor=self.get_avatar_color(message.user_name),
#             ),
#             ft.Column(
#                 [
#                     ft.Row([prefix, ft.Text(message.user_name, weight="bold")]),
#                     ft.Text(message.text, selectable=True),
#                 ],
#                 tight=True,
#                 spacing=5,
#             ),
#         ]
        
#         # Add download button for files
#         if message.message_type == "file" and message.file_info:
#             controls[1].controls.append(
#                 ft.ElevatedButton(
#                     "Download",
#                     icon=ft.icons.DOWNLOAD,
#                     on_click=lambda e: self.download_file(),
#                     style=ft.ButtonStyle(color=ft.colors.BLUE)
#                 )
#             )
        
#         self.controls = controls

#     def get_initials(self, user_name: str):
#         return user_name[:1].capitalize() if user_name else "?"

#     def get_avatar_color(self, user_name: str):
#         colors_lookup = [
#             ft.colors.AMBER, ft.colors.BLUE, ft.colors.BROWN, ft.colors.CYAN,
#             ft.colors.GREEN, ft.colors.INDIGO, ft.colors.LIME, ft.colors.ORANGE,
#             ft.colors.PINK, ft.colors.PURPLE, ft.colors.RED, ft.colors.TEAL,
#             ft.colors.YELLOW,
#         ]
#         return colors_lookup[hash(user_name) % len(colors_lookup)]
    
#     def download_file(self):
#         if self.on_download and self.message.file_info:
#             self.on_download(self.message.file_info)

# class NetworkCanvas(ft.Container):
#     def __init__(self):
#         super().__init__()
#         self.width = 600
#         self.height = 400
#         self.bgcolor = ft.colors.BLUE_GREY_50
#         self.border_radius = 10
#         self.canvas = ft.Stack()
#         self.content = self.canvas
    
#     def update_visualization(self, page):
#         self.canvas.controls.clear()
#         network_data = network_viz.get_visualization_data()
        
#         # Draw connections
#         for connection in network_data["connections"]:
#             from_node = next((n for n in network_data["nodes"] if n["id"] == connection["from"]), None)
#             to_node = next((n for n in network_data["nodes"] if n["id"] == connection["to"]), None)
            
#             if from_node and to_node:
#                 # Simplified line
#                 line = ft.Container(
#                     width=abs(to_node["x"] - from_node["x"]),
#                     height=3,
#                     bgcolor=ft.colors.BLUE_400,
#                     left=min(from_node["x"], to_node["x"]),
#                     top=(from_node["y"] + to_node["y"]) / 2,
#                     border_radius=2,
#                 )
#                 self.canvas.controls.append(line)
        
#         # Draw nodes
#         for node in network_data["nodes"]:
#             node_color = ft.colors.RED_600 if node["is_server"] else ft.colors.GREEN_600
#             node_size = 50 if node["is_server"] else 40
            
#             node_circle = ft.Container(
#                 width=node_size,
#                 height=node_size,
#                 border_radius=node_size/2,
#                 bgcolor=node_color,
#                 left=node["x"] - node_size/2,
#                 top=node["y"] - node_size/2,
#                 content=ft.Text(
#                     node["name"][:3] if len(node["name"]) > 3 else node["name"],
#                     color=ft.colors.WHITE,
#                     weight="bold",
#                     size=14 if node["is_server"] else 12
#                 ),
#                 alignment=ft.alignment.center,
#                 shadow=ft.BoxShadow(blur_radius=8, color=ft.colors.BLACK54),
#             )
#             self.canvas.controls.append(node_circle)
            
#             # Node label
#             label = ft.Container(
#                 content=ft.Text(
#                     node["name"],
#                     size=11,
#                     weight="bold",
#                     color=ft.colors.BLACK87
#                 ),
#                 padding=5,
#                 bgcolor=ft.colors.WHITE,
#                 border_radius=5,
#                 left=node["x"] - 25,
#                 top=node["y"] + node_size/2 + 5,
#                 width=50,
#             )
#             self.canvas.controls.append(label)
        
#         page.update()

# # ==============================
# # MAIN APPLICATION (with encryption and file sharing)
# # ==============================

# # Global variables
# unm = ""
# room_id = ""
# ws_link = ""
# websocket = None
# server_flag = False
# chat = None
# recipient_dropdown = None
# new_message = None
# blockchain_list = None
# validity_status = None
# file_picker = None
# download_path = None
# global_page = None   # <-- ADD THIS LINE

# # Encryption globals
# private_key = None
# public_key = None
# public_key_pem = None
# peer_public_keys = {}   # username -> PublicKey object

# # Generate RSA keys if crypto available
# if CRYPTO_AVAILABLE:
#     (public_key, private_key) = rsa.newkeys(512)   # 512 bits for demo (use 2048 in production)
#     public_key_pem = public_key.save_pkcs1().decode('utf8')
#     print("RSA keys generated.")

# async def listen_to_server(websocket, page):
#     global server_flag, peer_public_keys
#     if server_flag:
#         local_ip = get_local_ip()
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"Server started at: ws://{local_ip}:6789",
#                 message_type="system_message",
#             )
#         )
    
#     while True:
#         try:
#             message = await websocket.recv()
#             sender, _, content = message.partition(":")
            
#             if content.startswith("__userlist__:"):
#                 users = content.split(":", 1)[1].split(",")
#                 if recipient_dropdown:
#                     recipient_dropdown.options = [ft.dropdown.Option("All")] + [ft.dropdown.Option(u) for u in users if u and u != unm]
#                     if recipient_dropdown.value not in [u for u in users if u] and recipient_dropdown.value != "All":
#                         recipient_dropdown.value = "All"
#                     page.update()
                    
#             elif content.startswith("__pubkeys__:"):
#                 # Update public keys
#                 keys_json = content.split(":", 1)[1]
#                 keys_data = json.loads(keys_json)
#                 for username, pubkey_pem in keys_data.items():
#                     if username != unm and CRYPTO_AVAILABLE:
#                         try:
#                             peer_public_keys[username] = rsa.PublicKey.load_pkcs1(pubkey_pem.encode('utf8'))
#                         except:
#                             print(f"Failed to load public key for {username}")
#                 page.pubsub.send_all(
#                     Message(
#                         user_name="System",
#                         text=f"🔑 Public keys updated for {len(keys_data)} users",
#                         message_type="system_message",
#                     )
#                 )
#                 page.update()
                
#             elif content.startswith("__file_data__:"):
#                 # Incoming file data
#                 parts = content.split(":", 3)
#                 if len(parts) >= 4:
#                     _, filename, filesize, filedata = parts
#                     file_info = {
#                         "filename": filename,
#                         "filesize": filesize,
#                         "data": filedata,
#                         "sender": sender.replace(" (private)", "")
#                     }
#                     page.pubsub.send_all(
#                         Message(
#                             user_name=sender,
#                             text=f"📁 Received file: {filename} ({filesize})",
#                             message_type="file",
#                             file_info=file_info
#                         )
#                     )
#             else:
#                 # Normal chat message
#                 # Check if it's a private message (contains "(private)" in sender)
#                 is_private = "(private)" in sender
#                 actual_sender = sender.replace(" (private)", "")
                
#                 # Try to decrypt if it's a private message and crypto available
#                 if is_private and CRYPTO_AVAILABLE and actual_sender in peer_public_keys:
#                     # Attempt to decrypt content
#                     try:
#                         # The content should be a JSON string with encrypted data
#                         data = json.loads(content)
#                         ciphertext_b64 = data.get('ciphertext')
#                         signature_b64 = data.get('signature')
#                         if ciphertext_b64 and signature_b64:
#                             ciphertext = base64.b64decode(ciphertext_b64)
#                             # Decrypt using private key
#                             decrypted = rsa.decrypt(ciphertext, private_key).decode('utf8')
#                             # Verify signature using sender's public key
#                             sig = base64.b64decode(signature_b64)
#                             try:
#                                 rsa.verify(decrypted.encode('utf8'), sig, peer_public_keys[actual_sender])
#                                 verified = "✓ Verified"
#                             except rsa.VerificationError:
#                                 verified = "⚠️ Invalid signature!"
#                             # Display decrypted message with verification
#                             display_text = f"{decrypted} [{verified}]"
#                             page.pubsub.send_all(
#                                 Message(
#                                     user_name=actual_sender,
#                                     text=display_text,
#                                     message_type="chat_message",
#                                     encrypted=False
#                                 )
#                             )
#                         else:
#                             # Fallback to raw
#                             page.pubsub.send_all(
#                                 Message(
#                                     user_name=actual_sender,
#                                     text=content,
#                                     message_type="chat_message",
#                                     encrypted=True
#                                 )
#                             )
#                     except Exception as e:
#                         # Decryption failed, show encrypted placeholder
#                         page.pubsub.send_all(
#                             Message(
#                                 user_name=actual_sender,
#                                 text="🔒 Encrypted message (cannot decrypt)",
#                                 message_type="chat_message",
#                                 encrypted=True
#                             )
#                         )
#                 else:
#                     # Public message or crypto not available
#                     page.pubsub.send_all(
#                         Message(
#                             user_name=sender.replace(" (private)", ""),
#                             text=content,
#                             message_type="chat_message",
#                             encrypted=False
#                         )
#                     )
#         except websockets.ConnectionClosed:
#             page.pubsub.send_all(
#                 Message(
#                     user_name="System",
#                     text="Disconnected from the server.",
#                     message_type="system_message",
#                 )
#             )
#             break
#         except Exception as e:
#             print(f"Error in listen_to_server: {e}")
#             break

# async def send_to_server(websocket, message, page):
#     global unm, peer_public_keys, private_key
#     if websocket is None or websocket.closed:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text="WebSocket is not connected.",
#                 message_type="system_message",
#             )
#         )
#         return
    
#     try:
#         # Check if it's a private message
#         if message.startswith("@"):
#             # Extract recipient and actual message
#             parts = message[1:].split(":", 1)
#             if len(parts) != 2:
#                 await websocket.send(f"{unm}:{message}")
#                 return
#             recipient, msg_content = parts
#             # If crypto available and we have recipient's public key, encrypt
#             if CRYPTO_AVAILABLE and recipient in peer_public_keys:
#                 # Encrypt msg_content with recipient's public key
#                 ciphertext = rsa.encrypt(msg_content.encode('utf8'), peer_public_keys[recipient])
#                 ciphertext_b64 = base64.b64encode(ciphertext).decode('utf8')
#                 # Sign the original message with our private key
#                 signature = rsa.sign(msg_content.encode('utf8'), private_key, 'SHA-256')
#                 signature_b64 = base64.b64encode(signature).decode('utf8')
#                 # Package as JSON
#                 payload = json.dumps({"ciphertext": ciphertext_b64, "signature": signature_b64})
#                 # Send as private message
#                 await websocket.send(f"{unm}:@{recipient}:{payload}")
#                 # Also add to local display (since server won't broadcast)
#                 page.pubsub.send_all(
#                     Message(
#                         user_name=unm,
#                         text=f"[To {recipient} (encrypted)]: {msg_content}",
#                         message_type="chat_message",
#                         encrypted=True
#                     )
#                 )
#             else:
#                 # Fallback to plaintext if crypto not available or key missing
#                 if CRYPTO_AVAILABLE and recipient not in peer_public_keys:
#                     page.pubsub.send_all(
#                         Message(
#                             user_name="System",
#                             text=f"⚠️ Public key for {recipient} not found. Sending in plaintext.",
#                             message_type="system_message",
#                         )
#                     )
#                 await websocket.send(f"{unm}:{message}")
#                 # Also show in local chat (it will come back from server? Actually private messages are not broadcast, so we need to echo locally)
#                 page.pubsub.send_all(
#                     Message(
#                         user_name=unm,
#                         text=f"[To {recipient}]: {msg_content}",
#                         message_type="chat_message",
#                         encrypted=False
#                     )
#                 )
#         else:
#             # Public message – just send
#             await websocket.send(f"{unm}:{message}")
#     except websockets.ConnectionClosed:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text="Connection lost while sending message.",
#                 message_type="system_message",
#             )
#         )
#     except Exception as e:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"Error sending message: {e}",
#                 message_type="system_message",
#             )
#         )

# async def send_file(file_path, recipient, page):
#     """Send a file to recipient (public or private)"""
#     if not os.path.exists(file_path):
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text="File not found.",
#                 message_type="system_message",
#             )
#         )
#         return
    
#     try:
#         filename = os.path.basename(file_path)
#         filesize = os.path.getsize(file_path)
#         filesize_str = get_file_size_str(filesize)
        
#         # Encode file to base64
#         file_data = encode_file_to_base64(file_path)
        
#         # Prepare message
#         if recipient == "All":
#             # Public file share
#             message = f"__file__:all:{filename}:{filesize_str}:{file_data}"
#         else:
#             # Private file share (will be encrypted if crypto available)
#             message = f"@{recipient}:__file__:{recipient}:{filename}:{filesize_str}:{file_data}"
        
#         await send_to_server(websocket, message, page)
        
#         page.pubsub.send_all(
#             Message(
#                 user_name=unm,
#                 text=f"📤 Sending file: {filename} to {recipient}",
#                 message_type="chat_message",
#             )
#         )
#     except Exception as e:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"Error sending file: {e}",
#                 message_type="system_message",
#             )
#         )

# def on_download(file_info):
#     """Handle file download"""
#     global global_page
#     try:
#         filename = file_info.get("filename", "downloaded_file")
#         file_data = file_info.get("data")
        
#         if file_data:
#             # Ask user where to save (simplified: save to Downloads folder)
#             downloads_path = str(Path.home() / "Downloads" / filename)
            
#             # If file exists, add number
#             counter = 1
#             base_path = downloads_path
#             while os.path.exists(downloads_path):
#                 name, ext = os.path.splitext(base_path)
#                 downloads_path = f"{name}_{counter}{ext}"
#                 counter += 1
            
#             decode_file_from_base64(file_data, downloads_path)
            
#             global_page.pubsub.send_all(
#                 Message(
#                     user_name="System",
#                     text=f"✅ File downloaded to: {downloads_path}",
#                     message_type="system_message",
#                 )
#             )
#     except Exception as e:
#         global_page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"❌ Error downloading file: {e}",
#                 message_type="system_message",
#             )
#         )
# def pick_file(e):
#     """Open file picker dialog"""
#     def on_file_selected(e: ft.FilePickerResultEvent):
#         if e.files and len(e.files) > 0:
#             file_path = e.files[0].path
#             recipient = recipient_dropdown.value if recipient_dropdown else "All"
#             asyncio.run(send_file(file_path, recipient, page))
    
#     if file_picker:
#         file_picker.pick_files(allow_multiple=False, on_result=on_file_selected)

# async def chat_client(page):
#     global websocket
#     uri = ws_link
#     try:
#         async with websockets.connect(uri) as ws:
#             websocket = ws
#             # Send username to server
#             await websocket.send(f"{unm}:joined")
            
#             # Send public key if crypto available
#             if CRYPTO_AVAILABLE and public_key_pem:
#                 await websocket.send(f"{unm}:__pubkey__:{unm}:{public_key_pem}")
            
#             # Start listening for messages
#             await listen_to_server(websocket, page)
#     except Exception as e:
#         page.pubsub.send_all(
#             Message(
#                 user_name="System",
#                 text=f"Connection failed: {e}",
#                 message_type="system_message",
#             )
#         )

# def on_message(message: Message, page):
#     global chat
#     if not chat:
#         return
        
#     if message.message_type in ["chat_message", "file"]:
#         m = ChatMessage(message, on_download=on_download)
#     elif message.message_type == "system_message":
#         m = ft.Text(message.text, italic=True, color=ft.colors.BLUE_700, size=12, selectable=True)
#     elif message.message_type == "ip_message":
#         m = ft.Container(
#             content=ft.Text(
#                 message.text,
#                 italic=True,
#                 color=ft.colors.GREEN_700,
#                 size=12,
#                 selectable=True,
#             ),
#             padding=5,
#             border_radius=5,
#             bgcolor=ft.colors.GREEN_50,
#         )
#     else:
#         m = ft.Text(message.text, color=ft.colors.BLACK45, size=12, selectable=True)
    
#     chat.controls.append(m)
#     page.update()

# def update_blockchain_display(page):
#     global blockchain_list, validity_status
#     if not blockchain_list:
#         return
        
#     chain_data = blockchain.get_chain_data()
#     blockchain_list.controls.clear()
    
#     for block in chain_data:
#         data = block['data']
        
#         # Build data text
#         if data['type'] == 'private':
#             data_text = f"🔒 Private from {data['sender']} to {data['recipient']}\nContent: {data['content']}\nSignature: {data['signature']}"
#         elif data['type'] == 'file':
#             file_info = data.get('file_info', {})
#             data_text = f"📁 File from {data['sender']}\nFile: {file_info.get('filename', 'Unknown')} ({file_info.get('filesize', 'Unknown')})\nSignature: {data['signature']}"
#         elif data['type'] == 'system':
#             data_text = f"System: {data['content']}"
#         else:
#             data_text = f"Public from {data['sender']}\nMessage: {data['content']}\nSignature: {data['signature']}"
        
#         block_card = ft.Card(
#             content=ft.Container(
#                 content=ft.Column([
#                     ft.ListTile(
#                         leading=ft.Icon(ft.icons.BLOCK, color=ft.colors.BLUE),
#                         title=ft.Text(f"Block #{block['index']}", weight="bold"),
#                         subtitle=ft.Text(f"Hash: {block['hash']}"),
#                     ),
#                     ft.Divider(),
#                     ft.Container(
#                         content=ft.Column([
#                             ft.Text(f"Previous Hash: {block['previous_hash']}", size=12),
#                             ft.Text(f"Timestamp: {block['timestamp']}", size=12),
#                             ft.Text(f"Nonce: {block['nonce']}", size=12),
#                             ft.Text("Data:", weight="bold", size=12),
#                             ft.Text(data_text, size=11, selectable=True),
#                         ], spacing=8),
#                         padding=10,
#                         bgcolor=ft.colors.GREY_50,
#                         border_radius=5,
#                     )
#                 ]),
#                 padding=10,
#                 margin=5,
#             ),
#             elevation=5,
#         )
#         blockchain_list.controls.append(block_card)
    
#     # Update chain validity status
#     if validity_status:
#         validity_status.value = f"Blockchain Status: {'✓ Valid' if blockchain.is_chain_valid() else '✗ Invalid'} | Blocks: {blockchain.get_chain_length()}"
#         validity_status.color = ft.colors.GREEN if blockchain.is_chain_valid() else ft.colors.RED
    
#     page.update()

# def update_network_stats(page):
#     network_data = network_viz.get_visualization_data()
#     node_count = len(network_data["nodes"])
#     connection_count = len(network_data["connections"]) // 2
    
#     stats_text = f"Network Stats: {node_count} Nodes, {connection_count} Connections"
#     print(stats_text)

# def main(page: ft.Page):
#     # Window configuration
#     try:
#         page.window.width = 1000
#         page.window.height = 800
#         page.window.min_width = 900
#         page.window.min_height = 700
#         page.window.title = "P2Peek - Secure P2P with File Sharing"
#     except:
#         # Fallback for older Flet versions
#         page.window_width = 1000
#         page.window_height = 800
#         page.window_min_width = 900
#         page.window_min_height = 700
    
#     page.title = "P2Peek - Secure P2P with File Sharing"
#     page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH
#     page.theme_mode = ft.ThemeMode.LIGHT
#     page.padding = 20
#    # Global references
#     global chat, recipient_dropdown, new_message, blockchain_list, validity_status, file_picker, global_page
#     global_page = page
    
#     # Create file picker with on_result handler
#     def on_file_selected(e: ft.FilePickerResultEvent):
#         if e.files and len(e.files) > 0:
#             file_path = e.files[0].path
#             recipient = recipient_dropdown.value if recipient_dropdown else "All"
#             asyncio.run(send_file(file_path, recipient, page))
    
#     file_picker = ft.FilePicker(on_result=on_file_selected)
#     page.overlay.append(file_picker)
    
#     # ==============================
#     # UI COMPONENTS
#     # ==============================
    
#     # Network Canvas
#     network_canvas = NetworkCanvas()
    
#     # Tab change handler
#     def change_tabs(e):
#         index = e.control.selected_index
#         content_area.content = tab_contents.controls[index]
        
#         # Update tab content when selected
#         if index == 1:  # Blockchain tab
#             update_blockchain_display(page)
#         elif index == 2:  # Network tab
#             network_canvas.update_visualization(page)
#             update_network_stats(page)
        
#         page.update()
    
#     # Tabs
#     tabs = ft.Tabs(
#         selected_index=0,
#         on_change=change_tabs,
#         tabs=[
#             ft.Tab(text="💬 Chat", icon=ft.icons.CHAT),
#             ft.Tab(text="⛓️ Blockchain", icon=ft.icons.LINK),
#             ft.Tab(text="🌐 Network", icon=ft.icons.NETWORK_CHECK),
#         ],
#     )
    
#     # Chat Tab Components
#     chat = ft.ListView(expand=True, spacing=10, auto_scroll=True, padding=10)
    
#     recipient_dropdown = ft.Dropdown(
#         label="Send To",
#         options=[ft.dropdown.Option("All")],
#         value="All",
#         width=150,
#         icon=ft.icons.PERSON
#     )
    
#     # Message input with file attachment button
#     new_message = ft.TextField(
#         hint_text="Type your message here...",
#         autofocus=True,
#         shift_enter=True,
#         min_lines=1,
#         max_lines=5,
#         filled=True,
#         expand=True,
#         on_submit=lambda e: send_message_click(e, page),
#         suffix=ft.Row([
#             ft.IconButton(
#                 icon=ft.icons.ATTACH_FILE,
#                 tooltip="Attach file (max 10MB)",
#                 on_click=lambda e: pick_file(e)
#             ),
#             ft.IconButton(
#                 icon=ft.icons.SEND,
#                 on_click=lambda e: send_message_click(e, page)
#             ),
#         ], spacing=0)
#     )
    
#     # Blockchain Tab Components
#     blockchain_list = ft.ListView(expand=True, spacing=10, padding=10)
#     validity_status = ft.Text("Blockchain Status: Loading...", size=16, weight="bold")
    
#     # Tab Contents
#     chat_tab_content = ft.Column([
#         ft.Container(
#             content=chat,
#             expand=True,
#             border_radius=10,
#             padding=10,
#             border=ft.border.all(2, ft.colors.BLUE_100),
#             bgcolor=ft.colors.GREY_50,
#         ),
#         ft.Row([
#             recipient_dropdown,
#             new_message,
#         ], spacing=10),
#         ft.Text("💡 Click 📎 to share files (max 10MB) | Files are stored in blockchain metadata", 
#                 size=12, color=ft.colors.GREY_600, italic=True),
#     ])
    
#     blockchain_tab_content = ft.Column([
#         ft.Card(
#             content=ft.Container(
#                 content=ft.Column([
#                     ft.Row([
#                         validity_status,
#                         ft.ElevatedButton(
#                             "Refresh Blockchain", 
#                             icon=ft.icons.REFRESH,
#                             on_click=lambda e: update_blockchain_display(page)
#                         ),
#                     ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
#                     ft.Divider(),
#                 ]),
#                 padding=15,
#             )
#         ),
#         ft.Container(
#             content=blockchain_list,
#             expand=True,
#             border_radius=10,
#             padding=10,
#             border=ft.border.all(2, ft.colors.GREEN_100),
#         )
#     ])
    
#     network_tab_content = ft.Column([
#         ft.Card(
#             content=ft.Container(
#                 content=ft.Column([
#                     ft.Row([
#                         ft.Text("Network Topology Visualization", size=20, weight="bold"),
#                         ft.ElevatedButton(
#                             "Refresh View", 
#                             icon=ft.icons.REFRESH,
#                             on_click=lambda e: network_canvas.update_visualization(page)
#                         ),
#                     ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
#                     ft.Row([
#                         ft.Container(width=20, height=20, bgcolor=ft.colors.RED_600, border_radius=10),
#                         ft.Text("Server Node", weight="bold"),
#                         ft.Container(width=20, height=20, bgcolor=ft.colors.GREEN_600, border_radius=10, margin=ft.margin.only(left=20)),
#                         ft.Text("Client Node", weight="bold"),
#                     ]),
#                 ]),
#                 padding=15,
#             )
#         ),
#         network_canvas,
#         ft.Text("💡 Nodes and connections update automatically when users join/leave", 
#                size=12, color=ft.colors.GREY_600, italic=True),
#     ])
    
#     tab_contents = ft.Column(controls=[chat_tab_content, blockchain_tab_content, network_tab_content])
#     content_area = ft.Container(content=tab_contents, expand=True)
    
#     # ==============================
#     # EVENT HANDLERS
#     # ==============================
    
#     def copy_to_clipboard(e, page):
#         global server_flag
#         if server_flag:
#             local_ip = get_local_ip()
#             generated_link = f"ws://{local_ip}:6789"
#             try: 
#                 page.set_clipboard(generated_link)
#                 pyperclip.copy(generated_link)
#             except: 
#                 pass
#             page.snack_bar = ft.SnackBar(ft.Text("✅ Server link copied to clipboard!"))
#             page.snack_bar.open = True
#             page.update()
    
#     def on_server_checkbox_change(e):
#         global server_flag
#         server_flag = join_server.value
#         if server_flag:
#             local_ip = get_local_ip()
#             generated_link = f"ws://{local_ip}:6789"
#             join_pass_code.value = generated_link
#             try:
#                 pyperclip.copy(generated_link)
#             except:
#                 pass
#             page.snack_bar = ft.SnackBar(ft.Text("✅ Server mode activated! Link copied to clipboard."))
#             page.snack_bar.open = True
#         page.update()
    
#     def join_chat_click(e):
#         global unm, room_id, ws_link, server_flag
#         if not join_user_name.value.strip():
#             page.snack_bar = ft.SnackBar(ft.Text("❌ Please enter a username"))
#             page.snack_bar.open = True
#             page.update()
#             return
            
#         if not join_pass_code.value.strip() and not server_flag:
#             page.snack_bar = ft.SnackBar(ft.Text("❌ Please enter a WS Link or run as server"))
#             page.snack_bar.open = True
#             page.update()
#             return
        
#         unm = join_user_name.value.strip()
#         room_id = join_room_id.value.strip() if join_room_id.value.strip() else "default-room"
#         ws_link = join_pass_code.value.strip() if join_pass_code.value.strip() else f"ws://{get_local_ip()}:6789"
        
#         if server_flag:
#             # Add server to network visualization
#             network_viz.add_node("Server", is_server=True)
#             network_canvas.update_visualization(page)
#             threading.Thread(target=start_server, daemon=True).start()
#             page.pubsub.send_all(
#                 Message(
#                     user_name="System",
#                     text="🚀 Starting P2P server...",
#                     message_type="system_message",
#                 )
#             )
        
#         page.dialog.open = False
#         page.update()
        
#         def start_chat_client():
#             asyncio.run(chat_client(page))
        
#         threading.Thread(target=start_chat_client, daemon=True).start()
    
#     def send_message_click(e, page):
#         message = new_message.value.strip()
#         if not message:
#             return
            
#         recipient = recipient_dropdown.value if recipient_dropdown else "All"
        
#         if recipient == "All":
#             asyncio.run(send_to_server(websocket, message, page))
#         else:
#             asyncio.run(send_to_server(websocket, f"@{recipient}:{message}", page))
        
#         new_message.value = ""
#         new_message.focus()
#         page.update()
        
#         # Update blockchain display if we're on that tab
#         if tabs.selected_index == 1:
#             update_blockchain_display(page)
    
#     def pick_file(e):
#         """Open file picker dialog"""
#         if file_picker:
#             file_picker.pick_files(allow_multiple=False)
    
#     # ==============================
#     # JOIN DIALOG (with encryption and file sharing status)
#     # ==============================
    
#     join_user_name = ft.TextField(
#         label="Username", 
#         autofocus=True, 
#         on_submit=join_chat_click,
#         icon=ft.icons.PERSON
#     )
    
#     join_room_id = ft.TextField(
#         label="Room ID (Optional)", 
#         on_submit=join_chat_click,
#         value="default-room",
#         icon=ft.icons.GROUP
#     )
    
#     join_pass_code = ft.TextField(
#         label="WS Link", 
#         on_submit=join_chat_click,
#         hint_text="ws://ip:port",
#         icon=ft.icons.LINK
#     )
    
#     join_server = ft.Checkbox(
#         label="Run as Server (Host this chat room)", 
#         value=False, 
#         on_change=on_server_checkbox_change
#     )
    
#     crypto_status = ft.Text(
#         f"🔐 Encryption: {'Available (RSA 512)' if CRYPTO_AVAILABLE else 'Not available (install rsa)'}",
#         size=12,
#         color=ft.colors.GREEN if CRYPTO_AVAILABLE else ft.colors.RED
#     )
    
#     page.dialog = ft.AlertDialog(
#         open=True,
#         modal=True,
#         title=ft.Text("🚀 Join P2Peek Chat", size=20, weight="bold"),
#         content=ft.Column([
#             join_user_name, 
#             join_room_id, 
#             join_pass_code, 
#             join_server,
#             crypto_status,
#             ft.Text("📁 File Sharing: Send files up to 10MB (public or private)", 
#                    size=12, color=ft.colors.BLUE_700),
#             ft.Text("💡 Running as server will host the chat room for others to join", 
#                    size=12, color=ft.colors.GREY_600)
#         ], width=350, height=300, tight=True),
#         actions=[
#             ft.TextButton(text="Cancel", on_click=lambda e: setattr(page.dialog, "open", False)),
#             ft.ElevatedButton(text="Join Chat", icon=ft.icons.LOGIN, on_click=join_chat_click)
#         ],
#         actions_alignment=ft.MainAxisAlignment.END,
#     )
    
#     # ==============================
#     # MAIN LAYOUT
#     # ==============================
    
#     # Subscribe to messages
#     page.pubsub.subscribe(lambda message: on_message(message, page))
    
#     page.add(
#         ft.Column([
#             ft.Container(
#                 content=ft.Column([
#                     ft.Row([
#                         ft.Icon(ft.icons.SECURITY, color=ft.colors.BLUE, size=30),
#                         ft.Text("P2Peek - Secure P2P Communication", size=28, weight="bold", color=ft.colors.BLUE_900),
#                     ], alignment=ft.MainAxisAlignment.CENTER),
#                     ft.Text("Blockchain-powered P2P messaging with End-to-End Encryption & File Sharing", 
#                            size=14, color=ft.colors.BLUE_700, text_align=ft.TextAlign.CENTER),
#                 ]),
#                 padding=20,
#                 margin=ft.margin.only(bottom=10),
#                 bgcolor=ft.colors.BLUE_50,
#                 border_radius=15,
#             ),
#             tabs,
#             content_area
#         ], expand=True)
#     )
# # ==============================
# # APPLICATION ENTRY POINT
# # ==============================

# if __name__ == "__main__":
#     print("🚀 Starting P2Peek Application...")
#     print("💡 Features: P2P Chat + Blockchain + Network Visualization + End-to-End Encryption + File Sharing")
#     print("📱 Server: WebSocket-based P2P communication")
#     print("⛓️  Blockchain: Immutable message storage (public, private, file metadata)")
#     print("🔐 Encryption: RSA 512-bit (optional, install rsa)")
#     print("📁 File Sharing: Send files up to 10MB (public or private)")
#     print("🌐 Network: Real-time topology visualization")
#     ft.app(target=main, assets_dir="assets")

import asyncio
import threading
import websockets
import pyperclip
import flet as ft
from flet_core.control_event import ControlEvent
import socket
import hashlib
import json
import time
from datetime import datetime, timedelta
import random
import math
import base64
import sys
import os
from pathlib import Path
from collections import defaultdict, deque
import numpy as np

# ==============================
# INTRUSION DETECTION SYSTEM (AI)
# ==============================
try:
    from sklearn.ensemble import IsolationForest
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("WARNING: scikit-learn not installed. IDS will use rule-based detection only.")

class IntrusionDetectionSystem:
    def __init__(self):
        self.user_activity = defaultdict(lambda: {
            'message_times': deque(maxlen=100),    # timestamps of last 100 messages
            'file_sizes': deque(maxlen=50),        # sizes of last 50 files
            'connections': deque(maxlen=10),       # connection timestamps
            'total_messages': 0,
            'total_files': 0,
            'last_alert_time': None
        })
        self.global_stats = {
            'avg_msg_rate': 0,
            'avg_file_size': 0,
            'total_users': 0
        }
        self.model = None
        self.alert_callbacks = []      # functions to call on alert
        self.blocked_ips = set()       # simple IP blocking (if we had IPs)
        self.training_data = []         # store features for model training
        self.model_trained = False
        
        if SKLEARN_AVAILABLE:
            self.model = IsolationForest(contamination=0.1, random_state=42)
    
    def extract_features(self, username):
        """Extract feature vector for a user"""
        act = self.user_activity[username]
        if len(act['message_times']) < 5:
            return None  # not enough data
        
        # Calculate features
        now = time.time()
        msg_times = list(act['message_times'])
        if len(msg_times) > 1:
            intervals = np.diff(msg_times)
            avg_interval = np.mean(intervals) if len(intervals) > 0 else 0
            std_interval = np.std(intervals) if len(intervals) > 0 else 0
        else:
            avg_interval = 0
            std_interval = 0
        
        # Message rate over last minute
        recent_msgs = [t for t in msg_times if now - t < 60]
        msg_rate = len(recent_msgs)
        
        # File features
        file_sizes = list(act['file_sizes'])
        avg_file_size = np.mean(file_sizes) if file_sizes else 0
        total_files = act['total_files']
        
        # Connection features
        conn_times = list(act['connections'])
        recent_conns = [t for t in conn_times if now - t < 300]  # last 5 min
        conn_rate = len(recent_conns)
        
        features = [
            msg_rate,
            avg_interval,
            std_interval,
            avg_file_size,
            total_files,
            conn_rate
        ]
        return features
    
    def update_user_activity(self, username, event_type, **kwargs):
        """Record user activity for IDS"""
        act = self.user_activity[username]
        now = time.time()
        
        if event_type == 'message':
            act['message_times'].append(now)
            act['total_messages'] += 1
        elif event_type == 'file':
            act['message_times'].append(now)  # count as message too
            act['total_messages'] += 1
            act['total_files'] += 1
            if 'size' in kwargs:
                act['file_sizes'].append(kwargs['size'])
        elif event_type == 'connect':
            act['connections'].append(now)
        
        # Periodically retrain model if enough data
        if SKLEARN_AVAILABLE and not self.model_trained and len(self.training_data) > 100:
            self.train_model()
    
    def train_model(self):
        """Train Isolation Forest on collected features"""
        if not SKLEARN_AVAILABLE or len(self.training_data) < 50:
            return
        
        X = np.array(self.training_data)
        self.model.fit(X)
        self.model_trained = True
        print(f"IDS Model trained on {len(X)} samples")
    
    def analyze_user(self, username):
        """Check if user behavior is anomalous"""
        features = self.extract_features(username)
        if features is None:
            # Not enough data yet – treat as normal with zero anomaly score
            return False, [], 0.0   # <-- FIXED: return 3 values

        # Rule-based checks (always active)
        act = self.user_activity[username]
        now = time.time()
        alerts = []

        # Rule 1: High message rate (spam)
        recent_msgs = [t for t in act['message_times'] if now - t < 10]
        if len(recent_msgs) > 20:  # >20 messages in 10 sec
            alerts.append(("HIGH_MESSAGE_RATE", len(recent_msgs)))

        # Rule 2: Large file repeatedly
        recent_files = [s for s in act['file_sizes'] if s > 5*1024*1024]  # >5MB
        if len(recent_files) > 5:
            alerts.append(("LARGE_FILES", len(recent_files)))

        # Rule 3: Rapid connections/reconnections
        recent_conns = [t for t in act['connections'] if now - t < 60]
        if len(recent_conns) > 10:
            alerts.append(("RAPID_CONNECT", len(recent_conns)))

        # ML-based if available
        ml_score = 0.0
        if SKLEARN_AVAILABLE and self.model_trained:
            features_arr = np.array([features])
            pred = self.model.predict(features_arr)[0]
            score = self.model.score_samples(features_arr)[0]
            ml_score = -score  # higher = more anomalous
            if pred == -1:
                alerts.append(("ML_ANOMALY", score))

        if alerts:
            # Rate-limit alerts per user (once per minute)
            last = act['last_alert_time']
            if last is None or now - last > 60:
                act['last_alert_time'] = now
                return True, alerts, ml_score
        return False, [], ml_score
    
    def register_alert_callback(self, callback):
        self.alert_callbacks.append(callback)
    
    def trigger_alert(self, username, alerts, ml_score):
        """Call all registered callbacks with alert info"""
        for cb in self.alert_callbacks:
            try:
                cb(username, alerts, ml_score)
            except:
                pass

# Global IDS instance
ids = IntrusionDetectionSystem()

# ==============================
# CRYPTOGRAPHY (RSA) – optional feature
# ==============================
try:
    import rsa
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False
    print("WARNING: 'rsa' library not installed. Encryption disabled. Install with: pip install rsa")

# ==============================
# FILE SHARING UTILITIES
# ==============================

def calculate_file_hash(file_path):
    """Calculate SHA-256 hash of a file"""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

def encode_file_to_base64(file_path):
    """Encode file to base64 string for transmission"""
    try:
        with open(file_path, "rb") as file:
            file_content = file.read()
            # Limit file size to 10MB for practical transmission
            if len(file_content) > 10 * 1024 * 1024:
                raise Exception("File too large (max 10MB)")
            return base64.b64encode(file_content).decode('utf-8')
    except Exception as e:
        raise Exception(f"Error encoding file: {e}")

def decode_file_from_base64(base64_string, output_path):
    """Decode base64 string to file"""
    try:
        file_content = base64.b64decode(base64_string)
        with open(output_path, "wb") as file:
            file.write(file_content)
        return True
    except Exception as e:
        raise Exception(f"Error decoding file: {e}")

def get_file_size_str(size_bytes):
    """Convert bytes to human readable string"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"

# ==============================
# BLOCKCHAIN IMPLEMENTATION (Enhanced with file support)
# ==============================

class Block:
    def __init__(self, index, previous_hash, timestamp, data, hash, nonce=0):
        self.index = index
        self.previous_hash = previous_hash
        self.timestamp = timestamp
        self.data = data
        self.hash = hash
        self.nonce = nonce

class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]
        self.difficulty = 2
        self.pending_transactions = []
        
    def create_genesis_block(self):
        genesis_data = {
            "type": "system",
            "sender": "System",
            "recipient": None,
            "content": "Genesis Block - P2Peek Blockchain Started",
            "file_info": None,
            "signature": None,
            "timestamp": datetime.now().isoformat()
        }
        return Block(0, "0", int(time.time()), genesis_data, 
                    self.calculate_hash(0, "0", int(time.time()), genesis_data, 0))
    
    def calculate_hash(self, index, previous_hash, timestamp, data, nonce):
        if isinstance(data, dict):
            data_str = json.dumps(data, sort_keys=True)
        else:
            data_str = str(data)
        value = str(index) + str(previous_hash) + str(timestamp) + data_str + str(nonce)
        return hashlib.sha256(value.encode()).hexdigest()
    
    def mine_block(self, data):
        previous_block = self.chain[-1]
        index = previous_block.index + 1
        timestamp = int(time.time())
        previous_hash = previous_block.hash
        nonce = 0
        
        while True:
            hash = self.calculate_hash(index, previous_hash, timestamp, data, nonce)
            if hash[:self.difficulty] == "0" * self.difficulty:
                break
            nonce += 1
        
        new_block = Block(index, previous_hash, timestamp, data, hash, nonce)
        self.chain.append(new_block)
        return new_block
    
    def add_message(self, sender, message, msg_type="public", recipient=None, signature=None, file_info=None):
        message_data = {
            "type": msg_type,
            "sender": sender,
            "recipient": recipient,
            "content": message,
            "file_info": file_info,
            "signature": signature,
            "timestamp": datetime.now().isoformat()
        }
        block = self.mine_block(message_data)
        return block
    
    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i-1]
            hash_check = self.calculate_hash(current.index, current.previous_hash, current.timestamp, current.data, current.nonce)
            if hash_check != current.hash or current.previous_hash != previous.hash:
                return False
        return True
    
    def get_chain_data(self):
        chain_data = []
        for block in self.chain:
            data = block.data
            if not isinstance(data, dict):
                try:
                    data = json.loads(data)
                except:
                    data = {"content": str(data), "sender": "Unknown", "type": "unknown"}
            
            content_display = data.get('content', '')
            if data.get('type') == 'private':
                content_display = "🔒 Encrypted private message"
            elif data.get('type') == 'file':
                file_info = data.get('file_info', {})
                content_display = f"📁 File: {file_info.get('filename', 'Unknown')} ({file_info.get('filesize', 0)} bytes)"
            elif len(content_display) > 50:
                content_display = content_display[:50] + "..."
            
            chain_data.append({
                "index": block.index,
                "previous_hash": block.previous_hash[:16] + "...",
                "hash": block.hash[:16] + "...",
                "timestamp": datetime.fromtimestamp(block.timestamp).strftime("%Y-%m-%d %H:%M:%S"),
                "data": {
                    "type": data.get('type', 'unknown'),
                    "sender": data.get('sender', 'Unknown'),
                    "recipient": data.get('recipient', 'all'),
                    "content": content_display,
                    "file_info": data.get('file_info'),
                    "signature": "✓" if data.get('signature') else "✗"
                },
                "nonce": block.nonce
            })
        return chain_data

    def get_chain_length(self):
        return len(self.chain)

# ==============================
# NETWORK VISUALIZATION
# ==============================

class NetworkNode:
    def __init__(self, id, name, x, y, is_server=False):
        self.id = id
        self.name = name
        self.x = x
        self.y = y
        self.is_server = is_server
        self.connections = []

class NetworkVisualization:
    def __init__(self):
        self.nodes = []
        self.connections = []
        self.next_id = 1
    
    def add_node(self, name, is_server=False):
        if len(self.nodes) == 0:
            x, y = 300, 200
        else:
            angle = 2 * math.pi * len(self.nodes) / max(1, len(self.nodes))
            radius = 150
            center_x, center_y = 300, 200
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
        
        node = NetworkNode(self.next_id, name, x, y, is_server)
        self.nodes.append(node)
        self.next_id += 1
        return node
    
    def add_connection(self, from_node, to_node):
        if to_node not in from_node.connections:
            from_node.connections.append(to_node)
        if from_node not in to_node.connections:
            to_node.connections.append(from_node)
    
    def remove_node(self, name):
        self.nodes = [node for node in self.nodes if node.name != name]
        for node in self.nodes:
            node.connections = [conn for conn in node.connections if conn.name != name]
    
    def get_visualization_data(self):
        nodes_data = []
        connections_data = []
        for node in self.nodes:
            nodes_data.append({
                "id": node.id,
                "name": node.name,
                "x": node.x,
                "y": node.y,
                "is_server": node.is_server
            })
            for conn in node.connections:
                connections_data.append({"from": node.id, "to": conn.id})
        return {"nodes": nodes_data, "connections": connections_data}
    
    def get_node_count(self):
        return len(self.nodes)
    
    def get_connection_count(self):
        return sum(len(node.connections) for node in self.nodes) // 2

# ==============================
# P2P SERVER IMPLEMENTATION (with IDS)
# ==============================

def get_local_ip():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except:
        return "127.0.0.1"

# Global instances
blockchain = Blockchain()
network_viz = NetworkVisualization()
connected_clients = {}          # username -> websocket
public_keys = {}                 # username -> public key (PEM string)

async def broadcast(message, sender_ws=None):
    disconnected = []
    for username, ws in connected_clients.items():
        if ws != sender_ws:
            try:
                await ws.send(message)
            except websockets.ConnectionClosed:
                disconnected.append(username)
    for username in disconnected:
        del connected_clients[username]

async def send_user_list():
    user_list = ",".join(connected_clients.keys())
    message = f"System:__userlist__:{user_list}"
    await broadcast(message)

async def send_public_keys():
    keys_data = {user: pubkey for user, pubkey in public_keys.items()}
    message = f"System:__pubkeys__:{json.dumps(keys_data)}"
    await broadcast(message)

async def send_to_user(message, sender, target_username):
    if target_username in connected_clients:
        try:
            await connected_clients[target_username].send(f"{sender} (private): {message}")
        except websockets.ConnectionClosed:
            del connected_clients[target_username]

async def handle_client(websocket, path):
    username = None
    try:
        init_message = await websocket.recv()
        username, _, _ = init_message.partition(":")
        connected_clients[username] = websocket
        print(f"{username} connected.")
        
        # IDS: record connection
        ids.update_user_activity(username, 'connect')
        
        # Add to network visualization
        network_viz.add_node(username)
        if len(network_viz.nodes) > 1:
            new_node = network_viz.nodes[-1]
            for existing in network_viz.nodes[:-1]:
                network_viz.add_connection(new_node, existing)
        
        await broadcast(f"System:{username} has joined the chat.", websocket)
        await send_user_list()
        await send_public_keys()

        async for message in websocket:
            sender, _, content = message.partition(":")
            
            # Handle file transfer
            if content.startswith("__file__:"):
                parts = content.split(":", 4)
                if len(parts) >= 5:
                    _, target, filename, filesize, filedata = parts
                    # Extract size in bytes for IDS
                    try:
                        size_bytes = int(filesize.split()[0]) * 1024  # rough conversion
                    except:
                        size_bytes = 0
                    
                    # IDS: record file activity
                    ids.update_user_activity(sender, 'file', size=size_bytes)
                    
                    # Check for anomaly
                    is_anomaly, alerts, ml_score = ids.analyze_user(sender)
                    if is_anomaly:
                        # Trigger alert (will be sent to UI)
                        ids.trigger_alert(sender, alerts, ml_score)
                    
                    file_info = {
                        "filename": filename,
                        "filesize": filesize,
                        "timestamp": datetime.now().isoformat()
                    }
                    
                    if target == "all":
                        await broadcast(f"{sender}:📁 Shared file: {filename} ({filesize})", websocket)
                        await broadcast(f"{sender}:__file_data__:{filename}:{filesize}:{filedata}", websocket)
                        blockchain.add_message(sender, f"Shared file: {filename}", msg_type="file", file_info=file_info)
                    else:
                        await send_to_user(f"📁 File: {filename} ({filesize})", sender, target)
                        await send_to_user(f"__file_data__:{filename}:{filesize}:{filedata}", sender, target)
                        blockchain.add_message(sender, f"Sent file {filename} to {target}", msg_type="file", file_info=file_info)
            
            elif content.startswith("@"):
                target_name, _, msg = content[1:].partition(":")
                # IDS: record message
                ids.update_user_activity(sender, 'message')
                # Check anomaly
                is_anomaly, alerts, ml_score = ids.analyze_user(sender)
                if is_anomaly:
                    ids.trigger_alert(sender, alerts, ml_score)
                
                await send_to_user(msg, sender, target_name)
                blockchain.add_message(sender, msg, msg_type="private", recipient=target_name, signature=None)
                
            elif content.startswith("__pubkey__:"):
                _, key_username, pubkey_pem = content.split(":", 2)
                public_keys[key_username] = pubkey_pem
                await send_public_keys()
                
            else:
                # Public text message
                ids.update_user_activity(sender, 'message')
                is_anomaly, alerts, ml_score = ids.analyze_user(sender)
                if is_anomaly:
                    ids.trigger_alert(sender, alerts, ml_score)
                
                blockchain.add_message(sender, content, msg_type="public", recipient=None, signature=None)
                await broadcast(f"{sender}:{content}", websocket)
                
    except websockets.ConnectionClosed:
        print(f"{username} disconnected." if username else "Unknown user disconnected.")
    finally:
        if username and username in connected_clients:
            del connected_clients[username]
            if username in public_keys:
                del public_keys[username]
            network_viz.remove_node(username)
            await broadcast(f"System:{username} has left the chat.", websocket)
            await send_user_list()
            await send_public_keys()

def start_server():
    async def main():
        local_ip = get_local_ip()
        port = 6789
        print(f"Server running on ws://{local_ip}:{port}")
        network_viz.add_node("Server", is_server=True)
        async with websockets.serve(handle_client, local_ip, port):
            await asyncio.Future()
    print("Starting WebSocket server...")
    asyncio.run(main())

# ==============================
# FLET UI COMPONENTS (Enhanced with IDS tab)
# ==============================

class Message:
    def __init__(self, user_name: str, text: str, message_type: str, encrypted: bool = False, file_info=None):
        self.user_name = user_name
        self.text = text
        self.message_type = message_type
        self.encrypted = encrypted
        self.file_info = file_info

class ChatMessage(ft.Row):
    def __init__(self, message: Message, on_download=None):
        super().__init__()
        self.vertical_alignment = ft.CrossAxisAlignment.START
        self.on_download = on_download
        self.message = message
        
        if message.encrypted:
            prefix = ft.Icon(ft.icons.LOCK, color=ft.colors.GREEN, size=16)
        elif message.message_type == "file":
            prefix = ft.Icon(ft.icons.ATTACH_FILE, color=ft.colors.BLUE, size=16)
        else:
            prefix = ft.Container(width=0, height=0)
        
        controls = [
            ft.CircleAvatar(
                content=ft.Text(self.get_initials(message.user_name)),
                color=ft.colors.WHITE,
                bgcolor=self.get_avatar_color(message.user_name),
            ),
            ft.Column(
                [
                    ft.Row([prefix, ft.Text(message.user_name, weight="bold")]),
                    ft.Text(message.text, selectable=True),
                ],
                tight=True,
                spacing=5,
            ),
        ]
        
        if message.message_type == "file" and message.file_info:
            controls[1].controls.append(
                ft.ElevatedButton(
                    "Download",
                    icon=ft.icons.DOWNLOAD,
                    on_click=lambda e: self.download_file(),
                    style=ft.ButtonStyle(color=ft.colors.BLUE)
                )
            )
        
        self.controls = controls

    def get_initials(self, user_name: str):
        return user_name[:1].capitalize() if user_name else "?"

    def get_avatar_color(self, user_name: str):
        colors = [
            ft.colors.AMBER, ft.colors.BLUE, ft.colors.BROWN, ft.colors.CYAN,
            ft.colors.GREEN, ft.colors.INDIGO, ft.colors.LIME, ft.colors.ORANGE,
            ft.colors.PINK, ft.colors.PURPLE, ft.colors.RED, ft.colors.TEAL,
            ft.colors.YELLOW,
        ]
        return colors[hash(user_name) % len(colors)]
    
    def download_file(self):
        if self.on_download and self.message.file_info:
            self.on_download(self.message.file_info)

class NetworkCanvas(ft.Container):
    def __init__(self):
        super().__init__()
        self.width = 600
        self.height = 400
        self.bgcolor = ft.colors.BLUE_GREY_50
        self.border_radius = 10
        self.canvas = ft.Stack()
        self.content = self.canvas
    
    def update_visualization(self, page):
        self.canvas.controls.clear()
        network_data = network_viz.get_visualization_data()
        
        for conn in network_data["connections"]:
            from_node = next((n for n in network_data["nodes"] if n["id"] == conn["from"]), None)
            to_node = next((n for n in network_data["nodes"] if n["id"] == conn["to"]), None)
            if from_node and to_node:
                line = ft.Container(
                    width=abs(to_node["x"] - from_node["x"]),
                    height=3,
                    bgcolor=ft.colors.BLUE_400,
                    left=min(from_node["x"], to_node["x"]),
                    top=(from_node["y"] + to_node["y"]) / 2,
                    border_radius=2,
                )
                self.canvas.controls.append(line)
        
        for node in network_data["nodes"]:
            color = ft.colors.RED_600 if node["is_server"] else ft.colors.GREEN_600
            size = 50 if node["is_server"] else 40
            circle = ft.Container(
                width=size, height=size,
                border_radius=size/2,
                bgcolor=color,
                left=node["x"] - size/2,
                top=node["y"] - size/2,
                content=ft.Text(
                    node["name"][:3] if len(node["name"]) > 3 else node["name"],
                    color=ft.colors.WHITE,
                    weight="bold",
                    size=14 if node["is_server"] else 12
                ),
                alignment=ft.alignment.center,
                shadow=ft.BoxShadow(blur_radius=8, color=ft.colors.BLACK54),
            )
            self.canvas.controls.append(circle)
            
            label = ft.Container(
                content=ft.Text(node["name"], size=11, weight="bold", color=ft.colors.BLACK87),
                padding=5, bgcolor=ft.colors.WHITE, border_radius=5,
                left=node["x"] - 25, top=node["y"] + size/2 + 5, width=50,
            )
            self.canvas.controls.append(label)
        
        page.update()

# ==============================
# MAIN APPLICATION
# ==============================

# Global variables
unm = ""
room_id = ""
ws_link = ""
websocket = None
server_flag = False
chat = None
recipient_dropdown = None
new_message = None
blockchain_list = None
validity_status = None
file_picker = None
download_path = None
global_page = None
alert_log = []  # store IDS alerts for display

# Encryption globals
private_key = None
public_key = None
public_key_pem = None
peer_public_keys = {}

if CRYPTO_AVAILABLE:
    (public_key, private_key) = rsa.newkeys(512)
    public_key_pem = public_key.save_pkcs1().decode('utf8')
    print("RSA keys generated.")

# IDS alert callback
def on_ids_alert(username, alerts, ml_score):
    """Called when IDS detects anomaly"""
    alert_msg = f"🚨 IDS Alert: User '{username}' - {', '.join([a[0] for a in alerts])} (ML score: {ml_score:.2f})"
    alert_log.append((datetime.now(), alert_msg))
    # Keep log size manageable
    if len(alert_log) > 100:
        alert_log.pop(0)
    # Broadcast to UI (system message)
    if global_page:
        global_page.pubsub.send_all(
            Message(
                user_name="IDS",
                text=alert_msg,
                message_type="system_message"
            )
        )

# Register callback
ids.register_alert_callback(on_ids_alert)

async def listen_to_server(websocket, page):
    global server_flag, peer_public_keys
    if server_flag:
        local_ip = get_local_ip()
        page.pubsub.send_all(
            Message(user_name="System", text=f"Server started at: ws://{local_ip}:6789", message_type="system_message")
        )
    
    while True:
        try:
            message = await websocket.recv()
            sender, _, content = message.partition(":")
            
            if content.startswith("__userlist__:"):
                users = content.split(":", 1)[1].split(",")
                if recipient_dropdown:
                    recipient_dropdown.options = [ft.dropdown.Option("All")] + [ft.dropdown.Option(u) for u in users if u and u != unm]
                    if recipient_dropdown.value not in [u for u in users if u] and recipient_dropdown.value != "All":
                        recipient_dropdown.value = "All"
                    page.update()
                    
            elif content.startswith("__pubkeys__:"):
                keys_json = content.split(":", 1)[1]
                keys_data = json.loads(keys_json)
                for username, pubkey_pem in keys_data.items():
                    if username != unm and CRYPTO_AVAILABLE:
                        try:
                            peer_public_keys[username] = rsa.PublicKey.load_pkcs1(pubkey_pem.encode('utf8'))
                        except:
                            print(f"Failed to load public key for {username}")
                page.pubsub.send_all(
                    Message(user_name="System", text=f"🔑 Public keys updated for {len(keys_data)} users", message_type="system_message")
                )
                
            elif content.startswith("__file_data__:"):
                parts = content.split(":", 3)
                if len(parts) >= 4:
                    _, filename, filesize, filedata = parts
                    file_info = {
                        "filename": filename,
                        "filesize": filesize,
                        "data": filedata,
                        "sender": sender.replace(" (private)", "")
                    }
                    page.pubsub.send_all(
                        Message(
                            user_name=sender,
                            text=f"📁 Received file: {filename} ({filesize})",
                            message_type="file",
                            file_info=file_info
                        )
                    )
            else:
                is_private = "(private)" in sender
                actual_sender = sender.replace(" (private)", "")
                
                if is_private and CRYPTO_AVAILABLE and actual_sender in peer_public_keys:
                    try:
                        data = json.loads(content)
                        ciphertext_b64 = data.get('ciphertext')
                        signature_b64 = data.get('signature')
                        if ciphertext_b64 and signature_b64:
                            ciphertext = base64.b64decode(ciphertext_b64)
                            decrypted = rsa.decrypt(ciphertext, private_key).decode('utf8')
                            sig = base64.b64decode(signature_b64)
                            try:
                                rsa.verify(decrypted.encode('utf8'), sig, peer_public_keys[actual_sender])
                                verified = "✓ Verified"
                            except:
                                verified = "⚠️ Invalid signature!"
                            display_text = f"{decrypted} [{verified}]"
                            page.pubsub.send_all(Message(user_name=actual_sender, text=display_text, message_type="chat_message", encrypted=False))
                        else:
                            page.pubsub.send_all(Message(user_name=actual_sender, text=content, message_type="chat_message", encrypted=True))
                    except:
                        page.pubsub.send_all(Message(user_name=actual_sender, text="🔒 Encrypted message (cannot decrypt)", message_type="chat_message", encrypted=True))
                else:
                    page.pubsub.send_all(Message(user_name=sender.replace(" (private)", ""), text=content, message_type="chat_message", encrypted=False))
        except websockets.ConnectionClosed:
            page.pubsub.send_all(Message(user_name="System", text="Disconnected from the server.", message_type="system_message"))
            break
        except Exception as e:
            print(f"Error in listen_to_server: {e}")

async def send_to_server(websocket, message, page):
    global unm, peer_public_keys, private_key
    if websocket is None or websocket.closed:
        page.pubsub.send_all(Message(user_name="System", text="WebSocket is not connected.", message_type="system_message"))
        return
    
    try:
        if message.startswith("@"):
            parts = message[1:].split(":", 1)
            if len(parts) != 2:
                await websocket.send(f"{unm}:{message}")
                return
            recipient, msg_content = parts
            if CRYPTO_AVAILABLE and recipient in peer_public_keys:
                ciphertext = rsa.encrypt(msg_content.encode('utf8'), peer_public_keys[recipient])
                ciphertext_b64 = base64.b64encode(ciphertext).decode('utf8')
                signature = rsa.sign(msg_content.encode('utf8'), private_key, 'SHA-256')
                signature_b64 = base64.b64encode(signature).decode('utf8')
                payload = json.dumps({"ciphertext": ciphertext_b64, "signature": signature_b64})
                await websocket.send(f"{unm}:@{recipient}:{payload}")
                page.pubsub.send_all(Message(user_name=unm, text=f"[To {recipient} (encrypted)]: {msg_content}", message_type="chat_message", encrypted=True))
            else:
                if CRYPTO_AVAILABLE and recipient not in peer_public_keys:
                    page.pubsub.send_all(Message(user_name="System", text=f"⚠️ Public key for {recipient} not found. Sending in plaintext.", message_type="system_message"))
                await websocket.send(f"{unm}:{message}")
                page.pubsub.send_all(Message(user_name=unm, text=f"[To {recipient}]: {msg_content}", message_type="chat_message", encrypted=False))
        else:
            await websocket.send(f"{unm}:{message}")
    except websockets.ConnectionClosed:
        page.pubsub.send_all(Message(user_name="System", text="Connection lost while sending message.", message_type="system_message"))
    except Exception as e:
        page.pubsub.send_all(Message(user_name="System", text=f"Error sending message: {e}", message_type="system_message"))

async def send_file(file_path, recipient, page):
    if not os.path.exists(file_path):
        page.pubsub.send_all(Message(user_name="System", text="File not found.", message_type="system_message"))
        return
    
    try:
        filename = os.path.basename(file_path)
        filesize = os.path.getsize(file_path)
        filesize_str = get_file_size_str(filesize)
        file_data = encode_file_to_base64(file_path)
        
        if recipient == "All":
            message = f"__file__:all:{filename}:{filesize_str}:{file_data}"
        else:
            message = f"@{recipient}:__file__:{recipient}:{filename}:{filesize_str}:{file_data}"
        
        await send_to_server(websocket, message, page)
        page.pubsub.send_all(Message(user_name=unm, text=f"📤 Sending file: {filename} to {recipient}", message_type="chat_message"))
    except Exception as e:
        page.pubsub.send_all(Message(user_name="System", text=f"Error sending file: {e}", message_type="system_message"))

def on_download(file_info):
    global global_page
    try:
        filename = file_info.get("filename", "downloaded_file")
        file_data = file_info.get("data")
        if file_data:
            downloads_path = str(Path.home() / "Downloads" / filename)
            counter = 1
            base_path = downloads_path
            while os.path.exists(downloads_path):
                name, ext = os.path.splitext(base_path)
                downloads_path = f"{name}_{counter}{ext}"
                counter += 1
            decode_file_from_base64(file_data, downloads_path)
            global_page.pubsub.send_all(Message(user_name="System", text=f"✅ File downloaded to: {downloads_path}", message_type="system_message"))
    except Exception as e:
        global_page.pubsub.send_all(Message(user_name="System", text=f"❌ Error downloading file: {e}", message_type="system_message"))

async def chat_client(page):
    global websocket
    uri = ws_link
    try:
        async with websockets.connect(uri) as ws:
            websocket = ws
            await websocket.send(f"{unm}:joined")
            if CRYPTO_AVAILABLE and public_key_pem:
                await websocket.send(f"{unm}:__pubkey__:{unm}:{public_key_pem}")
            await listen_to_server(websocket, page)
    except Exception as e:
        page.pubsub.send_all(Message(user_name="System", text=f"Connection failed: {e}", message_type="system_message"))

def on_message(message: Message, page):
    global chat
    if not chat:
        return
        
    if message.message_type in ["chat_message", "file"]:
        m = ChatMessage(message, on_download=on_download)
    elif message.message_type == "system_message":
        m = ft.Text(message.text, italic=True, color=ft.colors.BLUE_700, size=12, selectable=True)
    elif message.message_type == "ip_message":
        m = ft.Container(
            content=ft.Text(message.text, italic=True, color=ft.colors.GREEN_700, size=12, selectable=True),
            padding=5, border_radius=5, bgcolor=ft.colors.GREEN_50,
        )
    else:
        m = ft.Text(message.text, color=ft.colors.BLACK45, size=12, selectable=True)
    
    chat.controls.append(m)
    page.update()

def update_blockchain_display(page):
    global blockchain_list, validity_status
    if not blockchain_list:
        return
    chain_data = blockchain.get_chain_data()
    blockchain_list.controls.clear()
    for block in chain_data:
        data = block['data']
        if data['type'] == 'private':
            data_text = f"🔒 Private from {data['sender']} to {data['recipient']}\nContent: {data['content']}\nSignature: {data['signature']}"
        elif data['type'] == 'file':
            file_info = data.get('file_info', {})
            data_text = f"📁 File from {data['sender']}\nFile: {file_info.get('filename', 'Unknown')} ({file_info.get('filesize', 'Unknown')})\nSignature: {data['signature']}"
        elif data['type'] == 'system':
            data_text = f"System: {data['content']}"
        else:
            data_text = f"Public from {data['sender']}\nMessage: {data['content']}\nSignature: {data['signature']}"
        
        block_card = ft.Card(
            content=ft.Container(
                content=ft.Column([
                    ft.ListTile(
                        leading=ft.Icon(ft.icons.BLOCK, color=ft.colors.BLUE),
                        title=ft.Text(f"Block #{block['index']}", weight="bold"),
                        subtitle=ft.Text(f"Hash: {block['hash']}"),
                    ),
                    ft.Divider(),
                    ft.Container(
                        content=ft.Column([
                            ft.Text(f"Previous Hash: {block['previous_hash']}", size=12),
                            ft.Text(f"Timestamp: {block['timestamp']}", size=12),
                            ft.Text(f"Nonce: {block['nonce']}", size=12),
                            ft.Text("Data:", weight="bold", size=12),
                            ft.Text(data_text, size=11, selectable=True),
                        ], spacing=8),
                        padding=10, bgcolor=ft.colors.GREY_50, border_radius=5,
                    )
                ]), padding=10, margin=5,
            ), elevation=5,
        )
        blockchain_list.controls.append(block_card)
    
    if validity_status:
        validity_status.value = f"Blockchain Status: {'✓ Valid' if blockchain.is_chain_valid() else '✗ Invalid'} | Blocks: {blockchain.get_chain_length()}"
        validity_status.color = ft.colors.GREEN if blockchain.is_chain_valid() else ft.colors.RED
    page.update()

def update_network_stats(page):
    network_data = network_viz.get_visualization_data()
    node_count = len(network_data["nodes"])
    connection_count = len(network_data["connections"]) // 2
    print(f"Network Stats: {node_count} Nodes, {connection_count} Connections")

def main(page: ft.Page):
    try:
        page.window.width = 1000
        page.window.height = 800
        page.window.min_width = 900
        page.window.min_height = 700
        page.window.title = "P2Peek - Secure P2P with IDS"
    except:
        page.window_width = 1000
        page.window_height = 800
        page.window_min_width = 900
        page.window_min_height = 700

    page.title = "P2Peek - Secure P2P with IDS"
    page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 20

    global chat, recipient_dropdown, new_message, blockchain_list, validity_status, file_picker, global_page
    global_page = page

    # File picker
    def on_file_selected(e: ft.FilePickerResultEvent):
        if e.files and len(e.files) > 0:
            file_path = e.files[0].path
            recipient = recipient_dropdown.value if recipient_dropdown else "All"
            asyncio.run(send_file(file_path, recipient, page))

    file_picker = ft.FilePicker(on_result=on_file_selected)
    page.overlay.append(file_picker)

    # Network canvas
    network_canvas = NetworkCanvas()

    # Tabs
    def change_tabs(e):
        index = e.control.selected_index
        content_area.content = tab_contents.controls[index]
        if index == 1:
            update_blockchain_display(page)
        elif index == 2:
            network_canvas.update_visualization(page)
            update_network_stats(page)
        elif index == 3:  # IDS tab
            update_ids_display()
        page.update()

    tabs = ft.Tabs(
        selected_index=0,
        on_change=change_tabs,
        tabs=[
            ft.Tab(text="💬 Chat", icon=ft.icons.CHAT),
            ft.Tab(text="⛓️ Blockchain", icon=ft.icons.LINK),
            ft.Tab(text="🌐 Network", icon=ft.icons.NETWORK_CHECK),
            ft.Tab(text="🛡️ IDS Alerts", icon=ft.icons.SECURITY),
        ],
    )

    # Chat UI
    chat = ft.ListView(expand=True, spacing=10, auto_scroll=True, padding=10)

    recipient_dropdown = ft.Dropdown(
        label="Send To",
        options=[ft.dropdown.Option("All")],
        value="All",
        width=150,
        icon=ft.icons.PERSON
    )

    # FIXED: Removed suffix icons from TextField – they now live in the Row
    new_message = ft.TextField(
        hint_text="Type your message here...",
        autofocus=True,
        shift_enter=True,
        min_lines=1, max_lines=5,
        filled=True,
        expand=True,
        on_submit=lambda e: send_message_click(e, page),
    )

    # Blockchain tab
    blockchain_list = ft.ListView(expand=True, spacing=10, padding=10)
    validity_status = ft.Text("Blockchain Status: Loading...", size=16, weight="bold")

    # IDS tab
    ids_list = ft.ListView(expand=True, spacing=5, padding=10)
    ids_status_text = ft.Text("IDS Status: Active", size=16, weight="bold", color=ft.colors.GREEN)

    def update_ids_display():
        ids_list.controls.clear()
        for timestamp, msg in reversed(alert_log[-50:]):  # show last 50
            ids_list.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Text(timestamp.strftime("%H:%M:%S"), size=10, color=ft.colors.GREY_600),
                        ft.Text(msg, selectable=True),
                    ]),
                    padding=10,
                    margin=5,
                    bgcolor=ft.colors.RED_50,
                    border_radius=5,
                )
            )
        page.update()

    # Tab contents – chat row now contains dropdown, text field, and two icons
    chat_tab_content = ft.Column([
        ft.Container(content=chat, expand=True, border_radius=10, padding=10,
                     border=ft.border.all(2, ft.colors.BLUE_100), bgcolor=ft.colors.GREY_50),
        ft.Row([
            recipient_dropdown,
            new_message,
            ft.IconButton(icon=ft.icons.ATTACH_FILE, tooltip="Attach file (max 10MB)", on_click=lambda e: pick_file(e)),
            ft.IconButton(icon=ft.icons.SEND, on_click=lambda e: send_message_click(e, page)),
        ], spacing=5, vertical_alignment=ft.CrossAxisAlignment.CENTER),
        ft.Text("💡 Click 📎 to share files (max 10MB) | Files are stored in blockchain metadata",
                size=12, color=ft.colors.GREY_600, italic=True),
    ])

    blockchain_tab_content = ft.Column([
        ft.Card(
            content=ft.Container(
                content=ft.Column([
                    ft.Row([
                        validity_status,
                        ft.ElevatedButton("Refresh", icon=ft.icons.REFRESH, on_click=lambda e: update_blockchain_display(page)),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Divider(),
                ]), padding=15,
            )
        ),
        ft.Container(content=blockchain_list, expand=True, border_radius=10, padding=10,
                     border=ft.border.all(2, ft.colors.GREEN_100)),
    ])

    network_tab_content = ft.Column([
        ft.Card(
            content=ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Text("Network Topology Visualization", size=20, weight="bold"),
                        ft.ElevatedButton("Refresh", icon=ft.icons.REFRESH, on_click=lambda e: network_canvas.update_visualization(page)),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Row([
                        ft.Container(width=20, height=20, bgcolor=ft.colors.RED_600, border_radius=10),
                        ft.Text("Server Node", weight="bold"),
                        ft.Container(width=20, height=20, bgcolor=ft.colors.GREEN_600, border_radius=10, margin=ft.margin.only(left=20)),
                        ft.Text("Client Node", weight="bold"),
                    ]),
                ]), padding=15,
            )
        ),
        network_canvas,
        ft.Text("💡 Nodes and connections update automatically when users join/leave",
                size=12, color=ft.colors.GREY_600, italic=True),
    ])

    ids_tab_content = ft.Column([
        ft.Card(
            content=ft.Container(
                content=ft.Column([
                    ft.Row([
                        ids_status_text,
                        ft.ElevatedButton("Refresh", icon=ft.icons.REFRESH, on_click=lambda e: update_ids_display()),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Divider(),
                    ft.Text(f"ML Model: {'Active' if SKLEARN_AVAILABLE and ids.model_trained else 'Rule-based only'}",
                            size=12, color=ft.colors.BLUE_700),
                ]), padding=15,
            )
        ),
        ft.Container(content=ids_list, expand=True, border_radius=10, padding=10,
                     border=ft.border.all(2, ft.colors.ORANGE_100), bgcolor=ft.colors.ORANGE_50),
    ])

    tab_contents = ft.Column(controls=[chat_tab_content, blockchain_tab_content, network_tab_content, ids_tab_content])
    content_area = ft.Container(content=tab_contents, expand=True)

    # Event handlers
    def copy_to_clipboard(e, page):
        global server_flag
        if server_flag:
            local_ip = get_local_ip()
            link = f"ws://{local_ip}:6789"
            try:
                page.set_clipboard(link)
                pyperclip.copy(link)
            except:
                pass
            page.snack_bar = ft.SnackBar(ft.Text("✅ Server link copied to clipboard!"))
            page.snack_bar.open = True
            page.update()

    def on_server_checkbox_change(e):
        global server_flag
        server_flag = join_server.value
        if server_flag:
            local_ip = get_local_ip()
            join_pass_code.value = f"ws://{local_ip}:6789"
            try:
                pyperclip.copy(join_pass_code.value)
            except:
                pass
            page.snack_bar = ft.SnackBar(ft.Text("✅ Server mode activated! Link copied to clipboard."))
            page.snack_bar.open = True
        page.update()

    def join_chat_click(e):
        global unm, room_id, ws_link, server_flag
        if not join_user_name.value.strip():
            page.snack_bar = ft.SnackBar(ft.Text("❌ Please enter a username"))
            page.snack_bar.open = True
            page.update()
            return
        if not join_pass_code.value.strip() and not server_flag:
            page.snack_bar = ft.SnackBar(ft.Text("❌ Please enter a WS Link or run as server"))
            page.snack_bar.open = True
            page.update()
            return

        unm = join_user_name.value.strip()
        room_id = join_room_id.value.strip() if join_room_id.value.strip() else "default-room"
        ws_link = join_pass_code.value.strip() if join_pass_code.value.strip() else f"ws://{get_local_ip()}:6789"

        if server_flag:
            network_viz.add_node("Server", is_server=True)
            network_canvas.update_visualization(page)
            threading.Thread(target=start_server, daemon=True).start()
            page.pubsub.send_all(Message(user_name="System", text="🚀 Starting P2P server...", message_type="system_message"))

        page.dialog.open = False
        page.update()

        def start_chat_client():
            asyncio.run(chat_client(page))

        threading.Thread(target=start_chat_client, daemon=True).start()

    def send_message_click(e, page):
        message = new_message.value.strip()
        if not message:
            return
        recipient = recipient_dropdown.value if recipient_dropdown else "All"
        if recipient == "All":
            asyncio.run(send_to_server(websocket, message, page))
        else:
            asyncio.run(send_to_server(websocket, f"@{recipient}:{message}", page))
        new_message.value = ""
        new_message.focus()
        page.update()
        if tabs.selected_index == 1:
            update_blockchain_display(page)

    def pick_file(e):
        if file_picker:
            file_picker.pick_files(allow_multiple=False)

    # Join dialog
    join_user_name = ft.TextField(label="Username", autofocus=True, on_submit=join_chat_click, icon=ft.icons.PERSON)
    join_room_id = ft.TextField(label="Room ID (Optional)", on_submit=join_chat_click, value="default-room", icon=ft.icons.GROUP)
    join_pass_code = ft.TextField(label="WS Link", on_submit=join_chat_click, hint_text="ws://ip:port", icon=ft.icons.LINK)
    join_server = ft.Checkbox(label="Run as Server (Host this chat room)", value=False, on_change=on_server_checkbox_change)

    crypto_status = ft.Text(
        f"🔐 Encryption: {'Available (RSA 512)' if CRYPTO_AVAILABLE else 'Not available (install rsa)'}",
        size=12, color=ft.colors.GREEN if CRYPTO_AVAILABLE else ft.colors.RED
    )

    ids_status_join = ft.Text(
        f"🛡️ IDS: {'AI-powered (scikit-learn)' if SKLEARN_AVAILABLE else 'Rule-based only'}",
        size=12, color=ft.colors.BLUE_700
    )

    page.dialog = ft.AlertDialog(
        open=True, modal=True,
        title=ft.Text("🚀 Join P2Peek Chat", size=20, weight="bold"),
        content=ft.Column([
            join_user_name, join_room_id, join_pass_code, join_server,
            crypto_status, ids_status_join,
            ft.Text("📁 File Sharing: Send files up to 10MB (public or private)", size=12, color=ft.colors.BLUE_700),
            ft.Text("💡 Running as server will host the chat room for others to join", size=12, color=ft.colors.GREY_600)
        ], width=350, height=350, tight=True),
        actions=[
            ft.TextButton("Cancel", on_click=lambda e: setattr(page.dialog, "open", False)),
            ft.ElevatedButton("Join Chat", icon=ft.icons.LOGIN, on_click=join_chat_click)
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )

    # Subscribe to messages
    page.pubsub.subscribe(lambda message: on_message(message, page))

    page.add(
        ft.Column([
            ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Icon(ft.icons.SECURITY, color=ft.colors.BLUE, size=30),
                        ft.Text("P2Peek - Secure P2P Communication", size=28, weight="bold", color=ft.colors.BLUE_900),
                    ], alignment=ft.MainAxisAlignment.CENTER),
                    ft.Text("Blockchain-powered P2P messaging with End-to-End Encryption, File Sharing & AI Intrusion Detection",
                           size=14, color=ft.colors.BLUE_700, text_align=ft.TextAlign.CENTER),
                ]), padding=20, margin=ft.margin.only(bottom=10), bgcolor=ft.colors.BLUE_50, border_radius=15,
            ),
            tabs,
            content_area
        ], expand=True)
    )

if __name__ == "__main__":
    print("🚀 Starting P2Peek Application...")
    print("💡 Features: P2P Chat + Blockchain + Network Visualization + End-to-End Encryption + File Sharing + AI Intrusion Detection")
    print("📱 Server: WebSocket-based P2P communication")
    print("⛓️  Blockchain: Immutable message storage (public, private, file metadata)")
    print("🔐 Encryption: RSA 512-bit (optional, install rsa)")
    print("📁 File Sharing: Send files up to 10MB (public or private)")
    print("🛡️  Intrusion Detection: AI-powered anomaly detection (scikit-learn)")
    print("🌐 Network: Real-time topology visualization")
    ft.app(target=main, assets_dir="assets")