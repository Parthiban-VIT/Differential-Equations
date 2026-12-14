import streamlit as st
from academic import show


# ---------------------------------------
# SHARED SIMULATION ENGINE
# ---------------------------------------

def render_wave_simulation(
    initial_shape: str,
    boundary_condition: str,
    wave_speed: float,
    damping_val: float,
    show_graph: bool = False,
    probe_pos_m: float = 0.50
):
    html = r"""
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
            padding: 9px 18px;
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
            min-width: 140px;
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
        .main-stage {
            display: grid;
            grid-template-columns: __GRID_COLS__;
            gap: 16px;
            align-items: stretch;
        }
        .canvas-container {
            position: relative;
            width: 100%;
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.14);
            background: #0f172a;
        }
        canvas#waveCanvas {
            width: 100%;
            height: 520px;
            display: block;
            cursor: pointer;
        }
        .graph-container {
            display: __GRAPH_DISPLAY__;
            flex-direction: column;
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 16px;
            padding: 16px;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.06);
        }
        .graph-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
            margin-bottom: 10px;
        }
        .graph-title {
            font-size: 15px;
            font-weight: 700;
            color: #0f172a;
            margin: 0;
        }
        .graph-select {
            font-size: 12px;
            padding: 5px 10px;
        }
        canvas#graphCanvas {
            width: 100%;
            height: 455px;
            display: block;
        }
        .status-bar {
            background: #f1f5f9;
            padding: 12px 16px;
            border-radius: 10px;
            font-size: 14px;
            color: #334155;
            border-left: 4px solid #2563eb;
        }
        @media (max-width: 850px) {
            .main-stage {
                grid-template-columns: 1fr;
            }
        }
    </style>
    </head>
    <body>
    <div class="wrapper">

        <div class="toolbar">
            <button class="btn-play" onclick="playSim()">▶ Play</button>
            <button class="btn-pause" onclick="pauseSim()">⏸ Pause</button>
            <button class="btn-reset" onclick="resetSim()">↻ Reset</button>

            <div style="margin-left: auto; display: flex; align-items: center; gap: 14px; flex-wrap: wrap;">
                <label style="font-size: 14px; font-weight: 600; display: flex; align-items: center; gap: 6px; cursor: pointer;">
                    <input type="checkbox" id="showGhost" checked onchange="render()"> Initial Envelope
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
                <p class="stat-label">Max Displacement</p>
                <p class="stat-value" id="maxAmpVal">0.0 cm</p>
            </div>
            <div class="stat-card">
                <p class="stat-label" id="probeCardLabel">Probe Displacement</p>
                <p class="stat-value" id="midDispVal">0.0 cm</p>
            </div>
            <div class="stat-card">
                <p class="stat-label">Wave Speed</p>
                <p class="stat-value" id="speedVal">1.2 m/s</p>
            </div>
            <div class="stat-card">
                <p class="stat-label">Elapsed Time</p>
                <p class="stat-value" id="timeElapsed">0.00 s</p>
            </div>
        </div>

        <div class="main-stage">
            <div class="canvas-container">
                <canvas id="waveCanvas" width="900" height="520"></canvas>
            </div>

            <div class="graph-container">
                <div class="graph-header">
                    <p class="graph-title" id="graphTitle">Sensor Displacement vs. Time</p>
                    <select id="graphMode" class="graph-select" onchange="drawGraph()">
                        <option value="probe" selected>Sensor Probe vs. Time</option>
                        <option value="energy">Kinetic vs. Potential Energy</option>
                        <option value="spatial">Spatial Profile u(x, t)</option>
                    </select>
                </div>
                <canvas id="graphCanvas" width="600" height="455"></canvas>
            </div>
        </div>

        <div class="status-bar" id="statusText">
            Press <strong>Play</strong> to release the string, or click/drag anywhere along the string to pluck it.
        </div>

    </div>

    <script>
    const INITIAL_SHAPE = "__INITIAL_SHAPE__";
    const BOUNDARY = "__BOUNDARY__";
    const WAVE_SPEED = __WAVE_SPEED__;
    const DAMPING = __DAMPING__;
    const SHOW_GRAPH = __SHOW_GRAPH__;
    const PROBE_X = __PROBE_X__;

    const canvas = document.getElementById("waveCanvas");
    const ctx = canvas.getContext("2d");

    const graphCanvas = document.getElementById("graphCanvas");
    const gctx = graphCanvas ? graphCanvas.getContext("2d") : null;

    // Spatial grid along string length L = 1.0 m
    const N = 240;
    const L = 1.0;
    const dx = L / N;
    const probeIdx = Math.max(0, Math.min(N, Math.round(PROBE_X * N)));

    if (SHOW_GRAPH) {
        document.getElementById("probeCardLabel").innerText = `Probe at x = ${PROBE_X.toFixed(2)} m`;
    } else {
        document.getElementById("probeCardLabel").innerText = "Midpoint Displacement";
    }

    let u = new Float64Array(N + 1);
    let uPrev = new Float64Array(N + 1);
    let uNext = new Float64Array(N + 1);
    let uInit = new Float64Array(N + 1);

    let history = [];
    let lastRecordedTime = -1;
    let initialTotalEnergy = 1.0;

    let elapsedTime = 0.0;
    let isRunning = false;
    let isDragging = false;
    let lastTimestamp = null;

    const marginX = 85;
    const stringLeftX = marginX;
    const stringRightX = canvas.width - marginX;
    const stringPixelLen = stringRightX - stringLeftX;
    const centerY = canvas.height / 2;
    const pixelsPerMeter = 1600;

    const leftFixed = BOUNDARY.startsWith("Both Ends Fixed") || BOUNDARY.startsWith("Left Fixed");
    const rightFixed = BOUNDARY.startsWith("Both Ends Fixed");

    function applyBoundaryConditions(arr) {
        if (leftFixed) {
            arr[0] = 0.0;
        } else {
            arr[0] = arr[1];
        }

        if (rightFixed) {
            arr[N] = 0.0;
        } else {
            arr[N] = arr[N - 1];
        }
    }

    function buildInitialProfile() {
        const amp = 0.08;
        for (let i = 0; i <= N; i++) {
            const x = i * dx;
            if (INITIAL_SHAPE === "Plucked String (Triangle)") {
                const pluckPos = 0.32;
                if (x <= pluckPos) {
                    u[i] = amp * (x / pluckPos);
                } else {
                    u[i] = amp * ((L - x) / (L - pluckPos));
                }
            } else if (INITIAL_SHAPE === "Gaussian Pulse (Center)") {
                const center = 0.5;
                const sigma = 0.065;
                u[i] = amp * Math.exp(-Math.pow(x - center, 2) / (2 * sigma * sigma));
            } else if (INITIAL_SHAPE === "1st Harmonic (Fundamental)") {
                u[i] = amp * Math.sin(Math.PI * x / L);
            } else if (INITIAL_SHAPE === "2nd Harmonic (1 Node)") {
                u[i] = amp * Math.sin(2 * Math.PI * x / L);
            } else {
                u[i] = amp * Math.sin(3 * Math.PI * x / L);
            }
        }

        applyBoundaryConditions(u);
        for (let i = 0; i <= N; i++) {
            uPrev[i] = u[i];
            uInit[i] = u[i];
        }
    }

    // Compute normalized Kinetic Energy and Elastic Potential Energy across string
    function computeEnergies(dtUsed) {
        let pe = 0.0;
        let ke = 0.0;
        const c2 = WAVE_SPEED * WAVE_SPEED;

        for (let i = 0; i < N; i++) {
            const dudx = (u[i + 1] - u[i]) / dx;
            pe += 0.5 * c2 * dudx * dudx * dx;
        }

        if (dtUsed > 0) {
            for (let i = 1; i < N; i++) {
                const dudt = (u[i] - uPrev[i]) / dtUsed;
                ke += 0.5 * dudt * dudt * dx;
            }
        }

        // Scale to clean Joules-equivalent units for display
        const scale = 100.0;
        return {
            ke: ke * scale,
            pe: pe * scale,
            total: (ke + pe) * scale
        };
    }

    function recordDataPoint(dtUsed) {
        const energies = computeEnergies(dtUsed);
        if (history.length === 0) {
            initialTotalEnergy = Math.max(energies.total, 0.1);
        }
        history.push({
            t: elapsedTime,
            probeCm: u[probeIdx] * 100.0,
            ke: energies.ke,
            pe: energies.pe,
            totalE: energies.total
        });
        lastRecordedTime = elapsedTime;
        if (history.length > 2000) {
            history.shift();
        }
    }

    function stepWavePDE(dt) {
        const maxSafeDt = (0.85 * dx) / WAVE_SPEED;
        const subSteps = Math.max(1, Math.ceil(dt / maxSafeDt));
        const subDt = dt / subSteps;
        const r = (WAVE_SPEED * subDt) / dx;
        const r2 = r * r;
        const dampCoeff = 0.5 * DAMPING * subDt;

        for (let s = 0; s < subSteps; s++) {
            for (let i = 1; i < N; i++) {
                const laplacian = u[i + 1] - 2.0 * u[i] + u[i - 1];
                uNext[i] = (2.0 * u[i] - (1.0 - dampCoeff) * uPrev[i] + r2 * laplacian) / (1.0 + dampCoeff);
            }

            if (!leftFixed) {
                const lap0 = 2.0 * (u[1] - u[0]);
                uNext[0] = (2.0 * u[0] - (1.0 - dampCoeff) * uPrev[0] + r2 * lap0) / (1.0 + dampCoeff);
            } else {
                uNext[0] = 0.0;
            }

            if (!rightFixed) {
                const lapN = 2.0 * (u[N - 1] - u[N]);
                uNext[N] = (2.0 * u[N] - (1.0 - dampCoeff) * uPrev[N] + r2 * lapN) / (1.0 + dampCoeff);
            } else {
                uNext[N] = 0.0;
            }

            const temp = uPrev;
            uPrev = u;
            u = uNext;
            uNext = temp;
        }

        elapsedTime += dt;
        if (elapsedTime - lastRecordedTime >= 0.015) {
            recordDataPoint(subDt);
        }
    }

    function drawBackground() {
        const bgGrad = ctx.createRadialGradient(
            canvas.width / 2, centerY, 50,
            canvas.width / 2, centerY, canvas.width * 0.65
        );
        bgGrad.addColorStop(0, "#1e293b");
        bgGrad.addColorStop(0.75, "#0f172a");
        bgGrad.addColorStop(1, "#090d16");

        ctx.fillStyle = bgGrad;
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        ctx.strokeStyle = "rgba(255, 255, 255, 0.03)";
        ctx.lineWidth = 1;
        const step = 45;
        for (let x = 0; x < canvas.width; x += step) {
            ctx.beginPath();
            ctx.moveTo(x, 0);
            ctx.lineTo(x, canvas.height);
            ctx.stroke();
        }
        for (let y = 0; y < canvas.height; y += step) {
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(canvas.width, y);
            ctx.stroke();
        }

        ctx.save();
        ctx.strokeStyle = "rgba(148, 163, 184, 0.3)";
        ctx.setLineDash([7, 6]);
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(stringLeftX, centerY);
        ctx.lineTo(stringRightX, centerY);
        ctx.stroke();
        ctx.restore();

        ctx.fillStyle = "rgba(148, 163, 184, 0.65)";
        ctx.font = "12px -apple-system, sans-serif";
        ctx.textAlign = "center";
        const ticks = [0, 0.25, 0.5, 0.75, 1.0];
        for (const frac of ticks) {
            const tx = stringLeftX + frac * stringPixelLen;
            ctx.strokeStyle = "rgba(148, 163, 184, 0.25)";
            ctx.beginPath();
            ctx.moveTo(tx, canvas.height - 46);
            ctx.lineTo(tx, canvas.height - 38);
            ctx.stroke();
            ctx.fillText(`${frac.toFixed(2)} m`, tx, canvas.height - 22);
        }
    }

    function drawEndMount(xPos, yPos, isFixed, label) {
        if (isFixed) {
            ctx.fillStyle = "#334155";
            ctx.fillRect(xPos - 10, centerY - 36, 20, 72);
            ctx.strokeStyle = "#64748b";
            ctx.lineWidth = 1.5;
            ctx.strokeRect(xPos - 10, centerY - 36, 20, 72);

            ctx.fillStyle = "#38bdf8";
            ctx.beginPath();
            ctx.arc(xPos, yPos, 6.5, 0, Math.PI * 2);
            ctx.fill();
            ctx.strokeStyle = "#0f172a";
            ctx.lineWidth = 2;
            ctx.stroke();
        } else {
            ctx.strokeStyle = "#64748b";
            ctx.lineWidth = 4;
            ctx.beginPath();
            ctx.moveTo(xPos, centerY - 160);
            ctx.lineTo(xPos, centerY + 160);
            ctx.stroke();

            ctx.fillStyle = "#475569";
            ctx.fillRect(xPos - 10, centerY - 165, 20, 6);
            ctx.fillRect(xPos - 10, centerY + 159, 20, 6);

            ctx.fillStyle = "#f59e0b";
            ctx.beginPath();
            ctx.arc(xPos, yPos, 7.5, 0, Math.PI * 2);
            ctx.fill();
            ctx.strokeStyle = "#fef3c7";
            ctx.lineWidth = 2;
            ctx.stroke();
        }

        ctx.fillStyle = "rgba(203, 213, 225, 0.75)";
        ctx.font = "600 11px -apple-system, sans-serif";
        ctx.textAlign = "center";
        ctx.fillText(label, xPos, centerY + 186);
    }

    function drawString() {
        if (document.getElementById("showGhost").checked) {
            ctx.save();
            ctx.strokeStyle = "rgba(56, 189, 248, 0.22)";
            ctx.setLineDash([4, 4]);
            ctx.lineWidth = 1.8;
            ctx.beginPath();
            for (let i = 0; i <= N; i++) {
                const px = stringLeftX + (i / N) * stringPixelLen;
                const py = centerY - uInit[i] * pixelsPerMeter;
                if (i === 0) ctx.moveTo(px, py);
                else ctx.lineTo(px, py);
            }
            ctx.stroke();
            ctx.restore();
        }

        ctx.fillStyle = "rgba(56, 189, 248, 0.08)";
        ctx.beginPath();
        ctx.moveTo(stringLeftX, centerY);
        for (let i = 0; i <= N; i++) {
            const px = stringLeftX + (i / N) * stringPixelLen;
            const py = centerY - u[i] * pixelsPerMeter;
            ctx.lineTo(px, py);
        }
        ctx.lineTo(stringRightX, centerY);
        ctx.closePath();
        ctx.fill();

        ctx.save();
        ctx.shadowColor = "rgba(56, 189, 248, 0.55)";
        ctx.shadowBlur = 12;
        ctx.strokeStyle = "#38bdf8";
        ctx.lineWidth = 3.6;
        ctx.lineCap = "round";
        ctx.lineJoin = "round";

        ctx.beginPath();
        for (let i = 0; i <= N; i++) {
            const px = stringLeftX + (i / N) * stringPixelLen;
            const py = centerY - u[i] * pixelsPerMeter;
            if (i === 0) ctx.moveTo(px, py);
            else ctx.lineTo(px, py);
        }
        ctx.stroke();

        ctx.shadowBlur = 0;
        ctx.strokeStyle = "#e0f2fe";
        ctx.lineWidth = 1.3;
        ctx.stroke();
        ctx.restore();

        // Highlight Sensor Probe on Page 2
        if (SHOW_GRAPH) {
            const px = stringLeftX + (probeIdx / N) * stringPixelLen;
            const py = centerY - u[probeIdx] * pixelsPerMeter;

            ctx.save();
            ctx.strokeStyle = "rgba(250, 204, 21, 0.35)";
            ctx.setLineDash([4, 4]);
            ctx.lineWidth = 1.5;
            ctx.beginPath();
            ctx.moveTo(px, centerY - 140);
            ctx.lineTo(px, centerY + 140);
            ctx.stroke();
            ctx.restore();

            ctx.fillStyle = "#facc15";
            ctx.beginPath();
            ctx.arc(px, py, 6.5, 0, Math.PI * 2);
            ctx.fill();
            ctx.strokeStyle = "#0f172a";
            ctx.lineWidth = 2;
            ctx.stroke();

            ctx.fillStyle = "#fef08a";
            ctx.font = "600 11px -apple-system, sans-serif";
            ctx.textAlign = "center";
            ctx.fillText(`Probe (${PROBE_X.toFixed(2)} m)`, px, centerY - 148);
        } else {
            const midIdx = Math.floor(N / 2);
            const midX = stringLeftX + 0.5 * stringPixelLen;
            const midY = centerY - u[midIdx] * pixelsPerMeter;
            ctx.fillStyle = "#f8fafc";
            ctx.beginPath();
            ctx.arc(midX, midY, 4, 0, Math.PI * 2);
            ctx.fill();
        }

        const leftY = centerY - u[0] * pixelsPerMeter;
        const rightY = centerY - u[N] * pixelsPerMeter;
        drawEndMount(stringLeftX, leftY, leftFixed, leftFixed ? "Fixed Bridge" : "Free Ring");
        drawEndMount(stringRightX, rightY, rightFixed, rightFixed ? "Fixed Bridge" : "Free Ring");
    }

    function drawSpatialSnapshot(w, h) {
        document.getElementById("graphTitle").innerText = "Instantaneous Spatial Wave Profile u(x, t)";

        const padLeft = 60;
        const padRight = 24;
        const padTop = 34;
        const padBottom = 46;
        const plotW = w - padLeft - padRight;
        const plotH = h - padTop - padBottom;

        const yBound = 10.0; // -10 cm to +10 cm
        const mapX = frac => padLeft + frac * plotW;
        const mapY = cm => padTop + plotH - ((cm + yBound) / (2 * yBound)) * plotH;

        gctx.strokeStyle = "#e2e8f0";
        gctx.lineWidth = 1;
        gctx.fillStyle = "#64748b";
        gctx.font = "12px -apple-system, sans-serif";
        gctx.textAlign = "right";

        for (let i = 0; i <= 4; i++) {
            const frac = i / 4;
            const y = padTop + plotH - frac * plotH;
            const val = -yBound + frac * (2 * yBound);
            gctx.beginPath();
            gctx.moveTo(padLeft, y);
            gctx.lineTo(w - padRight, y);
            gctx.stroke();
            gctx.fillText(val.toFixed(0), padLeft - 10, y + 4);
        }

        const zeroY = mapY(0);
        gctx.strokeStyle = "#cbd5e1";
        gctx.lineWidth = 1.5;
        gctx.beginPath();
        gctx.moveTo(padLeft, zeroY);
        gctx.lineTo(w - padRight, zeroY);
        gctx.stroke();

        gctx.textAlign = "center";
        for (let i = 0; i <= 4; i++) {
            const frac = i / 4;
            gctx.fillText(frac.toFixed(2) + " m", mapX(frac), padTop + plotH + 20);
        }

        gctx.strokeStyle = "#94a3b8";
        gctx.lineWidth = 1.5;
        gctx.beginPath();
        gctx.moveTo(padLeft, padTop);
        gctx.lineTo(padLeft, padTop + plotH);
        gctx.lineTo(w - padRight, padTop + plotH);
        gctx.stroke();

        gctx.fillStyle = "#334155";
        gctx.font = "600 12px -apple-system, sans-serif";
        gctx.fillText("Position along String x (meters)", padLeft + plotW / 2, h - 8);

        gctx.save();
        gctx.translate(16, padTop + plotH / 2);
        gctx.rotate(-Math.PI / 2);
        gctx.fillText("Displacement u(x, t) (cm)", 0, 0);
        gctx.restore();

        // Plot current wave profile
        gctx.strokeStyle = "#2563eb";
        gctx.lineWidth = 2.8;
        gctx.beginPath();
        for (let i = 0; i <= N; i++) {
            const px = mapX(i / N);
            const py = mapY(u[i] * 100.0);
            if (i === 0) gctx.moveTo(px, py);
            else gctx.lineTo(px, py);
        }
        gctx.stroke();

        // Probe dot on spatial profile
        const probeScreenX = mapX(probeIdx / N);
        const probeScreenY = mapY(u[probeIdx] * 100.0);
        gctx.fillStyle = "#eab308";
        gctx.beginPath();
        gctx.arc(probeScreenX, probeScreenY, 5.5, 0, Math.PI * 2);
        gctx.fill();
        gctx.strokeStyle = "#ffffff";
        gctx.lineWidth = 1.5;
        gctx.stroke();
    }

    function drawGraph() {
        if (!SHOW_GRAPH || !gctx) return;

        const w = graphCanvas.width;
        const h = graphCanvas.height;
        gctx.clearRect(0, 0, w, h);

        const mode = document.getElementById("graphMode").value;
        if (mode === "spatial") {
            drawSpatialSnapshot(w, h);
            return;
        }

        const titleEl = document.getElementById("graphTitle");

        const padLeft = 64;
        const padRight = 24;
        const padTop = 34;
        const padBottom = 46;
        const plotW = w - padLeft - padRight;
        const plotH = h - padTop - padBottom;

        const windowSec = 6.0;
        const tMax = Math.max(windowSec, elapsedTime);
        const tMin = Math.max(0, tMax - windowSec);

        const mapX = t => padLeft + ((t - tMin) / (tMax - tMin)) * plotW;

        let minVal, maxVal, yLabel;
        if (mode === "probe") {
            titleEl.innerText = `Sensor Probe at x = ${PROBE_X.toFixed(2)} m vs. Time`;
            minVal = -10.0;
            maxVal = 10.0;
            yLabel = "Displacement (cm)";
        } else {
            titleEl.innerText = "Wave Mechanical Energy vs. Time";
            minVal = 0.0;
            maxVal = initialTotalEnergy * 1.18;
            yLabel = "Normalized Energy";
        }

        const mapY = v => padTop + plotH - ((v - minVal) / (maxVal - minVal || 1)) * plotH;

        gctx.strokeStyle = "#e2e8f0";
        gctx.lineWidth = 1;
        gctx.fillStyle = "#64748b";
        gctx.font = "12px -apple-system, sans-serif";
        gctx.textAlign = "right";

        for (let i = 0; i <= 4; i++) {
            const frac = i / 4;
            const y = padTop + plotH - frac * plotH;
            const val = minVal + frac * (maxVal - minVal);
            gctx.beginPath();
            gctx.moveTo(padLeft, y);
            gctx.lineTo(w - padRight, y);
            gctx.stroke();
            gctx.fillText(val.toFixed(1), padLeft - 10, y + 4);
        }

        if (minVal < 0 && maxVal > 0) {
            const zeroY = mapY(0);
            gctx.strokeStyle = "#cbd5e1";
            gctx.lineWidth = 1.5;
            gctx.beginPath();
            gctx.moveTo(padLeft, zeroY);
            gctx.lineTo(w - padRight, zeroY);
            gctx.stroke();
        }

        gctx.textAlign = "center";
        for (let i = 0; i <= 4; i++) {
            const t = tMin + ((tMax - tMin) * i) / 4;
            gctx.fillText(t.toFixed(1) + "s", mapX(t), padTop + plotH + 20);
        }

        gctx.strokeStyle = "#94a3b8";
        gctx.lineWidth = 1.5;
        gctx.beginPath();
        gctx.moveTo(padLeft, padTop);
        gctx.lineTo(padLeft, padTop + plotH);
        gctx.lineTo(w - padRight, padTop + plotH);
        gctx.stroke();

        gctx.fillStyle = "#334155";
        gctx.font = "600 12px -apple-system, sans-serif";
        gctx.fillText("Time (seconds)", padLeft + plotW / 2, h - 8);

        gctx.save();
        gctx.translate(16, padTop + plotH / 2);
        gctx.rotate(-Math.PI / 2);
        gctx.fillText(yLabel, 0, 0);
        gctx.restore();

        const visiblePts = history.filter(pt => pt.t >= tMin);
        if (visiblePts.length === 0) return;

        function plotSeries(accessor, color, lineWidth = 2.6, dashed = false) {
            gctx.save();
            gctx.strokeStyle = color;
            gctx.lineWidth = lineWidth;
            if (dashed) gctx.setLineDash([5, 4]);
            gctx.beginPath();

            visiblePts.forEach((pt, idx) => {
                const px = mapX(pt.t);
                const py = mapY(accessor(pt));
                if (idx === 0) gctx.moveTo(px, py);
                else gctx.lineTo(px, py);
            });
            gctx.stroke();
            gctx.restore();

            const last = visiblePts[visiblePts.length - 1];
            gctx.fillStyle = color;
            gctx.beginPath();
            gctx.arc(mapX(last.t), mapY(accessor(last)), 4.5, 0, Math.PI * 2);
            gctx.fill();
        }

        if (mode === "probe") {
            plotSeries(pt => pt.probeCm, "#eab308", 2.8);
        } else {
            plotSeries(pt => pt.ke, "#16a34a", 2.4);
            plotSeries(pt => pt.pe, "#2563eb", 2.4);
            plotSeries(pt => pt.totalE, "#475569", 1.8, true);

            gctx.font = "600 11px -apple-system, sans-serif";
            gctx.textAlign = "left";
            gctx.fillStyle = "#16a34a";
            gctx.fillText("● Kinetic", padLeft + 10, 18);
            gctx.fillStyle = "#2563eb";
            gctx.fillText("● Elastic Potential", padLeft + 80, 18);
            gctx.fillStyle = "#475569";
            gctx.fillText("--- Total", padLeft + 195, 18);
        }
    }

    function updateUI() {
        let maxAmp = 0;
        for (let i = 0; i <= N; i++) {
            const a = Math.abs(u[i]);
            if (a > maxAmp) maxAmp = a;
        }

        const targetIdx = SHOW_GRAPH ? probeIdx : Math.floor(N / 2);
        const dispCm = u[targetIdx] * 100.0;
        const sign = dispCm > 0.05 ? "+" : "";

        document.getElementById("maxAmpVal").innerText = `${(maxAmp * 100.0).toFixed(1)} cm`;
        document.getElementById("midDispVal").innerText = `${sign}${dispCm.toFixed(1)} cm`;
        document.getElementById("speedVal").innerText = `${WAVE_SPEED.toFixed(1)} m/s`;
        document.getElementById("timeElapsed").innerText = `${elapsedTime.toFixed(2)} s`;

        const statusEl = document.getElementById("statusText");
        if (isDragging) {
            statusEl.innerHTML = "Pulling string — release mouse button to let the wave propagate.";
        } else if (!isRunning && elapsedTime === 0) {
            statusEl.innerHTML = "Press <strong>Play</strong> to release the string, or click/drag anywhere along the string to pluck it.";
        } else if (DAMPING > 0 && maxAmp < 0.0005) {
            statusEl.innerHTML = "Damping has absorbed the wave energy and brought the string to rest.";
        } else {
            statusEl.innerHTML = `Waves traveling at <strong>${WAVE_SPEED.toFixed(1)} m/s</strong> — notice how fixed ends invert reflections while free ends reflect upright.`;
        }
    }

    function render() {
        drawBackground();
        drawString();
        drawGraph();
        updateUI();
    }

    function loop(timestamp) {
        if (!isRunning) return;

        if (lastTimestamp === null) {
            lastTimestamp = timestamp;
        }

        const dtReal = Math.min((timestamp - lastTimestamp) / 1000, 0.05);
        lastTimestamp = timestamp;

        const speed = parseFloat(document.getElementById("speed").value);
        const dtSim = dtReal * speed * 0.65;

        stepWavePDE(dtSim);
        render();

        requestAnimationFrame(loop);
    }

    function pluckAtPointer(e) {
        const rect = canvas.getBoundingClientRect();
        const scaleX = canvas.width / rect.width;
        const scaleY = canvas.height / rect.height;
        const clickX = (e.clientX - rect.left) * scaleX;
        const clickY = (e.clientY - rect.top) * scaleY;

        const fracX = Math.max(0.02, Math.min(0.98, (clickX - stringLeftX) / stringPixelLen));
        const ampM = Math.max(-0.10, Math.min(0.10, (centerY - clickY) / pixelsPerMeter));

        for (let i = 0; i <= N; i++) {
            const s = i / N;
            if (s <= fracX) {
                u[i] = ampM * (s / fracX);
            } else {
                u[i] = ampM * ((1.0 - s) / (1.0 - fracX));
            }
        }
        applyBoundaryConditions(u);
        for (let i = 0; i <= N; i++) {
            uPrev[i] = u[i];
            uInit[i] = u[i];
        }
        elapsedTime = 0.0;
        lastRecordedTime = 0.0;
        history = [];
        recordDataPoint(0);
        render();
    }

    canvas.addEventListener("mousedown", (e) => {
        isRunning = false;
        isDragging = true;
        pluckAtPointer(e);
    });

    canvas.addEventListener("mousemove", (e) => {
        if (!isDragging) return;
        pluckAtPointer(e);
    });

    window.addEventListener("mouseup", () => {
        if (isDragging) {
            isDragging = false;
            playSim();
        }
    });

    function playSim() {
        if (isRunning) return;
        isRunning = true;
        lastTimestamp = null;
        requestAnimationFrame(loop);
    }

    function pauseSim() {
        isRunning = false;
        lastTimestamp = null;
        updateUI();
    }

    function resetSim() {
        isRunning = false;
        isDragging = false;
        lastTimestamp = null;
        elapsedTime = 0.0;
        lastRecordedTime = 0.0;
        history = [];
        buildInitialProfile();
        recordDataPoint(0);
        render();
    }

    resetSim();
    </script>
    </body>
    </html>
    """

    html = html.replace("__INITIAL_SHAPE__", initial_shape)
    html = html.replace("__BOUNDARY__", boundary_condition)
    html = html.replace("__WAVE_SPEED__", str(wave_speed))
    html = html.replace("__DAMPING__", str(damping_val))
    html = html.replace("__SHOW_GRAPH__", "true" if show_graph else "false")
    html = html.replace("__PROBE_X__", str(probe_pos_m))
    html = html.replace("__GRID_COLS__", "1.1fr 1fr" if show_graph else "1fr")
    html = html.replace("__GRAPH_DISPLAY__", "flex" if show_graph else "none")

    show(html, 755)


