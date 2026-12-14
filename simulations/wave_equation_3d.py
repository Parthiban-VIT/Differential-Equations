import streamlit as st
from academic import show


def parameters():
    global boundary_type, damping_label, damping_map, damping_val, initial_mode, wave_speed

    # ---------------------------------------
    # SIDEBAR PARAMETERS
    # ---------------------------------------

    st.sidebar.header("3D Wave Parameters")

    initial_mode = st.sidebar.selectbox(
        "Initial wave pattern",
        options=[
            "Central Gaussian Drop",
            "Dual-Source Interference",
            "Mode (1, 1) — Fundamental",
            "Mode (2, 1) — 1 Nodal Line",
            "Mode (2, 2) — 4-Quadrant Standing Wave",
            "Mode (3, 2) — Higher Harmonic Grid"
        ],
        index=0
    )

    boundary_type = st.sidebar.selectbox(
        "Boundary conditions",
        options=[
            "Clamped Edges (Fixed Frame)",
            "Free Edges (Reflecting Rim)"
        ],
        index=0
    )

    wave_speed = st.sidebar.slider(
        "Wave speed c (m/s)",
        min_value=0.4,
        max_value=2.2,
        value=1.1,
        step=0.1
    )

    damping_label = st.sidebar.select_slider(
        "Surface damping",
        options=["None (Ideal)", "Light", "Moderate", "Heavy"],
        value="Light"
    )

    damping_map = {
        "None (Ideal)": 0.0,
        "Light": 0.14,
        "Moderate": 0.45,
        "Heavy": 1.15
    }
    damping_val = damping_map[damping_label]


