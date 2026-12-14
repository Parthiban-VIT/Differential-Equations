import streamlit as st
from academic import show


# ---------------------------------------
# SHARED SIMULATION ENGINE
# ---------------------------------------

def render_pendulum(
    length_m: float,
    initial_angle_deg: float,
    gravity: float,
    damping: float,
    show_graph: bool = False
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
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.12);
            background: #0f172a;
        }
        canvas#pendulumCanvas {
            width: 100%;
            height: 520px;
            display: block;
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
                    <input type="checkbox" id="showTrail" checked onchange="render()"> Motion Trail
                </label>

                <div style="display: flex; align-items: center; gap: 8px;">
                    <label for="speed" style="font-size: 14px; font-weight: 600;">Playback Speed:</label>
                    <select id="speed">
                        <option value="0.25">0.25x (Slow Motion)</option>
                        <option value="0.5">0.5x</option>
                        <option value="1" selected>1x (Real Time)</option>
                        <option value="2">2x (Fast)</option>
                    </select>
                </div>
            </div>
        </div>

        <div class="stats">
            <div class="stat-card">
                <p class="stat-label">Current Angle</p>
                <p class="stat-value" id="angleVal">0.0°</p>
            </div>
            <div class="stat-card">
                <p class="stat-label">Swings Completed</p>
                <p class="stat-value" id="cycleCount">0</p>
            </div>
            <div class="stat-card">
                <p class="stat-label">Elapsed Time</p>
                <p class="stat-value" id="timeElapsed">0.00 s</p>
            </div>
        </div>

        <div class="main-stage">
            <div class="canvas-container">
                <canvas id="pendulumCanvas" width="900" height="520"></canvas>
            </div>

            <div class="graph-container">
                <div class="graph-header">
                    <p class="graph-title" id="graphTitle">Time vs. Angle</p>
                    <select id="graphMode" class="graph-select" onchange="drawGraph()">
                        <option value="angle" selected>Angle (degrees)</option>
                        <option value="omega">Angular Velocity (rad/s)</option>
                        <option value="energy">Kinetic vs. Potential Energy</option>
                    </select>
                </div>
                <canvas id="graphCanvas" width="600" height="455"></canvas>
            </div>
        </div>

        <div class="status-bar" id="statusText">
            Press <strong>Play</strong> to release the pendulum bob.
        </div>

    </div>

    <script>
    const LENGTH_M = __LENGTH_M__;
    const INITIAL_ANGLE_DEG = __INITIAL_ANGLE_DEG__;
    const INITIAL_ANGLE_RAD = (INITIAL_ANGLE_DEG * Math.PI) / 180;
    const GRAVITY = __GRAVITY__;
    const DAMPING = __DAMPING__;
    const SHOW_GRAPH = __SHOW_GRAPH__;

    const canvas = document.getElementById("pendulumCanvas");
    const ctx = canvas.getContext("2d");

    const graphCanvas = document.getElementById("graphCanvas");
    const gctx = graphCanvas ? graphCanvas.getContext("2d") : null;

    let theta = INITIAL_ANGLE_RAD;
    let omega = 0;
    let elapsedTime = 0;
    let completedSwings = 0;
    let prevOmega = 0;
    let isRunning = false;
    let lastTimestamp = null;
    let lastRecordedTime = -1;
    let trail = [];
    let history = [];

    const pivotX = canvas.width / 2;
    const pivotY = 72;
    const pixelsPerMeter = 120;
    const stringPx = 80 + LENGTH_M * pixelsPerMeter;
    const bobRadius = 22;

    // Initial total mechanical energy per unit mass: E0 = g * L * (1 - cos(theta0))
    const initialEnergy = Math.max(GRAVITY * LENGTH_M * (1 - Math.cos(INITIAL_ANGLE_RAD)), 0.001);

    function derivatives(th, om) {
        const dTheta = om;
        const dOmega = -(GRAVITY / LENGTH_M) * Math.sin(th) - DAMPING * om;
        return [dTheta, dOmega];
    }

    function stepPhysics(dt) {
        const [k1_th, k1_om] = derivatives(theta, omega);
        const [k2_th, k2_om] = derivatives(theta + 0.5 * dt * k1_th, omega + 0.5 * dt * k1_om);
        const [k3_th, k3_om] = derivatives(theta + 0.5 * dt * k2_th, omega + 0.5 * dt * k2_om);
        const [k4_th, k4_om] = derivatives(theta + dt * k3_th, omega + dt * k3_om);

        prevOmega = omega;
        theta += (dt / 6) * (k1_th + 2 * k2_th + 2 * k3_th + k4_th);
        omega += (dt / 6) * (k1_om + 2 * k2_om + 2 * k3_om + k4_om);
        elapsedTime += dt;

        if (INITIAL_ANGLE_RAD > 0 && prevOmega > 0 && omega <= 0 && theta > 0.02) {
            completedSwings += 1;
        }
    }

    function recordDataPoint() {
        const deg = (theta * 180) / Math.PI;
        const pe = GRAVITY * LENGTH_M * (1 - Math.cos(theta));
        const ke = 0.5 * Math.pow(LENGTH_M * omega, 2);
        history.push({
            t: elapsedTime,
            deg: deg,
            omega: omega,
            ke: ke,
            pe: pe,
            totalE: ke + pe
        });
        lastRecordedTime = elapsedTime;
    }

    function drawBackground() {
        const bgGrad = ctx.createRadialGradient(
            pivotX, pivotY + 140, 40,
            pivotX, pivotY + 180, canvas.width * 0.65
        );
        bgGrad.addColorStop(0, "#1e293b");
        bgGrad.addColorStop(0.7, "#0f172a");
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

        // Top support beam
        const beamGrad = ctx.createLinearGradient(0, pivotY - 26, 0, pivotY);
        beamGrad.addColorStop(0, "#475569");
        beamGrad.addColorStop(1, "#1e293b");
        ctx.fillStyle = beamGrad;
        ctx.fillRect(pivotX - 180, pivotY - 24, 360, 24);
        ctx.strokeStyle = "#64748b";
        ctx.lineWidth = 1.5;
        ctx.strokeRect(pivotX - 180, pivotY - 24, 360, 24);

        // Vertical equilibrium line
        ctx.save();
        ctx.strokeStyle = "rgba(148, 163, 184, 0.25)";
        ctx.setLineDash([6, 6]);
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(pivotX, pivotY);
        ctx.lineTo(pivotX, canvas.height - 25);
        ctx.stroke();
        ctx.restore();

        // Protractor arc
        const arcRadius = 92;
        ctx.strokeStyle = "rgba(148, 163, 184, 0.28)";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.arc(pivotX, pivotY, arcRadius, 0, Math.PI);
        ctx.stroke();

        ctx.fillStyle = "rgba(148, 163, 184, 0.65)";
        ctx.font = "11px -apple-system, sans-serif";
        ctx.textAlign = "center";

        for (let deg = -75; deg <= 75; deg += 15) {
            const rad = (deg * Math.PI) / 180;
            const innerR = deg % 30 === 0 ? arcRadius - 8 : arcRadius - 4;
            const x1 = pivotX + innerR * Math.sin(rad);
            const y1 = pivotY + innerR * Math.cos(rad);
            const x2 = pivotX + arcRadius * Math.sin(rad);
            const y2 = pivotY + arcRadius * Math.cos(rad);

            ctx.beginPath();
            ctx.moveTo(x1, y1);
            ctx.lineTo(x2, y2);
            ctx.stroke();

            if (deg % 30 === 0) {
                const tx = pivotX + (arcRadius + 16) * Math.sin(rad);
                const ty = pivotY + (arcRadius + 16) * Math.cos(rad) + 4;
                ctx.fillText(`${Math.abs(deg)}°`, tx, ty);
            }
        }

        // Swept angle sector
        if (Math.abs(theta) > 0.005) {
            ctx.fillStyle = "rgba(59, 130, 246, 0.16)";
            ctx.beginPath();
            ctx.moveTo(pivotX, pivotY);
            const startA = Math.PI / 2 - theta;
            const endA = Math.PI / 2;
            ctx.arc(pivotX, pivotY, arcRadius, Math.min(startA, endA), Math.max(startA, endA));
            ctx.closePath();
            ctx.fill();
        }
    }

    function drawPendulum() {
        const bobX = pivotX + stringPx * Math.sin(theta);
        const bobY = pivotY + stringPx * Math.cos(theta);

        // Motion trail
        if (document.getElementById("showTrail").checked && trail.length > 1) {
            for (let i = 1; i < trail.length; i++) {
                const alpha = (i / trail.length) * 0.45;
                ctx.strokeStyle = `rgba(96, 165, 250, ${alpha})`;
                ctx.lineWidth = (i / trail.length) * 5;
                ctx.lineCap = "round";
                ctx.beginPath();
                ctx.moveTo(trail[i - 1].x, trail[i - 1].y);
                ctx.lineTo(trail[i].x, trail[i].y);
                ctx.stroke();
            }
        }

        // String / Rod
        ctx.strokeStyle = "#cbd5e1";
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.moveTo(pivotX, pivotY);
        ctx.lineTo(bobX, bobY);
        ctx.stroke();

        // Pivot pin
        ctx.fillStyle = "#94a3b8";
        ctx.beginPath();
        ctx.arc(pivotX, pivotY, 7, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = "#0f172a";
        ctx.lineWidth = 2;
        ctx.stroke();

        // Spherical bob
        ctx.save();
        ctx.shadowColor = "rgba(0, 0, 0, 0.45)";
        ctx.shadowBlur = 14;
        ctx.shadowOffsetY = 6;

        const bobGrad = ctx.createRadialGradient(
            bobX - bobRadius * 0.35, bobY - bobRadius * 0.35, 3,
            bobX, bobY, bobRadius
        );
        bobGrad.addColorStop(0, "#93c5fd");
        bobGrad.addColorStop(0.35, "#2563eb");
        bobGrad.addColorStop(0.85, "#1e3a8a");
        bobGrad.addColorStop(1, "#172554");

        ctx.fillStyle = bobGrad;
        ctx.beginPath();
        ctx.arc(bobX, bobY, bobRadius, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        ctx.strokeStyle = "rgba(191, 219, 254, 0.5)";
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.arc(bobX, bobY, bobRadius, 0, Math.PI * 2);
        ctx.stroke();

        const midX = (pivotX + bobX) / 2 + 14 * Math.cos(theta);
        const midY = (pivotY + bobY) / 2 - 14 * Math.sin(theta);
        ctx.fillStyle = "rgba(203, 213, 225, 0.8)";
        ctx.font = "600 12px -apple-system, sans-serif";
        ctx.fillText(`${LENGTH_M.toFixed(1)} m`, midX, midY);
    }

    function drawGraph() {
        if (!SHOW_GRAPH || !gctx) return;

        const w = graphCanvas.width;
        const h = graphCanvas.height;
        gctx.clearRect(0, 0, w, h);

        const mode = document.getElementById("graphMode").value;
        const titleEl = document.getElementById("graphTitle");

        const padLeft = 64;
        const padRight = 24;
        const padTop = 32;
        const padBottom = 46;
        const plotW = w - padLeft - padRight;
        const plotH = h - padTop - padBottom;

        // Sliding 12-second window once time exceeds 12s so waves stay crisp and readable
        const windowDuration = 12.0;
        const tMax = Math.max(windowDuration, elapsedTime);
        const tMin = Math.max(0, tMax - windowDuration);

        const mapX = t => padLeft + ((t - tMin) / (tMax - tMin)) * plotW;

        let minVal, maxVal, yLabel;
        if (mode === "angle") {
            titleEl.innerText = "Time vs. Swing Angle";
            const bound = Math.max(INITIAL_ANGLE_DEG * 1.15, 10);
            minVal = -bound;
            maxVal = bound;
            yLabel = "Angle (degrees)";
        } else if (mode === "omega") {
            titleEl.innerText = "Time vs. Angular Velocity";
            const maxOmegaEst = Math.sqrt(2 * (GRAVITY / LENGTH_M) * (1 - Math.cos(INITIAL_ANGLE_RAD))) * 1.2;
            const bound = Math.max(maxOmegaEst, 0.5);
            minVal = -bound;
            maxVal = bound;
            yLabel = "Angular Velocity (rad/s)";
        } else {
            titleEl.innerText = "Time vs. Mechanical Energy";
            minVal = 0;
            maxVal = initialEnergy * 1.18;
            yLabel = "Specific Energy (J/kg)";
        }

        const mapY = v => padTop + plotH - ((v - minVal) / (maxVal - minVal || 1)) * plotH;

        // Horizontal grid lines & Y-axis labels
        gctx.strokeStyle = "#e2e8f0";
        gctx.lineWidth = 1;
        gctx.fillStyle = "#64748b";
        gctx.font = "12px -apple-system, sans-serif";
        gctx.textAlign = "right";

        const gridSteps = 4;
        for (let i = 0; i <= gridSteps; i++) {
            const frac = i / gridSteps;
            const y = padTop + plotH - frac * plotH;
            const val = minVal + frac * (maxVal - minVal);

            gctx.beginPath();
            gctx.moveTo(padLeft, y);
            gctx.lineTo(w - padRight, y);
            gctx.stroke();

            gctx.fillText(val.toFixed(1), padLeft - 10, y + 4);
        }

        // Zero equilibrium line for signed plots
        if (minVal < 0 && maxVal > 0) {
            const zeroY = mapY(0);
            gctx.strokeStyle = "#cbd5e1";
            gctx.lineWidth = 1.5;
            gctx.beginPath();
            gctx.moveTo(padLeft, zeroY);
            gctx.lineTo(w - padRight, zeroY);
            gctx.stroke();
        }

        // X-axis ticks
        gctx.textAlign = "center";
        for (let i = 0; i <= 4; i++) {
            const t = tMin + ((tMax - tMin) * i) / 4;
            const x = mapX(t);
            gctx.fillText(t.toFixed(1) + "s", x, padTop + plotH + 20);
        }

        // Axes frame
        gctx.strokeStyle = "#94a3b8";
        gctx.lineWidth = 1.5;
        gctx.beginPath();
        gctx.moveTo(padLeft, padTop);
        gctx.lineTo(padLeft, padTop + plotH);
        gctx.lineTo(w - padRight, padTop + plotH);
        gctx.stroke();

        // Axis titles
        gctx.fillStyle = "#334155";
        gctx.font = "600 12px -apple-system, sans-serif";
        gctx.fillText("Time (seconds)", padLeft + plotW / 2, h - 8);

        gctx.save();
        gctx.translate(16, padTop + plotH / 2);
        gctx.rotate(-Math.PI / 2);
        gctx.fillText(yLabel, 0, 0);
        gctx.restore();

        // Filter visible history points inside time window
        const visiblePts = history.filter(pt => pt.t >= tMin);
        if (visiblePts.length === 0) return;

        function plotSeries(accessor, color, lineWidth = 2.6, dashed = false) {
            gctx.save();
            gctx.strokeStyle = color;
            gctx.lineWidth = lineWidth;
            if (dashed) gctx.setLineDash([5, 4]);
            gctx.beginPath();

            visiblePts.forEach((pt, idx) => {
                const x = mapX(pt.t);
                const y = mapY(accessor(pt));
                if (idx === 0) gctx.moveTo(x, y);
                else gctx.lineTo(x, y);
            });
            gctx.stroke();
            gctx.restore();

            const last = visiblePts[visiblePts.length - 1];
            gctx.fillStyle = color;
            gctx.beginPath();
            gctx.arc(mapX(last.t), mapY(accessor(last)), 4.5, 0, Math.PI * 2);
            gctx.fill();
        }

        if (mode === "angle") {
            plotSeries(pt => pt.deg, "#2563eb", 2.8);
        } else if (mode === "omega") {
            plotSeries(pt => pt.omega, "#7c3aed", 2.8);
        } else {
            plotSeries(pt => pt.ke, "#16a34a", 2.4);
            plotSeries(pt => pt.pe, "#d97706", 2.4);
            plotSeries(pt => pt.totalE, "#475569", 1.8, true);

            // Compact top legend for energy mode
            gctx.font = "600 11px -apple-system, sans-serif";
            gctx.textAlign = "left";
            gctx.fillStyle = "#16a34a";
            gctx.fillText("● Kinetic", padLeft + 10, 18);
            gctx.fillStyle = "#d97706";
            gctx.fillText("● Potential", padLeft + 80, 18);
            gctx.fillStyle = "#475569";
            gctx.fillText("--- Total", padLeft + 162, 18);
        }
    }

    function updateUI() {
        const deg = (theta * 180) / Math.PI;
        document.getElementById("angleVal").innerText = deg.toFixed(1) + "°";
        document.getElementById("cycleCount").innerText = completedSwings;
        document.getElementById("timeElapsed").innerText = elapsedTime.toFixed(2) + " s";

        const statusEl = document.getElementById("statusText");
        if (!isRunning && elapsedTime === 0) {
            statusEl.innerHTML = `Pendulum held at <strong>${deg.toFixed(0)}°</strong>. Press <strong>Play</strong> to release.`;
        } else if (DAMPING > 0 && Math.abs(theta) < 0.01 && Math.abs(omega) < 0.01) {
            statusEl.innerHTML = "Air resistance has brought the pendulum to rest at the equilibrium position.";
        } else if (Math.abs(deg) < 2.0) {
            statusEl.innerHTML = "Passing through the <strong>lowest point (equilibrium)</strong> at maximum speed.";
        } else {
            statusEl.innerHTML = DAMPING === 0
                ? "Swinging continuously between equal heights with no energy loss."
                : "Swinging with air resistance — maximum swing height gradually decreases.";
        }
    }

    function render() {
        drawBackground();
        drawPendulum();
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
        const totalDt = dtReal * speed;

        const subSteps = 8;
        const subDt = totalDt / subSteps;
        for (let i = 0; i < subSteps; i++) {
            stepPhysics(subDt);
        }

        const bobX = pivotX + stringPx * Math.sin(theta);
        const bobY = pivotY + stringPx * Math.cos(theta);
        trail.push({ x: bobX, y: bobY });
        if (trail.length > 75) trail.shift();

        if (elapsedTime - lastRecordedTime >= 0.025) {
            recordDataPoint();
            // Keep history bounded to last ~25 seconds for smooth performance
            if (history.length > 1000) {
                history.shift();
            }
        }

        render();
        requestAnimationFrame(loop);
    }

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
        lastTimestamp = null;
        theta = INITIAL_ANGLE_RAD;
        omega = 0;
        prevOmega = 0;
        elapsedTime = 0;
        completedSwings = 0;
        history = [];
        trail = [{
            x: pivotX + stringPx * Math.sin(theta),
            y: pivotY + stringPx * Math.cos(theta)
        }];
        recordDataPoint();
        render();
    }

    resetSim();
    </script>
    </body>
    </html>
    """

    html = html.replace("__LENGTH_M__", str(length_m))
    html = html.replace("__INITIAL_ANGLE_DEG__", str(initial_angle_deg))
    html = html.replace("__GRAVITY__", str(gravity))
    html = html.replace("__DAMPING__", str(damping))
    html = html.replace("__SHOW_GRAPH__", "true" if show_graph else "false")
    html = html.replace("__GRID_COLS__", "1.1fr 1fr" if show_graph else "1fr")
    html = html.replace("__GRAPH_DISPLAY__", "flex" if show_graph else "none")

    show(html, 755)


def parameters():
    global damping, damping_label, damping_map, gravity, gravity_map, gravity_preset, initial_angle_deg, length_m

    # ---------------------------------------
    # SHARED SIDEBAR PARAMETERS
    # ---------------------------------------

    st.sidebar.header("Pendulum Parameters")

    length_m = st.sidebar.slider(
        "String length (meters)",
        min_value=0.2,
        max_value=3.0,
        value=1.5,
        step=0.1
    )

    initial_angle_deg = st.sidebar.slider(
        "Release angle (degrees)",
        min_value=5,
        max_value=85,
        value=35,
        step=1
    )

    gravity_preset = st.sidebar.selectbox(
        "Environment (Gravity)",
        options=[
            "Earth (9.81 m/s²)",
            "Moon (1.62 m/s²)",
            "Mars (3.72 m/s²)",
            "Jupiter (24.79 m/s²)"
        ],
        index=0
    )

    gravity_map = {
        "Earth (9.81 m/s²)": 9.81,
        "Moon (1.62 m/s²)": 1.62,
        "Mars (3.72 m/s²)": 3.72,
        "Jupiter (24.79 m/s²)": 24.79
    }
    gravity = gravity_map[gravity_preset]

    damping_label = st.sidebar.select_slider(
        "Air resistance (Damping)",
        options=["None (Ideal)", "Low", "Medium", "High"],
        value="None (Ideal)"
    )

    damping_map = {
        "None (Ideal)": 0.0,
        "Low": 0.08,
        "Medium": 0.25,
        "High": 0.60
    }
    damping = damping_map[damping_label]


# ---------------------------------------
# TWO STREAMLIT PAGES
# ---------------------------------------

def page_simulation_only():
    render_pendulum(length_m, initial_angle_deg, gravity, damping, show_graph=False)


def page_simulation_with_graph():
    render_pendulum(length_m, initial_angle_deg, gravity, damping, show_graph=True)
