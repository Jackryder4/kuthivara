const layerData = {
    cores: ["shape-hexagon", "shape-circle", "shape-square", "shape-diamond"],
    symbols: ["😀", "😂", "😎", "💀", "👽", "🦄", "🦊", "🤡", "🤖", "🤠", "🧟", "🚀"],
    orbits: ["orbit-rings", "orbit-satellites", "orbit-halo", "orbit-none"]
};

let myAvatar = { core: "shape-hexagon", aura: "aura-none", symbol: "😀", orbit: "orbit-rings", color: "#00ff66" };

function renderAvatarHTML(cfg, size = "40px") {
    if (!cfg || typeof cfg === "string") return `<div>${cfg||'❓'}</div>`;
    return `<div class="custom-avatar" style="--avatar-color: ${cfg.color}; width: ${size}; height: ${size}; --avatar-size: ${size};">
        <div class="avatar-core ${cfg.core}"></div>
        <div class="avatar-orbit ${cfg.orbit}"></div>
        <div class="avatar-symbol">${cfg.symbol}</div>
    </div>`;
}

function updateBuilderPreview() {
    document.getElementById("avatar-preview").innerHTML = renderAvatarHTML(myAvatar, "70px");
}
updateBuilderPreview();

document.getElementById("btn-core").addEventListener("click", () => {
    let i = layerData.cores.indexOf(myAvatar.core);
    myAvatar.core = layerData.cores[(i + 1) % layerData.cores.length];
    updateBuilderPreview();
});
document.getElementById("btn-symbol").addEventListener("click", () => {
    let i = layerData.symbols.indexOf(myAvatar.symbol);
    myAvatar.symbol = layerData.symbols[(i + 1) % layerData.symbols.length];
    updateBuilderPreview();
});
document.getElementById("btn-orbit").addEventListener("click", () => {
    let i = layerData.orbits.indexOf(myAvatar.orbit);
    myAvatar.orbit = layerData.orbits[(i + 1) % layerData.orbits.length];
    updateBuilderPreview();
});
document.getElementById("avatar-color-picker").addEventListener("input", (e) => {
    myAvatar.color = e.target.value;
    updateBuilderPreview();
});

// Theme Selectors
let isNeonMode = true; 
const themeOptions = document.querySelectorAll(".theme-option");
themeOptions.forEach(opt => {
    opt.addEventListener("click", () => {
        themeOptions.forEach(o => o.classList.remove("active-theme"));
        opt.classList.add("active-theme");
        
        isNeonMode = opt.dataset.mode === "neon";
        if (isNeonMode) {
            document.body.classList.remove("theme-whiteboard");
            document.body.classList.add("theme-neon");
        } else {
            document.body.classList.remove("theme-neon");
            document.body.classList.add("theme-whiteboard");
        }
    });
});

let ws;
let isDrawer = false;
let isConnected = false;
let myClientId = null;

document.getElementById("join-btn").addEventListener("click", () => {
    const name = document.getElementById("player-name").value.trim();
    if (name.length < 3) {
        alert("Your name must be at least 3 characters long!");
        return;
    }
    document.getElementById("lobby-screen").classList.remove("active");
    document.getElementById("game-screen").classList.add("active");
    
    // Scale canvas to wrapper properly
    const wrapper = document.querySelector('.canvas-wrapper');
    canvas.width = wrapper.clientWidth;
    canvas.height = wrapper.clientHeight;
    
    // Handle Window Resizing gracefully
    window.addEventListener('resize', () => {
        if (!isDrawer) return; // Prevent guessers from casually destroying their board view, though stretching happens
        canvas.width = wrapper.clientWidth;
        canvas.height = wrapper.clientHeight;
        clearCanvas();
        if(ws && ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({ type: "clear_canvas" }));
        }
    });

    clearCanvas();
    connectWebSocket(name, myAvatar);
});

// --- DISLIKE EFFECTS ---
document.getElementById("dislike-btn").addEventListener("click", () => {
    if(ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ type: "dislike" }));
    }
});

document.getElementById("like-btn").addEventListener("click", () => {
    if(ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ type: "like_event" }));
    }
});

