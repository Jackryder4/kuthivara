import asyncio
import websockets
import json
import random
import math
import os

# Load words
try:
    with open('words.json', 'r') as f:
        WORDS_LIST = json.load(f)
except FileNotFoundError:
    WORDS_LIST = ["Apple", "Banana", "Car", "Dog"]

CLIENTS = {}
STATE = {
    "status": "lobby", # lobby, selecting_word, drawing, round_end, game_over
    "drawer_ws": None,
    "current_word": "",
    "word_options": [],
    "timer": 0,
    
    "total_rounds": 5,
    "current_round": 1,
    "drawer_queue": [],
    "kick_votes": {}
}

async def broadcast(message, exclude=None):
    if not CLIENTS: return
    msg_str = json.dumps(message)
    tasks = [asyncio.create_task(client.send(msg_str)) for client in list(CLIENTS.keys()) if client != exclude]
    if tasks: await asyncio.wait(tasks)

async def check_kick(target_id):
    if target_id not in STATE["kick_votes"]: return
    votes = len(STATE["kick_votes"][target_id])
    total_players = len(CLIENTS)
    
    if total_players >= 3: pass_threshold = math.ceil(total_players * (2/3))
    else: pass_threshold = 2

    if votes >= pass_threshold:
        target_ws = next((ws for ws, c in CLIENTS.items() if c["id"] == target_id), None)
        if target_ws:
            name = CLIENTS[target_ws]["name"]
            await broadcast({"type": "chat", "sender": "System", "msg": f"{name} is successfully KICKED from the game! 🔨", "color": "#ff3366"})
            await target_ws.send(json.dumps({"type": "force_disconnect"}))
            await target_ws.close()

async def send_state():
    players = [
        {"id": c["id"], "name": c["name"], "avatar": c["avatar"], 
         "score": c["score"], "isDrawer": (ws == STATE["drawer_ws"])}
        for ws, c in CLIENTS.items()
    ]
    # Sort players by score descending explicitly
    players.sort(key=lambda x: x["score"], reverse=True)
    
    drawer_name = CLIENTS[STATE["drawer_ws"]]["name"] if STATE["drawer_ws"] in CLIENTS else None
    hidden_word = "".join(["_ " if c != " " else "  " for c in list(STATE["current_word"])])
    
    await broadcast({
        "type": "state",
        "players": players,
        "status": STATE["status"],
        "timer": STATE["timer"],
        "word_hint": hidden_word if STATE["status"] == "drawing" else "",
        "drawer_name": drawer_name,
        "round": STATE["current_round"],
        "total_rounds": STATE["total_rounds"]
    })

