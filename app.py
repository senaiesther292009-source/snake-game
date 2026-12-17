import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Jogo da Cobrinha — Mouse & Touch",
    page_icon="🐍",
    layout="centered",
)

st.title("🐍 Jogo da Cobrinha")
st.caption("Guie a cobrinha com o ponteiro do mouse no desktop ou com o dedo no touch no mobile.")

GAME_HTML = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
<style>
  * {
    box-sizing: border-box;
    user-select: none;
    -webkit-user-select: none;
    touch-action: none;
  }
  body {
    margin: 0;
    padding: 8px 0 16px;
    background: transparent;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    color: #ffffff;
  }
  .hud {
    width: 100%;
    max-width: 480px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #0f291e;
    border: 2px solid #22c55e;
    border-radius: 12px;
    padding: 10px 16px;
    margin-bottom: 10px;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.28);
  }
  .hud-item {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  .hud-label {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #86efac;
  }
  .hud-value {
    font-size: 20px;
    font-weight: 800;
    color: #ffffff;
  }
  .hud-value.speed {
    color: #fde047;
    font-size: 16px;
    line-height: 24px;
  }
  .board-wrap {
    position: relative;
    width: 100%;
    max-width: 480px;
    aspect-ratio: 1 / 1;
    border-radius: 14px;
    overflow: hidden;
    border: 3px solid #15803d;
    background: #16a34a;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.38);
  }
  canvas {
    width: 100%;
    height: 100%;
    display: block;
    cursor: crosshair;
  }
  .overlay {
    position: absolute;
    inset: 0;
    background: rgba(5, 28, 16, 0.88);
    backdrop-filter: blur(4px);
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 24px;
    gap: 14px;
  }
  .overlay.active {
    display: flex;
  }
  .overlay h2 {
    margin: 0;
    font-size: 28px;
    color: #ff3b30;
    letter-spacing: 0.03em;
    text-shadow: 0 2px 8px rgba(0, 0, 0, 0.5);
  }
  .final-score-box {
    background: #0d2b1c;
    border: 1px solid #4ade80;
    border-radius: 12px;
    padding: 12px 24px;
  }
  .final-score-label {
    font-size: 12px;
    color: #bbf7d0;
    text-transform: uppercase;
  }
  .final-score-num {
    font-size: 36px;
    font-weight: 900;
    color: #4ade80;
  }
  .btn-restart {
    background: #22c55e;
    color: #052e16;
    border: none;
    border-radius: 10px;
    padding: 12px 24px;
    font-size: 16px;
    font-weight: 800;
    cursor: pointer;
    transition: transform 0.12s ease, background 0.15s ease;
  }
  .btn-restart:hover {
    background: #4ade80;
    transform: translateY(-1px);
  }
  .btn-restart:active {
    transform: scale(0.98);
  }
  .hint {
    margin-top: 8px;
    font-size: 12px;
    color: #cbd5e1;
    text-align: center;
  }
</style>
</head>
<body>
  <div class="hud">
    <div class="hud-item">
      <span class="hud-label">Placar</span>
      <span class="hud-value" id="scoreDisplay">0</span>
    </div>
    <div class="hud-item">
      <span class="hud-label">Fruta Atual</span>
      <span class="hud-value speed" id="fruitDisplay">Maçã</span>
    </div>
    <div class="hud-item">
      <span class="hud-label">Velocidade</span>
      <span class="hud-value speed" id="speedDisplay">1.0x</span>
    </div>
  </div>

  <div class="board-wrap" id="boardWrap">
    <canvas id="gameCanvas" width="480" height="480"></canvas>

    <div class="overlay" id="gameOverOverlay">
      <h2>FIM DE JOGO</h2>
      <div class="final-score-box">
        <div class="final-score-label">Placar Final</div>
        <div class="final-score-num" id="finalScoreDisplay">0</div>
      </div>
      <button class="btn-restart" id="restartBtn" type="button">Reiniciar Jogo</button>
    </div>
  </div>

  <div class="hint">Mova o mouse ou deslize o dedo na arena para guiar a cobrinha.</div>

<script>
(() => {
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");
  const scoreEl = document.getElementById("scoreDisplay");
  const speedEl = document.getElementById("speedDisplay");
  const fruitEl = document.getElementById("fruitDisplay");
  const overlayEl = document.getElementById("gameOverOverlay");
  const finalScoreEl = document.getElementById("finalScoreDisplay");
  const restartBtn = document.getElementById("restartBtn");

  const GRID_SIZE = 24;
  const TILE_SIZE = canvas.width / GRID_SIZE;

  const INITIAL_STEP_MS = 210;
  const MIN_STEP_MS = 65;
  const SPEED_STEP_REDUCTION = 6;

  const FRUITS = [
    { id: "apple",      name: "Maçã",     color: "#ff1e1e", stroke: "#5c0000", aura: "rgba(255, 30, 30, 0.35)" },
    { id: "banana",     name: "Banana",   color: "#ffe600", stroke: "#422006", aura: "rgba(255, 230, 0, 0.35)" },
    { id: "strawberry", name: "Morango",  color: "#ff1744", stroke: "#4c0519", aura: "rgba(255, 23, 68, 0.35)" },
    { id: "grape",      name: "Uva",      color: "#a855f7", stroke: "#3b0764", aura: "rgba(168, 85, 247, 0.35)" },
    { id: "orange",     name: "Laranja",  color: "#ff7700", stroke: "#431407", aura: "rgba(255, 119, 0, 0.35)" },
    { id: "watermelon", name: "Melancia", color: "#ff2a55", stroke: "#052e16", aura: "rgba(255, 42, 85, 0.35)" },
  ];

  const DIRS = {
    UP:    { x: 0,  y: -1 },
    DOWN:  { x: 0,  y: 1  },
    LEFT:  { x: -1, y: 0  },
    RIGHT: { x: 1,  y: 0  },
  };

  let snake = [];
  let prevSnake = [];
  let dir = DIRS.RIGHT;
  let queuedDir = DIRS.RIGHT;
  let fruit = null;
  let currentFruitType = FRUITS[0];
  let score = 0;
  let stepIntervalMs = INITIAL_STEP_MS;
  let lastStepTime = 0;
  let isGameOver = false;
  let pointerPos = null;

  function cloneSnake(arr) {
    return arr.map(s => ({ x: s.x, y: s.y }));
  }

  function pickRandomFruitType(excludeId = null) {
    const candidates = FRUITS.filter(f => f.id !== excludeId);
    return candidates[Math.floor(Math.random() * candidates.length)];
  }

  function spawnFruit() {
    const occupied = new Set(snake.map(seg => `${seg.x},${seg.y}`));
    const freeCells = [];
    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        if (!occupied.has(`${x},${y}`)) {
          freeCells.push({ x, y });
        }
      }
    }
    if (freeCells.length === 0) return null;
    const cell = freeCells[Math.floor(Math.random() * freeCells.length)];
    currentFruitType = pickRandomFruitType(currentFruitType ? currentFruitType.id : null);
    fruitEl.textContent = currentFruitType.name;
    fruitEl.style.color = currentFruitType.color;
    return cell;
  }

  function updateHud() {
    scoreEl.textContent = String(score);
    const mult = (INITIAL_STEP_MS / stepIntervalMs).toFixed(1);
    speedEl.textContent = `${mult}x`;
  }

  function resetGame() {
    const midX = Math.floor(GRID_SIZE / 2);
    const midY = Math.floor(GRID_SIZE / 2);
    snake = [
      { x: midX, y: midY },
      { x: midX - 1, y: midY },
      { x: midX - 2, y: midY },
    ];
    prevSnake = cloneSnake(snake);
    dir = DIRS.RIGHT;
    queuedDir = DIRS.RIGHT;
    score = 0;
    stepIntervalMs = INITIAL_STEP_MS;
    isGameOver = false;
    pointerPos = null;
    currentFruitType = null;
    fruit = spawnFruit();
    overlayEl.classList.remove("active");
    updateHud();
    lastStepTime = performance.now();
  }

  function isOpposite(a, b) {
    return a.x + b.x === 0 && a.y + b.y === 0;
  }

  function steerTowardPointer() {
    if (!pointerPos || isGameOver || snake.length === 0) return;
    const head = snake[0];
    const headPxX = (head.x + 0.5) * TILE_SIZE;
    const headPxY = (head.y + 0.5) * TILE_SIZE;

    const dx = pointerPos.x - headPxX;
    const dy = pointerPos.y - headPxY;

    if (Math.hypot(dx, dy) < TILE_SIZE * 0.45) return;

    const candidates = [
      { vec: DIRS.RIGHT, dot: dx },
      { vec: DIRS.LEFT,  dot: -dx },
      { vec: DIRS.DOWN,  dot: dy },
      { vec: DIRS.UP,    dot: -dy },
    ].sort((a, b) => b.dot - a.dot);

    for (const c of candidates) {
      if (!isOpposite(c.vec, dir)) {
        queuedDir = c.vec;
        break;
      }
    }
  }

  function updatePointerFromClient(clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) return;
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    pointerPos = {
      x: (clientX - rect.left) * scaleX,
      y: (clientY - rect.top) * scaleY,
    };
    steerTowardPointer();
  }

  canvas.addEventListener("mousemove", (e) => {
    updatePointerFromClient(e.clientX, e.clientY);
  });
  canvas.addEventListener("mousedown", (e) => {
    updatePointerFromClient(e.clientX, e.clientY);
  });

  canvas.addEventListener("touchstart", (e) => {
    if (e.touches.length > 0) {
      updatePointerFromClient(e.touches[0].clientX, e.touches[0].clientY);
    }
  }, { passive: true });

  canvas.addEventListener("touchmove", (e) => {
    if (e.touches.length > 0) {
      e.preventDefault();
      updatePointerFromClient(e.touches[0].clientX, e.touches[0].clientY);
    }
  }, { passive: false });

  function triggerGameOver() {
    isGameOver = true;
    finalScoreEl.textContent = String(score);
    overlayEl.classList.add("active");
  }

  function step() {
    prevSnake = cloneSnake(snake);
    steerTowardPointer();

    if (!isOpposite(queuedDir, dir)) {
      dir = queuedDir;
    }

    const head = snake[0];
    const nextX = (head.x + dir.x + GRID_SIZE) % GRID_SIZE;
    const nextY = (head.y + dir.y + GRID_SIZE) % GRID_SIZE;
    const nextHead = { x: nextX, y: nextY };

    const willEat = fruit && nextHead.x === fruit.x && nextHead.y === fruit.y;
    const bodyToCheck = willEat ? snake : snake.slice(0, -1);
    const hitSelf = bodyToCheck.some(seg => seg.x === nextHead.x && seg.y === nextHead.y);

    if (hitSelf) {
      triggerGameOver();
      return;
    }

    snake.unshift(nextHead);

    if (willEat) {
      score += 1;
      stepIntervalMs = Math.max(MIN_STEP_MS, stepIntervalMs - SPEED_STEP_REDUCTION);
      fruit = spawnFruit();
      updateHud();
    } else {
      snake.pop();
    }

    while (prevSnake.length < snake.length) {
      prevSnake.push({ ...prevSnake[prevSnake.length - 1] });
    }
    if (prevSnake.length > snake.length) {
      prevSnake.length = snake.length;
    }
  }

  function drawGreenArena() {
    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        ctx.fillStyle = (x + y) % 2 === 0 ? "#16a34a" : "#15803d";
        ctx.fillRect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE);
      }
    }

    ctx.strokeStyle = "rgba(187, 247, 208, 0.16)";
    ctx.lineWidth = 1;
    for (let i = 1; i < GRID_SIZE; i++) {
      const pos = i * TILE_SIZE;
      ctx.beginPath();
      ctx.moveTo(pos, 0);
      ctx.lineTo(pos, canvas.height);
      ctx.stroke();

      ctx.beginPath();
      ctx.moveTo(0, pos);
      ctx.lineTo(canvas.width, pos);
      ctx.stroke();
    }
  }

  function drawVividFruit(cx, cy, r, typeInfo) {
    ctx.save();

    ctx.fillStyle = "rgba(0, 0, 0, 0.28)";
    ctx.beginPath();
    ctx.ellipse(cx, cy + r * 0.72, r * 0.72, r * 0.28, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = typeInfo.aura;
    ctx.beginPath();
    ctx.arc(cx, cy, r * 1.15, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = typeInfo.color;
    ctx.strokeStyle = typeInfo.stroke;
    ctx.lineWidth = 1.8;

    if (typeInfo.id === "apple") {
      ctx.beginPath();
      ctx.arc(cx - r * 0.22, cy + r * 0.08, r * 0.62, 0, Math.PI * 2);
      ctx.arc(cx + r * 0.22, cy + r * 0.08, r * 0.62, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "rgba(255, 255, 255, 0.55)";
      ctx.beginPath();
      ctx.ellipse(cx - r * 0.36, cy - r * 0.22, r * 0.16, r * 0.28, -0.4, 0, Math.PI * 2);
      ctx.fill();

      ctx.strokeStyle = "#451a03";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(cx, cy - r * 0.45);
      ctx.lineTo(cx + r * 0.08, cy - r * 0.88);
      ctx.stroke();

      ctx.fillStyle = "#22c55e";
      ctx.beginPath();
      ctx.ellipse(cx + r * 0.35, cy - r * 0.72, r * 0.32, r * 0.15, -0.4, 0, Math.PI * 2);
      ctx.fill();
    } else if (typeInfo.id === "banana") {
      ctx.beginPath();
      ctx.arc(cx + r * 0.1, cy - r * 0.25, r * 0.85, 0.35 * Math.PI, 0.95 * Math.PI);
      ctx.arc(cx + r * 0.22, cy - r * 0.42, r * 0.68, 0.92 * Math.PI, 0.38 * Math.PI, true);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "#713f12";
      ctx.beginPath();
      ctx.arc(cx - r * 0.58, cy + r * 0.22, r * 0.12, 0, Math.PI * 2);
      ctx.arc(cx + r * 0.56, cy + r * 0.28, r * 0.12, 0, Math.PI * 2);
      ctx.fill();
    } else if (typeInfo.id === "strawberry") {
      ctx.beginPath();
      ctx.moveTo(cx - r * 0.72, cy - r * 0.35);
      ctx.quadraticCurveTo(cx, cy - r * 0.55, cx + r * 0.72, cy - r * 0.35);
      ctx.quadraticCurveTo(cx + r * 0.62, cy + r * 0.45, cx, cy + r * 0.88);
      ctx.quadraticCurveTo(cx - r * 0.62, cy + r * 0.45, cx - r * 0.72, cy - r * 0.35);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "#fef08a";
      const seeds = [
        [-0.28, -0.05], [0.28, -0.05], [0, 0.12],
        [-0.22, 0.34], [0.22, 0.34], [0, 0.58]
      ];
      for (const [sx, sy] of seeds) {
        ctx.beginPath();
        ctx.arc(cx + sx * r, cy + sy * r, r * 0.075, 0, Math.PI * 2);
        ctx.fill();
      }

      ctx.fillStyle = "#16a34a";
      ctx.beginPath();
      ctx.moveTo(cx - r * 0.55, cy - r * 0.38);
      ctx.lineTo(cx, cy - r * 0.82);
      ctx.lineTo(cx + r * 0.55, cy - r * 0.38);
      ctx.lineTo(cx, cy - r * 0.22);
      ctx.closePath();
      ctx.fill();
    } else if (typeInfo.id === "grape") {
      const pts = [
        [-0.36, -0.15], [0, -0.15], [0.36, -0.15],
        [-0.2, 0.2], [0.2, 0.2], [0, 0.56]
      ];
      for (const [gx, gy] of pts) {
        ctx.beginPath();
        ctx.arc(cx + gx * r, cy + gy * r, r * 0.34, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
      ctx.strokeStyle = "#4ade80";
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      ctx.moveTo(cx, cy - r * 0.48);
      ctx.lineTo(cx + r * 0.15, cy - r * 0.82);
      ctx.stroke();
    } else if (typeInfo.id === "orange") {
      ctx.beginPath();
      ctx.arc(cx, cy + r * 0.06, r * 0.72, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "rgba(255, 255, 255, 0.45)";
      ctx.beginPath();
      ctx.ellipse(cx - r * 0.25, cy - r * 0.2, r * 0.16, r * 0.26, -0.4, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#22c55e";
      ctx.beginPath();
      ctx.ellipse(cx + r * 0.25, cy - r * 0.72, r * 0.3, r * 0.14, -0.35, 0, Math.PI * 2);
      ctx.fill();
    } else if (typeInfo.id === "watermelon") {
      ctx.fillStyle = "#15803d";
      ctx.beginPath();
      ctx.arc(cx, cy - r * 0.22, r * 0.85, 0.12 * Math.PI, 0.88 * Math.PI);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "#ff2a55";
      ctx.beginPath();
      ctx.arc(cx, cy - r * 0.22, r * 0.66, 0.14 * Math.PI, 0.86 * Math.PI);
      ctx.closePath();
      ctx.fill();

      ctx.fillStyle = "#111827";
      const melonSeeds = [[-0.28, 0.12], [0, 0.22], [0.28, 0.12], [-0.14, 0.34], [0.14, 0.34]];
      for (const [mx, my] of melonSeeds) {
        ctx.beginPath();
        ctx.arc(cx + mx * r, cy + my * r, r * 0.075, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    ctx.restore();
  }

  function interpCoord(prevVal, currVal, t) {
    if (Math.abs(currVal - prevVal) > 1) {
      return currVal;
    }
    return prevVal + (currVal - prevVal) * t;
  }

  function draw(alpha) {
    drawGreenArena();

    if (pointerPos && !isGameOver) {
      ctx.save();
      ctx.strokeStyle = "#fef08a";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(pointerPos.x, pointerPos.y, 9, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }

    if (fruit && currentFruitType) {
      const cx = (fruit.x + 0.5) * TILE_SIZE;
      const cy = (fruit.y + 0.5) * TILE_SIZE;
      drawVividFruit(cx, cy, TILE_SIZE * 0.48, currentFruitType);
    }

    const t = isGameOver ? 1 : Math.max(0, Math.min(1, alpha));

    for (let i = snake.length - 1; i >= 0; i--) {
      const seg = snake[i];
      const prev = prevSnake[i] || seg;
      const ix = interpCoord(prev.x, seg.x, t);
      const iy = interpCoord(prev.y, seg.y, t);

      const x = ix * TILE_SIZE + 1.5;
      const y = iy * TILE_SIZE + 1.5;
      const size = TILE_SIZE - 3;
      const radius = i === 0 ? 7 : 5;

      ctx.fillStyle = i === 0 ? "#b45309" : (i % 2 === 0 ? "#92400e" : "#78350f");
      ctx.strokeStyle = "#451a03";
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.roundRect(x, y, size, size, radius);
      ctx.fill();
      ctx.stroke();

      if (i === 0) {
        ctx.fillStyle = "#fef3c7";
        const eyeOffset = TILE_SIZE * 0.22;
        const cx = (ix + 0.5) * TILE_SIZE;
        const cy = (iy + 0.5) * TILE_SIZE;
        ctx.beginPath();
        ctx.arc(cx - eyeOffset * 0.7, cy - eyeOffset * 0.5, 2.2, 0, Math.PI * 2);
        ctx.arc(cx + eyeOffset * 0.7, cy - eyeOffset * 0.5, 2.2, 0, Math.PI * 2);
        ctx.fill();
      }
    }
  }

  function loop(now) {
    if (!isGameOver && now - lastStepTime >= stepIntervalMs) {
      lastStepTime = now;
      step();
    }
    const alpha = (now - lastStepTime) / stepIntervalMs;
    draw(alpha);
    requestAnimationFrame(loop);
  }

  restartBtn.addEventListener("click", resetGame);

  resetGame();
  requestAnimationFrame(loop);
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=620, scrolling=False)