function playLikeAnimation() {
    const layer = document.getElementById("animation-layer");
    const emote = document.createElement("div");
    emote.className = "emote-pop";
    emote.innerText = "👍";
    
    const randomX = Math.floor(Math.random() * 60) + 20; 
    emote.style.left = `${randomX}%`;
    emote.style.bottom = "30%";
    
    layer.appendChild(emote);
    setTimeout(() => { layer.removeChild(emote); }, 2000);
}

function playDislikeAnimation() {
    const layer = document.getElementById("animation-layer");
    const emote = document.createElement("div");
    emote.className = "emote-pop";
    emote.innerText = "👎";
    
    // Randomize horizontal position 20% to 80%
    const randomX = Math.floor(Math.random() * 60) + 20; 
    emote.style.left = `${randomX}%`;
    emote.style.bottom = "30%";
    
    layer.appendChild(emote);
    setTimeout(() => { layer.removeChild(emote); }, 2000);
}


// If you host your Python server on Render or Koyeb, paste the wss:// URL here.
// Example: const WS_URL = "wss://kuthivara.onrender.com";
const WS_URL = "ws://localhost:8765";

// --- CANVAS, TOOLS & GLOW LOGIC ---
const canvas = document.getElementById("game-canvas");
const ctx = canvas.getContext("2d");
let drawing = false;
let color = "#ffffff";
let brushSize = 5;
let toolMode = "DRAW"; // DRAW, ERASE, FILL

function getBgColor() { return isNeonMode ? "#111111" : "#ffffff"; }

function clearCanvas() {
    ctx.shadowBlur = 0;
    ctx.fillStyle = getBgColor();
    ctx.fillRect(0, 0, canvas.width, canvas.height);
}

// Setup Tools
let currentSlotIndex = 0;
const customSlots = document.querySelectorAll(".custom-slot");

function bindColorDot(dot) {
    if (dot.classList.contains("empty-slot")) return;
    dot.onclick = () => {
        document.querySelectorAll(".color-dot").forEach(d => d.classList.remove("active"));
        dot.classList.add("active");
        color = dot.dataset.color;
        if(toolMode === "ERASE") switchTool("DRAW"); // clicking color turns off eraser
    };
}
const colorDots = document.querySelectorAll(".color-dot");
colorDots.forEach(bindColorDot);

document.getElementById("custom-color-picker").addEventListener("input", (e) => {
    const hex = e.target.value;
    
    // Assign to rolling slot
    const slot = customSlots[currentSlotIndex];
    slot.style.background = hex;
    slot.dataset.color = hex;
    slot.classList.remove("empty-slot");
    bindColorDot(slot);
    
    // Select it
    slot.onclick();
    
    currentSlotIndex = (currentSlotIndex + 1) % customSlots.length;
});

document.getElementById("brush-size").addEventListener("input", (e) => {
    brushSize = e.target.value;
});

const btnDraw = document.getElementById("draw-btn");
const btnEraser = document.getElementById("eraser-btn");
const btnFill = document.getElementById("fill-btn");
const btnClear = document.getElementById("clear-btn");

function switchTool(mode) {
    toolMode = mode;
    btnDraw.classList.remove("active");
    btnEraser.classList.remove("active");
    btnFill.classList.remove("active");
    
    if (mode === "DRAW") btnDraw.classList.add("active");
    else if (mode === "ERASE") btnEraser.classList.add("active");
    else if (mode === "FILL") btnFill.classList.add("active");
}

btnDraw.addEventListener("click", () => switchTool("DRAW"));
btnEraser.addEventListener("click", () => switchTool("ERASE"));
btnFill.addEventListener("click", () => switchTool("FILL"));

btnClear.addEventListener("click", () => {
    if(!isDrawer) return;
    clearCanvas();
    if(ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ type: "clear_canvas" }));
    }
});

// Calculate responsive scaling
function getPos(e) {
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    let clientX = e.clientX;
    let clientY = e.clientY;
    
    if(e.touches && e.touches.length > 0) {
        clientX = e.touches[0].clientX;
        clientY = e.touches[0].clientY;
    }
    return {
        x: (clientX - rect.left) * scaleX,
        y: (clientY - rect.top) * scaleY
    };
}

let lastPos = null;