def parameters():
    global boundary_condition, damping_label, damping_map, damping_val, initial_shape, wave_speed

    # ---------------------------------------
    # SHARED SIDEBAR PARAMETERS
    # ---------------------------------------

    st.sidebar.header("String & Wave Parameters")

    initial_shape = st.sidebar.selectbox(
        "Initial wave profile",
        options=[
            "Plucked String (Triangle)",
            "Gaussian Pulse (Center)",
            "1st Harmonic (Fundamental)",
            "2nd Harmonic (1 Node)",
            "3rd Harmonic (2 Nodes)"
        ],
        index=0
    )

    boundary_condition = st.sidebar.selectbox(
        "Boundary conditions",
        options=[
            "Both Ends Fixed (Dirichlet)",
            "Left Fixed, Right Free",
            "Both Ends Free (Neumann)"
        ],
        index=0
    )

    wave_speed = st.sidebar.slider(
        "Wave speed c (m/s)",
        min_value=0.4,
        max_value=2.5,
        value=1.2,
        step=0.1
    )

    damping_label = st.sidebar.select_slider(
        "String damping",
        options=["None (Ideal)", "Light", "Moderate", "Heavy"],
        value="Light"
    )

    damping_map = {
        "None (Ideal)": 0.0,
        "Light": 0.12,
        "Moderate": 0.45,
        "Heavy": 1.20
    }
    damping_val = damping_map[damping_label]


# ---------------------------------------
# TWO STREAMLIT PAGES
# ---------------------------------------

def page_simulation_only():
    render_wave_simulation(
        initial_shape, boundary_condition, wave_speed, damping_val,
        show_graph=False
    )


def page_simulation_with_graph():
    st.sidebar.divider()
    st.sidebar.subheader("Sensor Probe Location")
    probe_pos_m = st.sidebar.slider(
        "Probe position x (m)",
        min_value=0.05,
        max_value=0.95,
        value=0.50,
        step=0.05,
        help="Try setting x = 0.50 m on the 2nd Harmonic to observe a stationary node!"
    )

    render_wave_simulation(
        initial_shape, boundary_condition, wave_speed, damping_val,
        show_graph=True, probe_pos_m=probe_pos_m
    )