async def game_loop():
    while True:
        if len(CLIENTS) < 2:
            if STATE["status"] != "lobby":
                STATE["status"] = "lobby"
                STATE["drawer_ws"] = None
                STATE["current_round"] = 1
                STATE["drawer_queue"] = []
                await send_state()
            await asyncio.sleep(2)
            continue
            
        if STATE["status"] == "lobby":
            if len(STATE["drawer_queue"]) == 0:
                if STATE["current_round"] > STATE["total_rounds"]:
                    # Proceed to Game Over sequence
                    STATE["status"] = "game_over"
                    STATE["timer"] = 10
                    await broadcast({"type": "chat", "sender": "System", "msg": "GAME OVER! Final Scores processing...", "color": "#ffcc00"})
                    await send_state()
                    continue
                else:
                    STATE["drawer_queue"] = list(CLIENTS.keys())
                    await broadcast({"type": "chat", "sender": "System", "msg": f"ROUND {STATE['current_round']} BEGINS! Turn order set chronologically.", "color": "#00ff66"})
            
            drawer_ws = STATE["drawer_queue"].pop(0)
            if drawer_ws not in CLIENTS: continue

            STATE["drawer_ws"] = drawer_ws
            STATE["status"] = "selecting_word"
            STATE["word_options"] = random.sample(WORDS_LIST, 3)
            STATE["timer"] = 10 # 10 SECONDS AS REQUESTED
            
            for c in CLIENTS.values():
                c["hasGuessed"] = False
                c["scored_this_turn"] = False
                c["hasRefreshed"] = False
                
            await send_state()
            await broadcast({"type": "chat", "sender": "System", "msg": f"{CLIENTS[drawer_ws]['name']} is choosing a word!", "color": "#33ccff"})
            await drawer_ws.send(json.dumps({"type": "word_choices", "words": STATE["word_options"]}))
            
        elif STATE["status"] in ["selecting_word", "drawing", "round_end", "game_over"]:
            STATE["timer"] -= 1
            if STATE["timer"] <= 0:
                if STATE["status"] == "selecting_word":
                    STATE["current_word"] = STATE["word_options"][0]
                    STATE["status"] = "drawing"
                    STATE["timer"] = 70 # 70 SECONDS AS REQUESTED
                    await broadcast({"type": "clear_canvas"})
                    await STATE["drawer_ws"].send(json.dumps({"type": "you_are_drawer", "word": STATE["current_word"]}))
                    await send_state()
                    
                elif STATE["status"] == "drawing":
                    await broadcast({"type": "chat", "sender": "System", "msg": f"Time's up! The word was: {STATE['current_word']}", "color": "#ff3366"})
                    
                    # Transition to round_end to show scoreboard popup
                    STATE["status"] = "round_end"
                    STATE["timer"] = 5 # 5 SECONDS AS REQUESTED
                    await send_state()
                    
                elif STATE["status"] == "round_end":
                    # Transition back to lobby loop to pop next drawer
                    STATE["status"] = "lobby"
                    STATE["drawer_ws"] = None
                    if len(STATE["drawer_queue"]) == 0:
                        STATE["current_round"] += 1
                    await send_state()
                    
                elif STATE["status"] == "game_over":
                    # Reset game entirely
                    STATE["status"] = "lobby"
                    STATE["drawer_ws"] = None
                    STATE["current_round"] = 1
                    STATE["drawer_queue"] = []
                    
                    # Optional: reset scores
                    for c in CLIENTS.values(): c["score"] = 0
                    await send_state()

            else:
                await broadcast({"type": "tick", "timer": STATE["timer"]})
                
        await asyncio.sleep(1)