const startDrawOrFill = (e) => {
    if (!isDrawer) return;
    e.preventDefault();
    const pos = getPos(e);
    
    if (toolMode === "FILL") {
        let actualColor = toolMode === "ERASE" ? getBgColor() : color;
        // Make white show on whiteboard
        if (!isNeonMode && actualColor.toLowerCase() === "#ffffff" && toolMode !== "ERASE") {
            actualColor = "#000000";
        }
        
        floodFill(ctx, pos.x, pos.y, actualColor);
        
        if(ws && ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({ type: "fill", x: pos.x, y: pos.y, color: actualColor }));
        }
        return; // Don't start stroke logic
    }
    
    // Draw / Erase Mode
    drawing = true;
    lastPos = pos;
};

const drawStep = (e) => {
    if (!drawing || !isDrawer || toolMode === "FILL") return;
    e.preventDefault();
    const pos = getPos(e);
    
    // Determine actual color based on theme and tool
    let actualColor = toolMode === "ERASE" ? getBgColor() : color;
    
    // In whiteboard mode, force pure white to be black so we can see the strokes!
    if (!isNeonMode && actualColor.toLowerCase() === "#ffffff" && toolMode !== "ERASE") {
        actualColor = "#000000";
    }
    
    renderStroke(lastPos.x, lastPos.y, pos.x, pos.y, actualColor, brushSize, toolMode === "ERASE");

    if(ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({
            type: "draw",
            x0: lastPos.x, y0: lastPos.y,
            x1: pos.x, y1: pos.y,
            color: actualColor,
            size: brushSize,
            isEraser: toolMode === "ERASE"
        }));
    }
    lastPos = pos;
};

const endDraw = () => { drawing = false; };

canvas.addEventListener("mousedown", startDrawOrFill);
canvas.addEventListener("mousemove", drawStep);
canvas.addEventListener("mouseup", endDraw);
canvas.addEventListener("mouseout", endDraw);

canvas.addEventListener("touchstart", startDrawOrFill, {passive: false});
canvas.addEventListener("touchmove", drawStep, {passive: false});
canvas.addEventListener("touchend", endDraw);

function renderStroke(x0, y0, x1, y1, c, s, isEraserEvent) {
    ctx.beginPath();
    ctx.moveTo(x0, y0);
    ctx.lineTo(x1, y1);
    ctx.strokeStyle = c;
    ctx.lineWidth = s;
    ctx.lineCap = "round";
    
    // NEON GLOW LOGIC 
    if (isNeonMode && !isEraserEvent) {
        ctx.shadowBlur = Math.max(10, s * 2);
        ctx.shadowColor = c;
    } else {
        ctx.shadowBlur = 0; 
    }
    ctx.stroke();
    ctx.shadowBlur = 0; // reset
}

// Flood Fill Algorithm (BFS)
function hexToRgb(hex) {
    // Handle short codes or raw
    hex = hex.replace('#', '');
    if(hex.length === 3) hex = hex.split('').map(x => x+x).join('');
    const r = parseInt(hex.slice(0, 2), 16);
    const g = parseInt(hex.slice(2, 4), 16);
    const b = parseInt(hex.slice(4, 6), 16);
    return [r, g, b, 255];
}

