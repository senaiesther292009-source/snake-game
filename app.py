import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Jogo da Cobrinha — Mouse & Touch",
    page_icon="🐍",
    layout="centered",
)

st.title("🐍 Jogo da Cobrinha")
st.caption("Guie a cobrinha livremente em 360° com o mouse no desktop ou com o dedo no mobile.")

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
    border-radius: 14px;
    padding: 10px 18px;
    margin-bottom: 10px;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.28);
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
    border-radius: 16px;
    overflow: hidden;
    border: 3px solid #15803d;
    background: #16a34a;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.38);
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
    backdrop-filter: blur(5px);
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
    <canvas id="gameCanvas"></canvas>

    <div class="overlay" id="gameOverOverlay">
      <h2>FIM DE JOGO</h2>
      <div class="final-score-box">
        <div class="final-score-label">Placar Final</div>
        <div class="final-score-num" id="finalScoreDisplay">0</div>
      </div>
      <button class="btn-restart" id="restartBtn" type="button">Reiniciar Jogo</button>
    </div>
  </div>

  <div class="hint">Mova o mouse ou deslize o dedo na arena para guiar a cobrinha em qualquer direção.</div>

<script>
(() => {
  const boardWrap = document.getElementById("boardWrap");
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");
  const scoreEl = document.getElementById("scoreDisplay");
  const speedEl = document.getElementById("speedDisplay");
  const fruitEl = document.getElementById("fruitDisplay");
  const overlayEl = document.getElementById("gameOverOverlay");
  const finalScoreEl = document.getElementById("finalScoreDisplay");
  const restartBtn = document.getElementById("restartBtn");

  const LOGICAL_SIZE = 480;
  const GRID_TILES = 16;
  const TILE_SIZE = LOGICAL_SIZE / GRID_TILES;

  // Parâmetros de movimento livre em 360°
  const BODY_RADIUS = 8.5;
  const SEGMENT_DIST = 4.2;      // distância entre pontos do corpo
  const INITIAL_LENGTH = 14;     // quantidade inicial de pontos
  const GROW_PER_FRUIT = 5;      // pontos adicionados por fruta
  const INITIAL_SPEED = 115;     // px/segundo (lento no início)
  const SPEED_INCREMENT = 9;     // aumento por fruta
  const MAX_SPEED = 310;
  const TURN_RATE = 7.5;         // suavidade da curva (rad/s)

  const FRUITS = [
    { id: "apple",      name: "Maçã",     color: "#ff2d2d", stroke: "#5c0000", aura: "rgba(255, 45, 45, 0.30)" },
    { id: "banana",     name: "Banana",   color: "#ffe600", stroke: "#422006", aura: "rgba(255, 230, 0, 0.30)" },
    { id: "strawberry", name: "Morango",  color: "#ff1744", stroke: "#4c0519", aura: "rgba(255, 23, 68, 0.30)" },
    { id: "grape",      name: "Uva",      color: "#a855f7", stroke: "#3b0764", aura: "rgba(168, 85, 247, 0.30)" },
    { id: "orange",     name: "Laranja",  color: "#ff7a00", stroke: "#431407", aura: "rgba(255, 122, 0, 0.30)" },
    { id: "watermelon", name: "Melancia", color: "#ff2a55", stroke: "#052e16", aura: "rgba(255, 42, 85, 0.30)" },
  ];

  let body = [];          // [{ x, y }, ...] do head (0) até a cauda
  let targetLength = INITIAL_LENGTH;
  let angle = 0;          // radianos
  let speed = INITIAL_SPEED;
  let fruit = null;
  let currentFruitType = FRUITS[0];
  let score = 0;
  let isGameOver = false;
  let pointerPos = null;
  let lastFrameTime = 0;

  function setupCanvasResolution() {
    const dpr = Math.max(window.devicePixelRatio || 1, 2);
    const rect = boardWrap.getBoundingClientRect();
    const cssSize = Math.max(300, Math.min(rect.width || LOGICAL_SIZE, LOGICAL_SIZE));
    canvas.width = Math.round(cssSize * dpr);
    canvas.height = Math.round(cssSize * dpr);
    const scale = (cssSize * dpr) / LOGICAL_SIZE;
    ctx.setTransform(scale, 0, 0, scale, 0, 0);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
  }

  function pickRandomFruitType(excludeId = null) {
    const candidates = FRUITS.filter(f => f.id !== excludeId);
    return candidates[Math.floor(Math.random() * candidates.length)];
  }

  function spawnFruit() {
    const margin = 28;
    let fx = LOGICAL_SIZE / 2;
    let fy = LOGICAL_SIZE / 2;

    for (let attempt = 0; attempt < 60; attempt++) {
      const cx = margin + Math.random() * (LOGICAL_SIZE - margin * 2);
      const cy = margin + Math.random() * (LOGICAL_SIZE - margin * 2);
      const tooClose = body.some(p => Math.hypot(p.x - cx, p.y - cy) < BODY_RADIUS * 3.2);
      if (!tooClose) {
        fx = cx;
        fy = cy;
        break;
      }
    }

    currentFruitType = pickRandomFruitType(currentFruitType ? currentFruitType.id : null);
    fruitEl.textContent = currentFruitType.name;
    fruitEl.style.color = currentFruitType.color;
    return { x: fx, y: fy, r: 10.5 };
  }

  function updateHud() {
    scoreEl.textContent = String(score);
    speedEl.textContent = `${(speed / INITIAL_SPEED).toFixed(1)}x`;
  }

  function resetGame() {
    const startX = LOGICAL_SIZE * 0.5;
    const startY = LOGICAL_SIZE * 0.5;
    angle = 0;
    speed = INITIAL_SPEED;
    score = 0;
    isGameOver = false;
    pointerPos = null;
    targetLength = INITIAL_LENGTH;
    body = [];

    for (let i = 0; i < INITIAL_LENGTH; i++) {
      body.push({ x: startX - i * SEGMENT_DIST, y: startY });
    }

    currentFruitType = null;
    fruit = spawnFruit();
    overlayEl.classList.remove("active");
    updateHud();
    lastFrameTime = performance.now();
  }

  function normalizeAngle(a) {
    while (a > Math.PI) a -= Math.PI * 2;
    while (a < -Math.PI) a += Math.PI * 2;
    return a;
  }

  function updatePointerFromClient(clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) return;
    pointerPos = {
      x: ((clientX - rect.left) / rect.width) * LOGICAL_SIZE,
      y: ((clientY - rect.top) / rect.height) * LOGICAL_SIZE,
    };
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

  function update(dt) {
    if (isGameOver || body.length === 0) return;

    const head = body[0];

    // Gira suavemente na direção do mouse / touch (360° livre)
    if (pointerPos) {
      let dx = pointerPos.x - head.x;
      let dy = pointerPos.y - head.y;
      if (Math.hypot(dx, dy) > 8) {
        const desiredAngle = Math.atan2(dy, dx);
        const diff = normalizeAngle(desiredAngle - angle);
        const maxTurn = TURN_RATE * dt;
        angle += Math.max(-maxTurn, Math.min(maxTurn, diff));
      }
    }

    // Move a cabeça livremente e aplica wrap-around nas bordas
    let nx = head.x + Math.cos(angle) * speed * dt;
    let ny = head.y + Math.sin(angle) * speed * dt;

    if (nx < 0) nx += LOGICAL_SIZE;
    if (nx >= LOGICAL_SIZE) nx -= LOGICAL_SIZE;
    if (ny < 0) ny += LOGICAL_SIZE;
    if (ny >= LOGICAL_SIZE) ny -= LOGICAL_SIZE;

    // Atualiza trilha do corpo mantendo espaçamento uniforme
    const movedDist = Math.hypot(
      Math.abs(nx - head.x) > LOGICAL_SIZE / 2 ? 0 : nx - head.x,
      Math.abs(ny - head.y) > LOGICAL_SIZE / 2 ? 0 : ny - head.y
    );

    if (movedDist >= SEGMENT_DIST * 0.65) {
      body.unshift({ x: nx, y: ny });
      while (body.length > targetLength) {
        body.pop();
      }
    } else {
      body[0].x = nx;
      body[0].y = ny;
    }

    // Checa se comeu a fruta
    if (fruit) {
      const fdx = body[0].x - fruit.x;
      const fdy = body[0].y - fruit.y;
      if (Math.hypot(fdx, fdy) < BODY_RADIUS + fruit.r) {
        score += 1;
        targetLength += GROW_PER_FRUIT;
        speed = Math.min(MAX_SPEED, speed + SPEED_INCREMENT);
        fruit = spawnFruit();
        updateHud();
      }
    }

    // Checa auto-colisão (ignora os primeiros segmentos do pescoço)
    const skipSegments = 12;
    const hitDist = BODY_RADIUS * 1.45;
    for (let i = skipSegments; i < body.length; i++) {
      const seg = body[i];
      if (Math.hypot(body[0].x - seg.x, body[0].y - seg.y) < hitDist) {
        triggerGameOver();
        break;
      }
    }
  }

  function drawGreenArena() {
    const grad = ctx.createRadialGradient(
      LOGICAL_SIZE / 2, LOGICAL_SIZE / 2, 40,
      LOGICAL_SIZE / 2, LOGICAL_SIZE / 2, LOGICAL_SIZE * 0.72
    );
    grad.addColorStop(0, "#1ea853");
    grad.addColorStop(1, "#137a3a");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, LOGICAL_SIZE, LOGICAL_SIZE);

    for (let y = 0; y < GRID_TILES; y++) {
      for (let x = 0; x < GRID_TILES; x++) {
        if ((x + y) % 2 === 0) {
          ctx.fillStyle = "rgba(255, 255, 255, 0.045)";
          ctx.fillRect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE);
        }
      }
    }
  }

  function drawVividFruit(cx, cy, r, typeInfo) {
    ctx.save();

    ctx.fillStyle = "rgba(0, 0, 0, 0.24)";
    ctx.beginPath();
    ctx.ellipse(cx, cy + r * 0.72, r * 0.7, r * 0.25, 0, 0, Math.PI * 2);
    ctx.fill();

    const aura = ctx.createRadialGradient(cx, cy, r * 0.2, cx, cy, r * 1.4);
    aura.addColorStop(0, typeInfo.aura);
    aura.addColorStop(1, "rgba(0, 0, 0, 0)");
    ctx.fillStyle = aura;
    ctx.beginPath();
    ctx.arc(cx, cy, r * 1.4, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = typeInfo.color;
    ctx.strokeStyle = typeInfo.stroke;
    ctx.lineWidth = 1.6;
    ctx.lineJoin = "round";
    ctx.lineCap = "round";

    if (typeInfo.id === "apple") {
      ctx.beginPath();
      ctx.arc(cx - r * 0.22, cy + r * 0.08, r * 0.62, 0, Math.PI * 2);
      ctx.arc(cx + r * 0.22, cy + r * 0.08, r * 0.62, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "rgba(255, 255, 255, 0.55)";
      ctx.beginPath();
      ctx.ellipse(cx - r * 0.34, cy - r * 0.2, r * 0.16, r * 0.26, -0.4, 0, Math.PI * 2);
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

  function buildRuns(points) {
    const runs = [];
    let currentRun = [];
    for (let i = 0; i < points.length; i++) {
      const p = points[i];
      if (currentRun.length > 0) {
        const last = currentRun[currentRun.length - 1];
        if (Math.hypot(p.x - last.x, p.y - last.y) > LOGICAL_SIZE * 0.4) {
          runs.push(currentRun);
          currentRun = [];
        }
      }
      currentRun.push(p);
    }
    if (currentRun.length > 0) runs.push(currentRun);
    return runs;
  }

  function strokeRuns(runs) {
    for (const run of runs) {
      if (run.length < 2) continue;
      ctx.beginPath();
      ctx.moveTo(run[0].x, run[0].y);
      for (let i = 1; i < run.length; i++) {
        ctx.lineTo(run[i].x, run[i].y);
      }
      ctx.stroke();
    }
  }

  function draw() {
    drawGreenArena();

    if (pointerPos && !isGameOver) {
      ctx.save();
      ctx.strokeStyle = "rgba(254, 240, 138, 0.85)";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(pointerPos.x, pointerPos.y, 9, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }

    if (fruit && currentFruitType) {
      drawVividFruit(fruit.x, fruit.y, fruit.r, currentFruitType);
    }

    const runs = buildRuns(body);

    ctx.save();
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    ctx.shadowColor = "rgba(0, 0, 0, 0.28)";
    ctx.shadowBlur = 8;
    ctx.shadowOffsetY = 3;

    // Contorno marrom escuro
    ctx.strokeStyle = "#451a03";
    ctx.lineWidth = BODY_RADIUS * 2.25;
    strokeRuns(runs);

    // Corpo marrom principal
    ctx.shadowColor = "transparent";
    ctx.strokeStyle = "#92400e";
    ctx.lineWidth = BODY_RADIUS * 1.9;
    strokeRuns(runs);

    // Brilho suave no dorso
    ctx.strokeStyle = "#b45309";
    ctx.lineWidth = BODY_RADIUS * 0.85;
    strokeRuns(runs);
    ctx.restore();

    // Cabeça arredondada alinhada ao ângulo de movimento
    if (body.length > 0) {
      const head = body[0];
      ctx.save();
      ctx.translate(head.x, head.y);
      ctx.rotate(angle);

      ctx.fillStyle = "#b45309";
      ctx.strokeStyle = "#451a03";
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.ellipse(0, 0, BODY_RADIUS * 1.25, BODY_RADIUS * 1.05, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      // Olhos
      ctx.fillStyle = "#fef3c7";
      ctx.beginPath();
      ctx.arc(BODY_RADIUS * 0.35, -BODY_RADIUS * 0.48, 3.1, 0, Math.PI * 2);
      ctx.arc(BODY_RADIUS * 0.35,  BODY_RADIUS * 0.48, 3.1, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#1c1917";
      ctx.beginPath();
      ctx.arc(BODY_RADIUS * 0.52, -BODY_RADIUS * 0.48, 1.5, 0, Math.PI * 2);
      ctx.arc(BODY_RADIUS * 0.52,  BODY_RADIUS * 0.48, 1.5, 0, Math.PI * 2);
      ctx.fill();

      ctx.restore();
    }
  }

  function loop(now) {
    const dt = Math.min(0.05, Math.max(0, (now - lastFrameTime) / 1000));
    lastFrameTime = now;
    update(dt);
    draw();
    requestAnimationFrame(loop);
  }

  window.addEventListener("resize", setupCanvasResolution);
  restartBtn.addEventListener("click", resetGame);

  setupCanvasResolution();
  resetGame();
  requestAnimationFrame(loop);
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=620, scrolling=False)