TEMPLATE = r"""
<!DOCTYPE html>
<html>
<head>
<style>
    body {
        margin: 0;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        background: transparent;
        color: #1e293b;
    }
    .wrapper {
        display: flex;
        flex-direction: column;
        gap: 14px;
    }
    .toolbar {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        align-items: center;
        background: #f8fafc;
        padding: 12px 16px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }
    button {
        padding: 9px 16px;
        border: none;
        border-radius: 8px;
        cursor: pointer;
        font-size: 14px;
        font-weight: 600;
        transition: all 0.15s ease;
    }
    .btn-play { background: #2563eb; color: white; }
    .btn-play:hover { background: #1d4ed8; }
    .btn-pause { background: #d97706; color: white; }
    .btn-pause:hover { background: #b45309; }
    .btn-reset { background: #475569; color: white; }
    .btn-reset:hover { background: #334155; }
    .btn-drop { background: #0d9488; color: white; }
    .btn-drop:hover { background: #0f766e; }
    select {
        padding: 8px 12px;
        border-radius: 8px;
        border: 1px solid #cbd5e1;
        font-size: 14px;
        background: white;
        cursor: pointer;
    }
    .stats {
        display: flex;
        gap: 12px;
        flex-wrap: wrap;
    }
    .stat-card {
        flex: 1;
        min-width: 150px;
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 12px 16px;
    }
    .stat-label {
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #64748b;
        margin: 0 0 4px 0;
    }
    .stat-value {
        font-size: 24px;
        font-weight: 700;
        color: #0f172a;
        margin: 0;
    }
    .canvas-container {
        position: relative;
        width: 100%;
        height: 560px;
        border-radius: 16px;
        overflow: hidden;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.16);
        background: #090d16;
    }
    .overlay-hint {
        position: absolute;
        bottom: 14px;
        right: 16px;
        background: rgba(15, 23, 42, 0.78);
        color: #cbd5e1;
        font-size: 12px;
        padding: 6px 12px;
        border-radius: 8px;
        border: 1px solid rgba(148, 163, 184, 0.25);
        pointer-events: none;
    }
    .status-bar {
        background: #f1f5f9;
        padding: 12px 16px;
        border-radius: 10px;
        font-size: 14px;
        color: #334155;
        border-left: 4px solid #2563eb;
    }
</style>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
</head>
<body>
<div class="wrapper">

    <div class="toolbar">
        <button class="btn-play" onclick="playSim()">▶ Play</button>
        <button class="btn-pause" onclick="pauseSim()">⏸ Pause</button>
        <button class="btn-reset" onclick="resetSim()">↻ Reset</button>
        <button class="btn-drop" onclick="addRandomRipple()">Drop Impulse</button>

        <div style="margin-left: auto; display: flex; align-items: center; gap: 14px; flex-wrap: wrap;">
            <label style="font-size: 14px; font-weight: 600; display: flex; align-items: center; gap: 6px; cursor: pointer;">
                <input type="checkbox" id="showWireframe" checked onchange="toggleWireframe()"> Mesh Grid
            </label>

            <div style="display: flex; align-items: center; gap: 8px;">
                <label for="speed" style="font-size: 14px; font-weight: 600;">Speed:</label>
                <select id="speed">
                    <option value="0.25">0.25x (Slow)</option>
                    <option value="0.5">0.5x</option>
                    <option value="1" selected>1x (Normal)</option>
                    <option value="2">2x (Fast)</option>
                </select>
            </div>
        </div>
    </div>

    <div class="stats">
        <div class="stat-card">
            <p class="stat-label">Peak Elevation</p>
            <p class="stat-value" id="peakVal">0.0 cm</p>
        </div>
        <div class="stat-card">
            <p class="stat-label">Center Displacement</p>
            <p class="stat-value" id="centerVal">0.0 cm</p>
        </div>
        <div class="stat-card">
            <p class="stat-label">Wave Speed</p>
            <p class="stat-value" id="speedVal">1.1 m/s</p>
        </div>
        <div class="stat-card">
            <p class="stat-label">Elapsed Time</p>
            <p class="stat-value" id="timeElapsed">0.00 s</p>
        </div>
    </div>

    <div class="canvas-container" id="threeContainer">
        <div class="overlay-hint">Drag to Rotate • Scroll to Zoom • Right-Drag to Pan</div>
    </div>

    <div class="status-bar" id="statusText">
        Press <strong>Play</strong> to release the 3D wave surface, or click <strong>Drop Impulse</strong> to add ripples.
    </div>

</div>

<script>
const INITIAL_MODE = "__INITIAL_MODE__";
const BOUNDARY_TYPE = "__BOUNDARY_TYPE__";
const WAVE_SPEED = __WAVE_SPEED__;
const DAMPING = __DAMPING__;

const clampedEdges = BOUNDARY_TYPE.startsWith("Clamped");

// 2D Spatial Grid (80 x 80)
const NX = 80;
const NY = 80;
const SIZE_M = 1.0;
const dx = SIZE_M / NX;
const totalNodes = (NX + 1) * (NY + 1);

let u = new Float64Array(totalNodes);
let uPrev = new Float64Array(totalNodes);
let uNext = new Float64Array(totalNodes);

let elapsedTime = 0.0;
let isRunning = false;
let lastTimestamp = null;

function idx(i, j) {
    return j * (NX + 1) + i;
}

// ---------------------------------------
// THREE.JS 3D SCENE SETUP
// ---------------------------------------

const container = document.getElementById("threeContainer");
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x090d16);
scene.fog = new THREE.FogExp2(0x090d16, 0.038);

const camera = new THREE.PerspectiveCamera(
    42,
    container.clientWidth / container.clientHeight,
    0.1,
    100
);
camera.position.set(11.5, 9.5, 12.5);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(container.clientWidth, container.clientHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
container.appendChild(renderer.domElement);

const controls = new THREE.OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 6;
controls.maxDistance = 28;
controls.maxPolarAngle = Math.PI * 0.48;

// Lighting
const ambientLight = new THREE.AmbientLight(0xffffff, 0.55);
scene.add(ambientLight);

const dirLight1 = new THREE.DirectionalLight(0xffffff, 0.85);
dirLight1.position.set(8, 16, 10);
scene.add(dirLight1);

const dirLight2 = new THREE.DirectionalLight(0x38bdf8, 0.4);
dirLight2.position.set(-10, 8, -8);
scene.add(dirLight2);

// Reference floor grid below membrane
const floorGrid = new THREE.GridHelper(12, 12, 0x334155, 0x1e293b);
floorGrid.position.y = -2.4;
scene.add(floorGrid);

// Outer mounting frame around the 10x10 membrane
const spanWorld = 10.0;
const frameGeo = new THREE.EdgesGeometry(new THREE.BoxGeometry(spanWorld + 0.16, 0.18, spanWorld + 0.16));
const frameMat = new THREE.LineBasicMaterial({ color: clampedEdges ? 0x38bdf8 : 0xf59e0b });
const borderFrame = new THREE.LineSegments(frameGeo, frameMat);
scene.add(borderFrame);

// Dynamic 3D Membrane Geometry
const geometry = new THREE.PlaneGeometry(spanWorld, spanWorld, NX, NY);
geometry.rotateX(-Math.PI / 2);

const colors = new Float32Array(totalNodes * 3);
geometry.setAttribute("color", new THREE.BufferAttribute(colors, 3));

const surfaceMaterial = new THREE.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.28,
    metalness: 0.15,
    side: THREE.DoubleSide,
    polygonOffset: true,
    polygonOffsetFactor: 1,
    polygonOffsetUnits: 1
});

const surfaceMesh = new THREE.Mesh(geometry, surfaceMaterial);
scene.add(surfaceMesh);

// Crisp spatial mesh overlay
const wireframeGeo = new THREE.WireframeGeometry(geometry);
const wireframeMat = new THREE.LineBasicMaterial({
    color: 0xffffff,
    transparent: true,
    opacity: 0.14
});
const wireframeMesh = new THREE.LineSegments(wireframeGeo, wireframeMat);
scene.add(wireframeMesh);

function toggleWireframe() {
    wireframeMesh.visible = document.getElementById("showWireframe").checked;
}

// ---------------------------------------
// 2D WAVE PDE INITIALIZATION & SOLVER
// ---------------------------------------

function applyBoundaries(arr) {
    if (clampedEdges) {
        for (let i = 0; i <= NX; i++) {
            arr[idx(i, 0)] = 0.0;
            arr[idx(i, NY)] = 0.0;
        }
        for (let j = 0; j <= NY; j++) {
            arr[idx(0, j)] = 0.0;
            arr[idx(NX, j)] = 0.0;
        }
    } else {
        for (let i = 0; i <= NX; i++) {
            arr[idx(i, 0)] = arr[idx(i, 1)];
            arr[idx(i, NY)] = arr[idx(i, NY - 1)];
        }
        for (let j = 0; j <= NY; j++) {
            arr[idx(0, j)] = arr[idx(1, j)];
            arr[idx(NX, j)] = arr[idx(NX - 1, j)];
        }
    }
}

function buildInitialSurface() {
    const amp = 0.09; // 9 cm max height
    for (let j = 0; j <= NY; j++) {
        const y = j * dx;
        for (let i = 0; i <= NX; i++) {
            const x = i * dx;
            const k = idx(i, j);

            if (INITIAL_MODE === "Central Gaussian Drop") {
                const r2 = Math.pow(x - 0.5, 2) + Math.pow(y - 0.5, 2);
                u[k] = amp * 1.15 * Math.exp(-r2 / (2 * 0.065 * 0.065));
            } else if (INITIAL_MODE === "Dual-Source Interference") {
                const r1 = Math.pow(x - 0.34, 2) + Math.pow(y - 0.5, 2);
                const r2 = Math.pow(x - 0.66, 2) + Math.pow(y - 0.5, 2);
                const sig2 = 2 * 0.055 * 0.055;
                u[k] = amp * (Math.exp(-r1 / sig2) + Math.exp(-r2 / sig2));
            } else if (INITIAL_MODE === "Mode (1, 1) — Fundamental") {
                u[k] = amp * Math.sin(Math.PI * x) * Math.sin(Math.PI * y);
            } else if (INITIAL_MODE === "Mode (2, 1) — 1 Nodal Line") {
                u[k] = amp * Math.sin(2 * Math.PI * x) * Math.sin(Math.PI * y);
            } else if (INITIAL_MODE === "Mode (2, 2) — 4-Quadrant Standing Wave") {
                u[k] = amp * Math.sin(2 * Math.PI * x) * Math.sin(2 * Math.PI * y);
            } else {
                u[k] = amp * Math.sin(3 * Math.PI * x) * Math.sin(2 * Math.PI * y);
            }
        }
    }

    applyBoundaries(u);
    for (let k = 0; k < totalNodes; k++) {
        uPrev[k] = u[k];
    }
}

function addRandomRipple() {
    const cx = 0.22 + Math.random() * 0.56;
    const cy = 0.22 + Math.random() * 0.56;
    const amp = 0.075;
    const sig2 = 2 * 0.05 * 0.05;

    for (let j = 1; j < NY; j++) {
        const y = j * dx;
        for (let i = 1; i < NX; i++) {
            const x = i * dx;
            const k = idx(i, j);
            const drop = amp * Math.exp(-(Math.pow(x - cx, 2) + Math.pow(y - cy, 2)) / sig2);
            u[k] += drop;
            uPrev[k] += drop;
        }
    }
    applyBoundaries(u);
    applyBoundaries(uPrev);
    updateGeometry();
    updateUI();
}

function step2DWavePDE(dt) {
    // 2D CFL stability limit: r <= 1 / sqrt(2) ~ 0.707; use 0.60 for safety
    const maxSafeDt = (0.60 * dx) / WAVE_SPEED;
    const subSteps = Math.max(1, Math.ceil(dt / maxSafeDt));
    const subDt = dt / subSteps;
    const r = (WAVE_SPEED * subDt) / dx;
    const r2 = r * r;
    const dampCoeff = 0.5 * DAMPING * subDt;

    for (let s = 0; s < subSteps; s++) {
        for (let j = 1; j < NY; j++) {
            for (let i = 1; i < NX; i++) {
                const c = idx(i, j);
                const laplacian =
                    u[idx(i + 1, j)] +
                    u[idx(i - 1, j)] +
                    u[idx(i, j + 1)] +
                    u[idx(i, j - 1)] -
                    4.0 * u[c];

                uNext[c] = (2.0 * u[c] - (1.0 - dampCoeff) * uPrev[c] + r2 * laplacian) / (1.0 + dampCoeff);
            }
        }

        applyBoundaries(uNext);

        const temp = uPrev;
        uPrev = u;
        u = uNext;
        uNext = temp;
    }

    elapsedTime += dt;
}

// Map displacement height to smooth scientific colormap (Trough Cyan -> Equilibrium Indigo -> Crest Coral/Gold)
function setHeightColor(colArr, offset, hMeters) {
    const norm = Math.max(-1, Math.min(1, hMeters / 0.085));
    let r, g, b;

    if (norm >= 0) {
        // Equilibrium (#1d4ed8 / #0284c7) -> Bright Amber/Coral (#f97316 -> #fde047)
        r = 0.12 + 0.86 * Math.pow(norm, 0.75);
        g = 0.45 + 0.45 * norm;
        b = 0.85 * (1.0 - norm * 0.85);
    } else {
        // Equilibrium -> Deep Violet / Electric Cyan trough
        const t = -norm;
        r = 0.12 * (1.0 - t * 0.6);
        g = 0.45 - 0.25 * t;
        b = 0.85 + 0.15 * t;
    }

    colArr[offset] = r;
    colArr[offset + 1] = g;
    colArr[offset + 2] = b;
}

function updateGeometry() {
    const posAttr = geometry.attributes.position;
    const colAttr = geometry.attributes.color;
    const heightScale = 22.0; // 0.08 m -> 1.76 world units

    for (let k = 0; k < totalNodes; k++) {
        const h = u[k];
        posAttr.setY(k, h * heightScale);
        setHeightColor(colAttr.array, k * 3, h);
    }

    posAttr.needsUpdate = true;
    colAttr.needsUpdate = true;
    geometry.computeVertexNormals();

    // Sync wireframe overlay cleanly
    wireframeMesh.geometry.dispose();
    wireframeMesh.geometry = new THREE.WireframeGeometry(geometry);
}

function updateUI() {
    let peak = 0;
    for (let k = 0; k < totalNodes; k++) {
        const a = Math.abs(u[k]);
        if (a > peak) peak = a;
    }

    const centerIdx = idx(Math.floor(NX / 2), Math.floor(NY / 2));
    const centerCm = u[centerIdx] * 100.0;
    const sign = centerCm > 0.05 ? "+" : "";

    document.getElementById("peakVal").innerText = `${(peak * 100.0).toFixed(1)} cm`;
    document.getElementById("centerVal").innerText = `${sign}${centerCm.toFixed(1)} cm`;
    document.getElementById("speedVal").innerText = `${WAVE_SPEED.toFixed(1)} m/s`;
    document.getElementById("timeElapsed").innerText = `${elapsedTime.toFixed(2)} s`;

    const statusEl = document.getElementById("statusText");
    if (!isRunning && elapsedTime === 0) {
        statusEl.innerHTML = "Press <strong>Play</strong> to release the 3D wave surface, or drag the canvas to inspect from any angle.";
    } else if (DAMPING > 0 && peak < 0.0005) {
        statusEl.innerHTML = "Surface damping has absorbed the wave energy and settled the membrane.";
    } else {
        statusEl.innerHTML = `2D wave ripples propagating at <strong>${WAVE_SPEED.toFixed(1)} m/s</strong> — bright gold shows crests, deep blue shows troughs.`;
    }
}

function animate(timestamp) {
    requestAnimationFrame(animate);

    if (isRunning) {
        if (lastTimestamp === null) {
            lastTimestamp = timestamp;
        }
        const dtReal = Math.min((timestamp - lastTimestamp) / 1000, 0.05);
        lastTimestamp = timestamp;

        const speed = parseFloat(document.getElementById("speed").value);
        const dtSim = dtReal * speed * 0.55;

        step2DWavePDE(dtSim);
        updateGeometry();
        updateUI();
    }

    controls.update();
    renderer.render(scene, camera);
}

function playSim() {
    if (isRunning) return;
    isRunning = true;
    lastTimestamp = null;
}

function pauseSim() {
    isRunning = false;
    lastTimestamp = null;
    updateUI();
}

function resetSim() {
    isRunning = false;
    lastTimestamp = null;
    elapsedTime = 0.0;
    buildInitialSurface();
    updateGeometry();
    updateUI();
}

window.addEventListener("resize", () => {
    const w = container.clientWidth;
    const h = container.clientHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
});

resetSim();
requestAnimationFrame(animate);
</script>
</body>
</html>
"""

def page_membrane():
    html = TEMPLATE
    html = html.replace("__INITIAL_MODE__", initial_mode)
    html = html.replace("__BOUNDARY_TYPE__", boundary_type)
    html = html.replace("__WAVE_SPEED__", str(wave_speed))
    html = html.replace("__DAMPING__", str(damping_val))

    show(html, 785)