function floodFill(context, x, y, hexColor) {
    const w = context.canvas.width;
    const h = context.canvas.height;
    const imgData = context.getImageData(0, 0, w, h);
    const data = imgData.data;
    
    let sx = Math.floor(x);
    let sy = Math.floor(y);
    if (sx < 0 || sx >= w || sy < 0 || sy >= h) return;
    
    const startIndex = (sy * w + sx) * 4;
    const startR = data[startIndex];
    const startG = data[startIndex + 1];
    const startB = data[startIndex + 2];
    
    const targetColor = hexToRgb(hexColor);
    
    // If clicking same color, abort
    if (Math.abs(startR - targetColor[0]) < 5 && 
        Math.abs(startG - targetColor[1]) < 5 && 
        Math.abs(startB - targetColor[2]) < 5) return;
    
    // Tolerance checking for smooth Neon edges
    function colorMatch(idx) {
        const dr = data[idx] - startR;
        const dg = data[idx+1] - startG;
        const db = data[idx+2] - startB;
        // high tolerance to overtake shadow blurring
        return (dr*dr + dg*dg + db*db) < 4000; 
    }
    
    let pixelStack = [[sx, sy]];
    
    while(pixelStack.length) {
        let newPos = pixelStack.pop();
        let px = newPos[0];
        let py = newPos[1];
        
        let pixelPos = (py * w + px) * 4;
        while(py-- >= 0 && colorMatch(pixelPos)) {
            pixelPos -= w * 4;
        }
        pixelPos += w * 4;
        ++py;
        let reachLeft = false;
        let reachRight = false;
        
        while(py++ < h - 1 && colorMatch(pixelPos)) {
            data[pixelPos] = targetColor[0];
            data[pixelPos+1] = targetColor[1];
            data[pixelPos+2] = targetColor[2];
            data[pixelPos+3] = 255;
            
            if(px > 0) {
                if(colorMatch(pixelPos - 4)) {
                    if(!reachLeft) { pixelStack.push([px - 1, py]); reachLeft = true; }
                } else if(reachLeft) { reachLeft = false; }
            }
            if(px < w - 1) {
                if(colorMatch(pixelPos + 4)) {
                    if(!reachRight) { pixelStack.push([px + 1, py]); reachRight = true; }
                } else if(reachRight) { reachRight = false; }
            }
            pixelPos += w * 4;
        }
    }
    context.putImageData(imgData, 0, 0);
}

// --- WEBSOCKET EVENT HANDLING ---
const chatLog = document.getElementById("chat-messages");
const chatForm = document.getElementById("chat-form");
const chatInput = document.getElementById("chat-input");
const playerList = document.getElementById("player-list");
const wordDisplay = document.getElementById("word-display");
const timerDisplay = document.getElementById("timer-display");
const statusDisplay = document.getElementById("status-display");
const roundDisplay = document.getElementById("round-display");
const overlay = document.getElementById("word-selector-overlay");
const wordOptions = document.getElementById("word-options");
const btnRefreshWords = document.getElementById("refresh-words-btn");
const scoreboardOverlay = document.getElementById("scoreboard-overlay");
const scoreboardTitle = document.getElementById("scoreboard-title");
const scoreboardList = document.getElementById("scoreboard-list");

btnRefreshWords.addEventListener("click", () => {
    if(ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ type: "refresh_words" }));
        btnRefreshWords.style.display = "none";
    }
});

chatForm.addEventListener("submit", (e) => {
    e.preventDefault();
    if(!isConnected) return;
    const msg = chatInput.value.trim();
    if(msg) {
        ws.send(JSON.stringify({ type: "chat", msg }));
        chatInput.value = "";
    }
});