async def handler(websocket):
    client_id = str(id(websocket))
    CLIENTS[websocket] = {"id": client_id, "name": "Player", "avatar": {}, "score": 0, "hasGuessed": False, "scored_this_turn": False, "hasRefreshed": False}

    try:
        async for message in websocket:
            data = json.loads(message)
            msg_type = data.get("type")

            if msg_type == "join":
                CLIENTS[websocket]["name"] = data["name"][:15]
                CLIENTS[websocket]["avatar"] = data.get("avatar", {})
                await broadcast({"type": "chat", "sender": "System", "msg": f"{data['name']} joined the party!", "color": "#00ff66"})
                await send_state()

            elif msg_type == "draw" or msg_type == "fill":
                if websocket == STATE["drawer_ws"] and STATE["status"] == "drawing":
                    await broadcast(data, exclude=websocket)

            elif msg_type == "clear_canvas":
                if websocket == STATE["drawer_ws"]: await broadcast(data)

            elif msg_type == "chat":
                msg = data.get("msg", "").strip()
                if not msg: continue
                
                if STATE["status"] == "drawing" and websocket != STATE["drawer_ws"]:
                    if msg.lower() == STATE["current_word"].lower():
                        if not CLIENTS[websocket]["hasGuessed"]:
                            CLIENTS[websocket]["hasGuessed"] = True
                            
                            score_awarded = int(STATE["timer"]) * 10
                            CLIENTS[websocket]["score"] += score_awarded
                            
                            drawer_ws = STATE["drawer_ws"]
                            if drawer_ws in CLIENTS:
                                CLIENTS[drawer_ws]["score"] += int(STATE["timer"]) * 5
                            
                            await broadcast({"type": "chat", "sender": "System", "msg": f"{CLIENTS[websocket]['name']} guessed the word!", "correct": True})
                            await send_state()
                            
                            all_guessed = all(c["hasGuessed"] or ws == STATE["drawer_ws"] for ws, c in CLIENTS.items())
                            if all_guessed: STATE["timer"] = 0 
                        continue

                await broadcast({
                    "type": "chat", 
                    "senderName": CLIENTS[websocket]["name"], 
                    "senderAvatar": CLIENTS[websocket]["avatar"], 
                    "msg": msg
                })

            elif msg_type == "word_selected":
                if websocket == STATE["drawer_ws"] and STATE["status"] == "selecting_word":
                    word = data.get("word")
                    if word in STATE["word_options"]:
                        STATE["current_word"] = word
                        STATE["status"] = "drawing"
                        STATE["timer"] = 70
                        await broadcast({"type": "clear_canvas"})
                        await broadcast({"type": "chat", "sender": "System", "msg": "A word has been chosen! Start guessing!", "color": "#33ccff"})
                        await send_state()
                        await websocket.send(json.dumps({"type": "you_are_drawer", "word": word}))
            
            elif msg_type == "refresh_words":
                if websocket == STATE["drawer_ws"] and STATE["status"] == "selecting_word":
                    if not CLIENTS[websocket].get("hasRefreshed", False):
                        CLIENTS[websocket]["hasRefreshed"] = True
                        STATE["word_options"] = random.sample(WORDS_LIST, 3)
                        await websocket.send(json.dumps({"type": "word_choices", "words": STATE["word_options"]}))

            elif msg_type == "kick_vote":
                target_id = data.get("target_id")
                if target_id:
                    name = CLIENTS[websocket]["name"]
                    await broadcast({"type": "chat", "sender": "System", "msg": f"{name} voted to kick a player!", "color": "#ff3366"})
                    if target_id not in STATE["kick_votes"]: STATE["kick_votes"][target_id] = set()
                    STATE["kick_votes"][target_id].add(client_id)
                    await check_kick(target_id)
            
            elif msg_type == "dislike":
                if STATE["status"] == "drawing":
                    name = CLIENTS[websocket]["name"]
                    await broadcast({"type": "chat", "sender": "System", "msg": f"{name} dislikes the drawing 👎", "color": "#ff3366"})
                    await broadcast({"type": "dislike_event"})
                    
            elif msg_type == "like_event":
                if STATE["status"] == "drawing":
                    name = CLIENTS[websocket]["name"]
                    await broadcast({"type": "chat", "sender": "System", "msg": f"{name} likes the drawing 👍", "color": "#00ff66"})
                    await broadcast({"type": "like_animation"})

    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        name = CLIENTS[websocket]["name"]
        client_id = CLIENTS[websocket]["id"]
        
        if websocket in STATE["drawer_queue"]: STATE["drawer_queue"].remove(websocket)
        del CLIENTS[websocket]
        
        for t_id in list(STATE["kick_votes"].keys()):
            if client_id in STATE["kick_votes"][t_id]:
                STATE["kick_votes"][t_id].remove(client_id)
                asyncio.create_task(check_kick(t_id))
        
        if STATE["drawer_ws"] == websocket:
            STATE["drawer_ws"] = None
            STATE["status"] = "lobby"
            
        await broadcast({"type": "chat", "sender": "System", "msg": f"{name} left.", "color": "#ff3366"})
        await send_state()

async def main():
    port = int(os.environ.get("PORT", 8765))
    asyncio.create_task(game_loop())
    async with websockets.serve(handler, "0.0.0.0", port):
        print(f"Production Server safely running on ws://0.0.0.0:{port}")
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