function connectWebSocket(name, avatar) {
    ws = new WebSocket(WS_URL);
    
    ws.onopen = () => {
        isConnected = true;
        ws.send(JSON.stringify({ type: "join", name, avatar }));
    };

    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        
        switch(data.type) {
            case "force_disconnect":
                // Client was kicked!
                document.body.innerHTML = `
                    <div style="height: 100vh; display: flex; align-items: center; justify-content: center; background: #111; color: #ff3366; font-family: 'Outfit', sans-serif;">
                        <h1 style="text-align: center; text-shadow: 0 0 10px #ff3366; padding:0 20px;">YOU HAVE BEEN KICKED OUT OF THE ROOM 🔨</h1>
                    </div>
                `;
                ws.close();
                break;
                
            case "state":
                updatePlayers(data.players);
                roundDisplay.innerText = `Round ${data.round} / ${data.total_rounds}`;
                
                scoreboardOverlay.classList.add("hidden");
                
                if (data.status === "lobby") {
                    statusDisplay.innerText = "Waiting for more players...";
                    wordDisplay.innerText = "_ _ _ _";
                }
                else if (data.status === "selecting_word") {
                    statusDisplay.innerText = `${data.drawer_name} is selecting a word...`;
                }
                else if (data.status === "drawing") {
                    statusDisplay.innerText = `${data.drawer_name} is drawing!`;
                    wordDisplay.innerText = isDrawer ? wordDisplay.innerText : data.word_hint;
                }
                else if (data.status === "round_end" || data.status === "game_over") {
                    scoreboardOverlay.classList.remove("hidden");
                    scoreboardTitle.innerText = data.status === "game_over" ? "FINAL LEADERBOARD 🏆" : "ROUND STANDINGS";
                    statusDisplay.innerText = "Processing Scores...";
                    wordDisplay.innerText = "";
                    
                    scoreboardList.innerHTML = data.players.map((p, i) => `
                        <div class="score-line ${i === 0 ? 'rank-1' : ''}">
                            <div style="display:flex; align-items:center; gap:8px;">#${i+1} ${renderAvatarHTML(p.avatar, "30px")} ${p.name}</div>
                            <div>${p.score}</div>
                        </div>
                    `).join("");
                }
                
                document.getElementById("online-count").innerText = data.players.length;
                break;
                
            case "tick":
                timerDisplay.innerText = `${data.timer}s`;
                break;
                
            case "chat":
                appendChat(data);
                break;
                
            case "draw":
                renderStroke(data.x0, data.y0, data.x1, data.y1, data.color, data.size, data.isEraser);
                break;
                
            case "fill":
                floodFill(ctx, data.x, data.y, data.color);
                break;
                
            case "clear_canvas":
                clearCanvas();
                break;
                
            case "word_choices":
                isDrawer = true;
                overlay.classList.remove("hidden");
                btnRefreshWords.style.display = "inline-block";
                wordOptions.innerHTML = "";
                data.words.forEach(w => {
                    const btn = document.createElement("button");
                    btn.className = "word-btn";
                    btn.innerText = w;
                    btn.onclick = () => {
                        overlay.classList.add("hidden");
                        ws.send(JSON.stringify({ type: "word_selected", word: w }));
                    };
                    wordOptions.appendChild(btn);
                });
                break;
                
            case "you_are_drawer":
                wordDisplay.innerText = data.word.split('').join(' ');
                break;
                
            case "like_animation":
                playLikeAnimation();
                break;
                
            case "dislike_event":
                playDislikeAnimation();
                break;
        }
    };
}

function updatePlayers(players) {
    const nameStr = document.getElementById("player-name").value.trim() || "Player";
    
    // Attempt to map identity
    const me = players.find(p => p.name === nameStr);
    if(me) {
        isDrawer = me.isDrawer;
        myClientId = me.id;
    }

    document.querySelector(".tools-panel").style.opacity = isDrawer ? "1" : "0.3";
    document.querySelector(".tools-panel").style.pointerEvents = isDrawer ? "auto" : "none";

    playerList.innerHTML = players.map(p => `
        <div class="player-item ${p.isDrawer ? 'is-drawer' : ''}">
            <div class="p-info">
                <span style="display:flex; align-items:center; justify-content:center;">${renderAvatarHTML(p.avatar, "25px")}</span>
                ${p.name} 
                ${p.id !== myClientId ? `<button class="kick-btn" onclick="voteKick('${p.id}')">KICK</button>` : ''}
            </div>
            <div class="p-score">${p.score}</div>
        </div>
    `).join("");
}

// Global hook for the inline kick onclick
window.voteKick = function(targetId) {
    if(ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ type: "kick_vote", target_id: targetId }));
        alert("Vote to Kick submitted.");
    }
};

function appendChat(data) {
    const div = document.createElement("div");
    div.className = `chat-msg ${data.correct ? 'msg-sys' : 'msg-guess'}`;
    
    const isSys = data.senderName === "System" || data.sender === "System";
    
    if (isSys || !data.senderName) {
        div.innerHTML = `<span style="color:${data.color || 'var(--neon-green)'}">${data.msg}</span>`;
    } else {
        let avatarDOM = data.senderAvatar ? renderAvatarHTML(data.senderAvatar, "20px") : "";
        div.innerHTML = `<span style="display:inline-flex; align-items:center; gap:4px;"><span class="name" style="color: ${data.color || 'var(--text-color)'}">${avatarDOM} ${data.senderName}:</span> <span class="text">${data.msg}</span></span>`;
    }
    chatLog.appendChild(div);
    chatLog.scrollTop = chatLog.scrollHeight;
}
