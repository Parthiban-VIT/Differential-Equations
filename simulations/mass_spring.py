import streamlit as st
from academic import show
import math


# ---------------------------------------
# SHARED SIMULATION ENGINE
# ---------------------------------------

def render_spring_system(
    mass_kg: float,
    spring_k: float,
    damping_c: float,
    initial_disp_cm: float,
    show_graph: bool = False,
    forced_mode: bool = False,
    drive_force_n: float = 0.0,
    drive_freq_hz: float = 0.5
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
        .btn-play { background: #0284c7; color: white; }
        .btn-play:hover { background: #0369a1; }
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
        canvas#springCanvas {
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
            border-left: 4px solid #0284c7;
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
                    <input type="checkbox" id="showVectors" checked onchange="render()"> Force Arrows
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
                <p class="stat-label">Displacement</p>
                <p class="stat-value" id="dispVal">0.0 cm</p>
            </div>
            <div class="stat-card">
                <p class="stat-label" id="secondMetricLabel">Velocity</p>
                <p class="stat-value" id="secondMetricVal">0.00 m/s</p>
            </div>
            <div class="stat-card">
                <p class="stat-label">Elapsed Time</p>
                <p class="stat-value" id="timeElapsed">0.00 s</p>
            </div>
        </div>

        <div class="main-stage">
            <div class="canvas-container">
                <canvas id="springCanvas" width="900" height="520"></canvas>
            </div>

            <div class="graph-container">
                <div class="graph-header">
                    <p class="graph-title" id="graphTitle">Time vs. Displacement</p>
                    <select id="graphMode" class="graph-select" onchange="drawGraph()">
                        __GRAPH_OPTIONS__
                    </select>
                </div>
                <canvas id="graphCanvas" width="600" height="455"></canvas>
            </div>
        </div>

        <div class="status-bar" id="statusText">
            Press <strong>Play</strong> to start the simulation.
        </div>

    </div>

    <script>
    const MASS = __MASS__;
    const SPRING_K = __SPRING_K__;
    const DAMPING_C = __DAMPING_C__;
    const INITIAL_X_CM = __INITIAL_X_CM__;
    const INITIAL_X_M = INITIAL_X_CM / 100.0;
    const SHOW_GRAPH = __SHOW_GRAPH__;
    const FORCED_MODE = __FORCED_MODE__;
    const DRIVE_FORCE = __DRIVE_FORCE__;
    const DRIVE_FREQ_HZ = __DRIVE_FREQ_HZ__;
    const DRIVE_OMEGA = 2 * Math.PI * DRIVE_FREQ_HZ;
    const NATURAL_FREQ_HZ = Math.sqrt(SPRING_K / MASS) / (2 * Math.PI);

    const canvas = document.getElementById("springCanvas");
    const ctx = canvas.getContext("2d");

    const graphCanvas = document.getElementById("graphCanvas");
    const gctx = graphCanvas ? graphCanvas.getContext("2d") : null;

    let x = INITIAL_X_M;
    let v = 0.0;
    let elapsedTime = 0.0;
    let isRunning = false;
    let lastTimestamp = null;
    let lastRecordedTime = -1;
    let history = [];
    let peakDispCm = Math.abs(INITIAL_X_CM);

    if (FORCED_MODE) {
        document.getElementById("secondMetricLabel").innerText = "Peak Amplitude";
    }

    const centerX = canvas.width / 2;
    const baseCeilingY = 62;
    const equilibriumY = 285;
    const pixelsPerMeter = FORCED_MODE ? 620 : 820;
    const blockWidth = 148;
    const blockHeight = 66;

    const initialEnergy = Math.max(0.5 * SPRING_K * INITIAL_X_M * INITIAL_X_M, 0.01);

    function getDriverOffsetM(t) {
        if (!FORCED_MODE || DRIVE_FORCE === 0) return 0;
        // Visual crank motion proportional to driving force
        const visualAmpM = Math.min(0.035, (DRIVE_FORCE / SPRING_K) * 0.45);
        return visualAmpM * Math.sin(DRIVE_OMEGA * t);
    }

    function derivatives(pos, vel, t) {
        const externalForce = FORCED_MODE ? DRIVE_FORCE * Math.sin(DRIVE_OMEGA * t) : 0.0;
        const dx = vel;
        const dv = (externalForce - SPRING_K * pos - DAMPING_C * vel) / MASS;
        return [dx, dv];
    }

    function stepPhysics(dt) {
        const [k1_x, k1_v] = derivatives(x, v, elapsedTime);
        const [k2_x, k2_v] = derivatives(x + 0.5 * dt * k1_x, v + 0.5 * dt * k1_v, elapsedTime + 0.5 * dt);
        const [k3_x, k3_v] = derivatives(x + 0.5 * dt * k2_x, v + 0.5 * dt * k2_v, elapsedTime + 0.5 * dt);
        const [k4_x, k4_v] = derivatives(x + dt * k3_x, v + dt * k3_v, elapsedTime + dt);

        x += (dt / 6) * (k1_x + 2 * k2_x + 2 * k3_x + k4_x);
        v += (dt / 6) * (k1_v + 2 * k2_v + 2 * k3_v + k4_v);
        elapsedTime += dt;

        const absCm = Math.abs(x * 100.0);
        if (absCm > peakDispCm) {
            peakDispCm = absCm;
        }
    }

    function recordDataPoint() {
        const cm = x * 100.0;
        const pe = 0.5 * SPRING_K * x * x;
        const ke = 0.5 * MASS * v * v;
        const fDrive = FORCED_MODE ? DRIVE_FORCE * Math.sin(DRIVE_OMEGA * elapsedTime) : 0;
        history.push({
            t: elapsedTime,
            cm: cm,
            vel: v,
            ke: ke,
            pe: pe,
            totalE: ke + pe,
            fDrive: fDrive
        });
        lastRecordedTime = elapsedTime;
    }

    function drawBackground(ceilingY) {
        const bgGrad = ctx.createRadialGradient(
            centerX, equilibriumY, 50,
            centerX, equilibriumY, canvas.width * 0.65
        );
        bgGrad.addColorStop(0, "#1e293b");
        bgGrad.addColorStop(0.75, "#0f172a");
        bgGrad.addColorStop(1, "#090d16");

        ctx.fillStyle = bgGrad;
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        ctx.strokeStyle = "rgba(255, 255, 255, 0.03)";
        ctx.lineWidth = 1;
        const step = 42;
        for (let gx = 0; gx < canvas.width; gx += step) {
            ctx.beginPath();
            ctx.moveTo(gx, 0);
            ctx.lineTo(gx, canvas.height);
            ctx.stroke();
        }
        for (let gy = 0; gy < canvas.height; gy += step) {
            ctx.beginPath();
            ctx.moveTo(0, gy);
            ctx.lineTo(canvas.width, gy);
            ctx.stroke();
        }

        // Fixed top frame in Forced Mode (motor housing)
        if (FORCED_MODE) {
            ctx.fillStyle = "#334155";
            ctx.fillRect(centerX - 190, 14, 380, 14);

            // Oscillating actuator plate
            const plateGrad = ctx.createLinearGradient(0, ceilingY - 20, 0, ceilingY);
            plateGrad.addColorStop(0, "#f97316");
            plateGrad.addColorStop(1, "#c2410c");
            ctx.fillStyle = plateGrad;
            ctx.beginPath();
            ctx.roundRect(centerX - 135, ceilingY - 20, 270, 20, 6);
            ctx.fill();

            // Guide rods from fixed frame to actuator plate
            ctx.strokeStyle = "#94a3b8";
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.moveTo(centerX - 110, 28);
            ctx.lineTo(centerX - 110, ceilingY - 20);
            ctx.moveTo(centerX + 110, 28);
            ctx.lineTo(centerX + 110, ceilingY - 20);
            ctx.stroke();

            ctx.fillStyle = "#fed7aa";
            ctx.font = "600 11px -apple-system, sans-serif";
            ctx.textAlign = "center";
            ctx.fillText(`External Motor Driver (${DRIVE_FREQ_HZ.toFixed(2)} Hz)`, centerX, ceilingY - 6);
        } else {
            const beamGrad = ctx.createLinearGradient(0, ceilingY - 24, 0, ceilingY);
            beamGrad.addColorStop(0, "#475569");
            beamGrad.addColorStop(1, "#1e293b");
            ctx.fillStyle = beamGrad;
            ctx.fillRect(centerX - 180, ceilingY - 24, 360, 24);
            ctx.strokeStyle = "#64748b";
            ctx.lineWidth = 1.5;
            ctx.strokeRect(centerX - 180, ceilingY - 24, 360, 24);

            ctx.strokeStyle = "rgba(148, 163, 184, 0.35)";
            for (let hx = centerX - 170; hx <= centerX + 165; hx += 16) {
                ctx.beginPath();
                ctx.moveTo(hx, ceilingY - 24);
                ctx.lineTo(hx + 10, ceilingY - 34);
                ctx.stroke();
            }
        }

        // Equilibrium reference line
        ctx.save();
        ctx.strokeStyle = "rgba(56, 189, 248, 0.45)";
        ctx.setLineDash([7, 6]);
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(centerX - 220, equilibriumY);
        ctx.lineTo(centerX + 220, equilibriumY);
        ctx.stroke();
        ctx.restore();

        ctx.fillStyle = "#38bdf8";
        ctx.font = "600 12px -apple-system, sans-serif";
        ctx.textAlign = "right";
        ctx.fillText("Equilibrium (0 cm)", centerX - 98, equilibriumY - 7);

        // Vertical ruler scale
        const rulerX = centerX + 155;
        const maxCm = FORCED_MODE ? 20 : 15;
        const rulerHalfPx = (maxCm / 100.0) * pixelsPerMeter;

        ctx.strokeStyle = "rgba(148, 163, 184, 0.35)";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(rulerX, equilibriumY - rulerHalfPx);
        ctx.lineTo(rulerX, equilibriumY + rulerHalfPx);
        ctx.stroke();

        ctx.fillStyle = "rgba(148, 163, 184, 0.75)";
        ctx.font = "11px -apple-system, sans-serif";
        ctx.textAlign = "left";

        for (let cm = -maxCm; cm <= maxCm; cm += 5) {
            const ry = equilibriumY + (cm / 100.0) * pixelsPerMeter;
            ctx.beginPath();
            ctx.moveTo(rulerX, ry);
            ctx.lineTo(rulerX + (cm === 0 ? 12 : 7), ry);
            ctx.stroke();

            const sign = cm > 0 ? "+" : "";
            ctx.fillText(`${sign}${cm} cm`, rulerX + 15, ry + 4);
        }
    }

    function drawCoilSpring(xPos, topY, bottomY) {
        const coils = 12;
        const coilWidth = 21;
        const endLead = 16;
        const span = Math.max(bottomY - topY - endLead * 2, 18);
        const stepY = span / coils;

        ctx.fillStyle = "#94a3b8";
        ctx.beginPath();
        ctx.arc(xPos, topY, 5, 0, Math.PI * 2);
        ctx.arc(xPos, bottomY, 5, 0, Math.PI * 2);
        ctx.fill();

        ctx.save();
        ctx.lineCap = "round";
        ctx.lineJoin = "round";

        ctx.strokeStyle = "rgba(0, 0, 0, 0.45)";
        ctx.lineWidth = 5;
        ctx.beginPath();
        ctx.moveTo(xPos + 3, topY + 3);
        ctx.lineTo(xPos + 3, topY + endLead + 3);
        for (let i = 0; i < coils; i++) {
            const y1 = topY + endLead + i * stepY;
            const yMid = y1 + stepY * 0.5;
            const y2 = y1 + stepY;
            const dir = i % 2 === 0 ? 1 : -1;
            ctx.lineTo(xPos + dir * coilWidth + 3, yMid + 3);
            ctx.lineTo(xPos + 3, y2 + 3);
        }
        ctx.lineTo(xPos + 3, bottomY + 3);
        ctx.stroke();

        ctx.strokeStyle = "#e2e8f0";
        ctx.lineWidth = 3.5;
        ctx.beginPath();
        ctx.moveTo(xPos, topY);
        ctx.lineTo(xPos, topY + endLead);
        for (let i = 0; i < coils; i++) {
            const y1 = topY + endLead + i * stepY;
            const yMid = y1 + stepY * 0.5;
            const y2 = y1 + stepY;
            const dir = i % 2 === 0 ? 1 : -1;
            ctx.lineTo(xPos + dir * coilWidth, yMid);
            ctx.lineTo(xPos, y2);
        }
        ctx.lineTo(xPos, bottomY);
        ctx.stroke();
        ctx.restore();
    }

    function drawDamper(xPos, topY, bottomY) {
        const cylTop = topY + 20;
        const cylHeight = 125;
        const cylWidth = 26;

        ctx.strokeStyle = "#94a3b8";
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.moveTo(xPos, topY);
        ctx.lineTo(xPos, cylTop);
        ctx.stroke();

        const fluidGrad = ctx.createLinearGradient(xPos - cylWidth / 2, 0, xPos + cylWidth / 2, 0);
        fluidGrad.addColorStop(0, "rgba(245, 158, 11, 0.25)");
        fluidGrad.addColorStop(0.5, "rgba(251, 191, 36, 0.45)");
        fluidGrad.addColorStop(1, "rgba(245, 158, 11, 0.25)");

        ctx.fillStyle = DAMPING_C > 0 ? fluidGrad : "rgba(148, 163, 184, 0.12)";
        ctx.fillRect(xPos - cylWidth / 2, cylTop, cylWidth, cylHeight);

        ctx.strokeStyle = "#cbd5e1";
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.moveTo(xPos - cylWidth / 2, cylTop + cylHeight);
        ctx.lineTo(xPos - cylWidth / 2, cylTop);
        ctx.lineTo(xPos + cylWidth / 2, cylTop);
        ctx.lineTo(xPos + cylWidth / 2, cylTop + cylHeight);
        ctx.stroke();

        const pistonY = Math.min(Math.max(bottomY - 108, cylTop + 14), cylTop + cylHeight - 10);
        ctx.fillStyle = DAMPING_C > 0 ? "#f59e0b" : "#64748b";
        ctx.fillRect(xPos - cylWidth / 2 + 3, pistonY - 4, cylWidth - 6, 8);

        ctx.strokeStyle = "#94a3b8";
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.moveTo(xPos, pistonY + 4);
        ctx.lineTo(xPos, bottomY);
        ctx.stroke();

        ctx.fillStyle = "#94a3b8";
        ctx.beginPath();
        ctx.arc(xPos, topY, 5, 0, Math.PI * 2);
        ctx.arc(xPos, bottomY, 5, 0, Math.PI * 2);
        ctx.fill();
    }

    function drawForceArrow(xPos, yPos, forceVal, color, label, alignRight = false) {
        if (Math.abs(forceVal) < 0.12) return;

        const maxArrow = 80;
        const len = Math.max(-maxArrow, Math.min(maxArrow, forceVal * 5.0));
        const endY = yPos + len;
        const dir = Math.sign(len);

        ctx.save();
        ctx.strokeStyle = color;
        ctx.fillStyle = color;
        ctx.lineWidth = 3;

        ctx.beginPath();
        ctx.moveTo(xPos, yPos);
        ctx.lineTo(xPos, endY);
        ctx.stroke();

        ctx.beginPath();
        ctx.moveTo(xPos, endY + dir * 7);
        ctx.lineTo(xPos - 6, endY - dir * 3);
        ctx.lineTo(xPos + 6, endY - dir * 3);
        ctx.closePath();
        ctx.fill();

        ctx.font = "600 11px -apple-system, sans-serif";
        ctx.textAlign = alignRight ? "right" : "left";
        ctx.fillText(label, alignRight ? xPos - 10 : xPos + 10, endY + dir * 4);
        ctx.restore();
    }

    function drawSystem(ceilingY) {
        // Clamp visual displacement so extreme resonance never clips off-screen
        const clampedX = Math.max(-0.24, Math.min(0.24, x));
        const massCenterY = equilibriumY + clampedX * pixelsPerMeter;
        const blockTopY = massCenterY - blockHeight / 2;

        const springX = centerX - 36;
        const damperX = centerX + 36;

        drawCoilSpring(springX, ceilingY, blockTopY);
        drawDamper(damperX, ceilingY, blockTopY);

        ctx.save();
        ctx.shadowColor = "rgba(0, 0, 0, 0.5)";
        ctx.shadowBlur = 16;
        ctx.shadowOffsetY = 8;

        const blockGrad = ctx.createLinearGradient(
            centerX - blockWidth / 2, blockTopY,
            centerX + blockWidth / 2, blockTopY + blockHeight
        );
        blockGrad.addColorStop(0, "#38bdf8");
        blockGrad.addColorStop(0.45, "#0284c7");
        blockGrad.addColorStop(1, "#0369a1");

        ctx.fillStyle = blockGrad;
        ctx.beginPath();
        ctx.roundRect(centerX - blockWidth / 2, blockTopY, blockWidth, blockHeight, 10);
        ctx.fill();
        ctx.restore();

        ctx.strokeStyle = "#7dd3fc";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.roundRect(centerX - blockWidth / 2, blockTopY, blockWidth, blockHeight, 10);
        ctx.stroke();

        ctx.fillStyle = "#ffffff";
        ctx.beginPath();
        ctx.arc(centerX, massCenterY, 4, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = "#ffffff";
        ctx.font = "700 16px -apple-system, sans-serif";
        ctx.textAlign = "center";
        ctx.fillText(`${MASS.toFixed(1)} kg`, centerX, massCenterY + 6);

        if (document.getElementById("showVectors").checked) {
            const fSpring = -SPRING_K * x;
            const fDamper = -DAMPING_C * v;
            drawForceArrow(centerX - blockWidth / 2 - 20, massCenterY, fSpring, "#38bdf8", "Spring", true);
            drawForceArrow(centerX + blockWidth / 2 + 20, massCenterY, fDamper, "#fbbf24", "Damper", false);

            if (FORCED_MODE && DRIVE_FORCE > 0) {
                const fDrive = DRIVE_FORCE * Math.sin(DRIVE_OMEGA * elapsedTime);
                drawForceArrow(centerX, massCenterY, fDrive, "#fb923c", "Driver", false);
            }
        }
    }

    function drawResonanceCurve() {
        const w = graphCanvas.width;
        const h = graphCanvas.height;
        gctx.clearRect(0, 0, w, h);

        document.getElementById("graphTitle").innerText = "Steady-State Amplitude vs. Driving Frequency";

        const padLeft = 64;
        const padRight = 24;
        const padTop = 32;
        const padBottom = 46;
        const plotW = w - padLeft - padRight;
        const plotH = h - padTop - padBottom;

        const maxFreq = Math.max(NATURAL_FREQ_HZ * 2.4, DRIVE_FREQ_HZ * 1.3, 1.5);
        const effDamping = Math.max(DAMPING_C, 0.35); // prevent infinite spike on chart
        const fDrive = Math.max(DRIVE_FORCE, 1.0);

        // Compute steady-state amplitude curve A(f) in cm
        const samples = 220;
        const curvePts = [];
        let maxAmpCm = 5;

        for (let i = 0; i <= samples; i++) {
            const f = (maxFreq * i) / samples;
            const wDrive = 2 * Math.PI * f;
            const denom = Math.sqrt(
                Math.pow(SPRING_K - MASS * wDrive * wDrive, 2) +
                Math.pow(effDamping * wDrive, 2)
            );
            const ampCm = (fDrive / denom) * 100.0;
            curvePts.push({ f, ampCm });
            if (ampCm > maxAmpCm) maxAmpCm = ampCm;
        }

        const yMax = maxAmpCm * 1.15;
        const mapX = f => padLeft + (f / maxFreq) * plotW;
        const mapY = a => padTop + plotH - (a / yMax) * plotH;

        // Horizontal grid
        gctx.strokeStyle = "#e2e8f0";
        gctx.lineWidth = 1;
        gctx.fillStyle = "#64748b";
        gctx.font = "12px -apple-system, sans-serif";
        gctx.textAlign = "right";

        for (let i = 0; i <= 4; i++) {
            const frac = i / 4;
            const y = padTop + plotH - frac * plotH;
            gctx.beginPath();
            gctx.moveTo(padLeft, y);
            gctx.lineTo(w - padRight, y);
            gctx.stroke();
            gctx.fillText((frac * yMax).toFixed(1), padLeft - 10, y + 4);
        }

        // X-axis ticks
        gctx.textAlign = "center";
        for (let i = 0; i <= 4; i++) {
            const f = (maxFreq * i) / 4;
            gctx.fillText(f.toFixed(2) + " Hz", mapX(f), padTop + plotH + 20);
        }

        // Natural frequency vertical marker
        const natX = mapX(NATURAL_FREQ_HZ);
        if (natX >= padLeft && natX <= w - padRight) {
            gctx.save();
            gctx.strokeStyle = "#94a3b8";
            gctx.setLineDash([5, 4]);
            gctx.lineWidth = 1.5;
            gctx.beginPath();
            gctx.moveTo(natX, padTop);
            gctx.lineTo(natX, padTop + plotH);
            gctx.stroke();
            gctx.restore();

            gctx.fillStyle = "#475569";
            gctx.font = "600 11px -apple-system, sans-serif";
            gctx.fillText(`Natural Freq (${NATURAL_FREQ_HZ.toFixed(2)} Hz)`, natX, 18);
        }

        // Axes frame
        gctx.strokeStyle = "#94a3b8";
        gctx.lineWidth = 1.5;
        gctx.beginPath();
        gctx.moveTo(padLeft, padTop);
        gctx.lineTo(padLeft, padTop + plotH);
        gctx.lineTo(w - padRight, padTop + plotH);
        gctx.stroke();

        gctx.fillStyle = "#334155";
        gctx.font = "600 12px -apple-system, sans-serif";
        gctx.fillText("Driving Frequency (Hz)", padLeft + plotW / 2, h - 8);

        gctx.save();
        gctx.translate(16, padTop + plotH / 2);
        gctx.rotate(-Math.PI / 2);
        gctx.fillText("Steady-State Amplitude (cm)", 0, 0);
        gctx.restore();

        // Plot theoretical resonance curve
        gctx.strokeStyle = "#0284c7";
        gctx.lineWidth = 2.8;
        gctx.beginPath();
        curvePts.forEach((pt, idx) => {
            const px = mapX(pt.f);
            const py = mapY(pt.ampCm);
            if (idx === 0) gctx.moveTo(px, py);
            else gctx.lineTo(px, py);
        });
        gctx.stroke();

        // Highlight active driving frequency point
        const denomNow = Math.sqrt(
            Math.pow(SPRING_K - MASS * DRIVE_OMEGA * DRIVE_OMEGA, 2) +
            Math.pow(effDamping * DRIVE_OMEGA, 2)
        );
        const curSteadyAmp = (fDrive / denomNow) * 100.0;
        const curX = mapX(DRIVE_FREQ_HZ);
        const curY = mapY(curSteadyAmp);

        gctx.fillStyle = "#ea580c";
        gctx.beginPath();
        gctx.arc(curX, curY, 6, 0, Math.PI * 2);
        gctx.fill();
        gctx.strokeStyle = "#ffffff";
        gctx.lineWidth = 2;
        gctx.stroke();
    }

    function drawGraph() {
        if (!SHOW_GRAPH || !gctx) return;

        const mode = document.getElementById("graphMode").value;
        if (mode === "resonance") {
            drawResonanceCurve();
            return;
        }

        const w = graphCanvas.width;
        const h = graphCanvas.height;
        gctx.clearRect(0, 0, w, h);

        const titleEl = document.getElementById("graphTitle");

        const padLeft = 64;
        const padRight = 24;
        const padTop = 32;
        const padBottom = 46;
        const plotW = w - padLeft - padRight;
        const plotH = h - padTop - padBottom;

        const windowDuration = 12.0;
        const tMax = Math.max(windowDuration, elapsedTime);
        const tMin = Math.max(0, tMax - windowDuration);

        const mapX = t => padLeft + ((t - tMin) / (tMax - tMin)) * plotW;

        let minVal, maxVal, yLabel;
        if (mode === "disp") {
            titleEl.innerText = "Time vs. Displacement";
            const bound = Math.max(Math.abs(INITIAL_X_CM) * 1.2, peakDispCm * 1.15, 10);
            minVal = -bound;
            maxVal = bound;
            yLabel = "Displacement (cm)";
        } else if (mode === "vel") {
            titleEl.innerText = "Time vs. Velocity";
            const estVel = Math.max(Math.sqrt(SPRING_K / MASS) * Math.max(Math.abs(INITIAL_X_M), 0.1) * 1.3, 0.5);
            minVal = -estVel;
            maxVal = estVel;
            yLabel = "Velocity (m/s)";
        } else {
            titleEl.innerText = "Time vs. Mechanical Energy";
            const maxRecordedE = history.reduce((m, p) => Math.max(m, p.totalE), initialEnergy);
            minVal = 0;
            maxVal = maxRecordedE * 1.18;
            yLabel = "Energy (Joules)";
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

        if (mode === "disp") {
            plotSeries(pt => pt.cm, "#0284c7", 2.8);
        } else if (mode === "vel") {
            plotSeries(pt => pt.vel, "#7c3aed", 2.8);
        } else {
            plotSeries(pt => pt.ke, "#16a34a", 2.4);
            plotSeries(pt => pt.pe, "#d97706", 2.4);
            plotSeries(pt => pt.totalE, "#475569", 1.8, true);

            gctx.font = "600 11px -apple-system, sans-serif";
            gctx.textAlign = "left";
            gctx.fillStyle = "#16a34a";
            gctx.fillText("● Kinetic", padLeft + 10, 18);
            gctx.fillStyle = "#d97706";
            gctx.fillText("● Spring Potential", padLeft + 80, 18);
            gctx.fillStyle = "#475569";
            gctx.fillText("--- Total", padLeft + 195, 18);
        }
    }

    function updateUI() {
        const cm = x * 100.0;
        const sign = cm > 0.05 ? "+" : "";
        document.getElementById("dispVal").innerText = `${sign}${cm.toFixed(1)} cm`;
        document.getElementById("timeElapsed").innerText = `${elapsedTime.toFixed(2)} s`;

        if (FORCED_MODE) {
            document.getElementById("secondMetricVal").innerText = `${peakDispCm.toFixed(1)} cm`;
        } else {
            document.getElementById("secondMetricVal").innerText = `${v.toFixed(2)} m/s`;
        }

        const statusEl = document.getElementById("statusText");
        if (!isRunning && elapsedTime === 0) {
            statusEl.innerHTML = FORCED_MODE
                ? `Motor driver set to <strong>${DRIVE_FREQ_HZ.toFixed(2)} Hz</strong> (System natural frequency is <strong>${NATURAL_FREQ_HZ.toFixed(2)} Hz</strong>). Press <strong>Play</strong>.`
                : `Mass displaced by <strong>${sign}${cm.toFixed(0)} cm</strong>. Press <strong>Play</strong> to release.`;
        } else if (FORCED_MODE) {
            const ratio = DRIVE_FREQ_HZ / NATURAL_FREQ_HZ;
            if (Math.abs(ratio - 1.0) < 0.08 && DRIVE_FORCE > 0) {
                statusEl.innerHTML = "<strong>Resonance!</strong> Driving frequency matches the system's natural frequency — oscillation amplitude builds rapidly.";
            } else {
                statusEl.innerHTML = `Driven oscillation active at <strong>${DRIVE_FREQ_HZ.toFixed(2)} Hz</strong>.`;
            }
        } else if (DAMPING_C > 0 && Math.abs(x) < 0.001 && Math.abs(v) < 0.002) {
            statusEl.innerHTML = "Damping has absorbed the mechanical energy and settled the mass at equilibrium.";
        } else if (Math.abs(cm) < 0.5) {
            statusEl.innerHTML = "Passing through the <strong>equilibrium position</strong> where spring force is zero and speed peaks.";
        } else {
            statusEl.innerHTML = DAMPING_C === 0
                ? "Oscillating continuously with no energy loss."
                : "Damped motion in progress — hydraulic resistance opposes the block's velocity.";
        }
    }

    function render() {
        const driverOffsetPx = getDriverOffsetM(elapsedTime) * pixelsPerMeter;
        const activeCeilingY = baseCeilingY + driverOffsetPx;
        drawBackground(activeCeilingY);
        drawSystem(activeCeilingY);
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

        const subSteps = 10;
        const subDt = totalDt / subSteps;
        for (let i = 0; i < subSteps; i++) {
            stepPhysics(subDt);
        }

        if (elapsedTime - lastRecordedTime >= 0.025) {
            recordDataPoint();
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
        x = INITIAL_X_M;
        v = 0.0;
        elapsedTime = 0.0;
        lastRecordedTime = 0.0;
        peakDispCm = Math.abs(INITIAL_X_CM);
        history = [];
        recordDataPoint();
        render();
    }

    resetSim();
    </script>
    </body>
    </html>
    """

    if forced_mode:
        graph_options = """
            <option value="disp" selected>Displacement (cm)</option>
            <option value="resonance">Resonance Curve (Amplitude vs. Freq)</option>
            <option value="vel">Velocity (m/s)</option>
        """
    else:
        graph_options = """
            <option value="disp" selected>Displacement (cm)</option>
            <option value="vel">Velocity (m/s)</option>
            <option value="energy">Kinetic vs. Potential Energy</option>
        """

    html = html.replace("__MASS__", str(mass_kg))
    html = html.replace("__SPRING_K__", str(spring_k))
    html = html.replace("__DAMPING_C__", str(damping_c))
    html = html.replace("__INITIAL_X_CM__", str(initial_disp_cm))
    html = html.replace("__SHOW_GRAPH__", "true" if show_graph else "false")
    html = html.replace("__FORCED_MODE__", "true" if forced_mode else "false")
    html = html.replace("__DRIVE_FORCE__", str(drive_force_n))
    html = html.replace("__DRIVE_FREQ_HZ__", str(drive_freq_hz))
    html = html.replace("__GRID_COLS__", "1.1fr 1fr" if show_graph else "1fr")
    html = html.replace("__GRAPH_DISPLAY__", "flex" if show_graph else "none")
    html = html.replace("__GRAPH_OPTIONS__", graph_options)

    show(html, 755)


def parameters():
    global c_crit, damping_c, initial_disp_cm, mass_kg, regime_label, spring_k

    # ---------------------------------------
    # SHARED SIDEBAR PARAMETERS
    # ---------------------------------------

    st.sidebar.header("System Parameters")

    mass_kg = st.sidebar.slider(
        "Mass (kg)",
        min_value=0.5,
        max_value=10.0,
        value=2.0,
        step=0.5
    )

    spring_k = st.sidebar.slider(
        "Spring stiffness (N/m)",
        min_value=5.0,
        max_value=100.0,
        value=25.0,
        step=5.0
    )

    damping_c = st.sidebar.slider(
        "Damping coefficient (N·s/m)",
        min_value=0.0,
        max_value=40.0,
        value=1.5,
        step=0.5
    )

    initial_disp_cm = st.sidebar.slider(
        "Initial displacement (cm)",
        min_value=-15,
        max_value=15,
        value=12,
        step=1
    )

    c_crit = 2.0 * math.sqrt(spring_k * mass_kg)
    if damping_c == 0:
        regime_label = "Undamped (Perpetual Oscillation)"
    elif damping_c < c_crit * 0.96:
        regime_label = "Underdamped (Oscillates & Settles)"
    elif damping_c <= c_crit * 1.04:
        regime_label = "Critically Damped (Fastest Return)"
    else:
        regime_label = "Overdamped (Slow Non-Oscillating Return)"

    st.sidebar.info(f"**Damping Behavior:**  \n{regime_label}")


# ---------------------------------------
# THREE STREAMLIT PAGES
# ---------------------------------------

def page_simulation_only():
    render_spring_system(
        mass_kg, spring_k, damping_c, initial_disp_cm,
        show_graph=False, forced_mode=False
    )


def page_simulation_with_graph():
    render_spring_system(
        mass_kg, spring_k, damping_c, initial_disp_cm,
        show_graph=True, forced_mode=False
    )


def page_forced_resonance():
    natural_freq_hz = math.sqrt(spring_k / mass_kg) / (2.0 * math.pi)

    st.sidebar.divider()
    st.sidebar.subheader("External Motor Driver")

    drive_force_n = st.sidebar.slider(
        "Driving force amplitude (N)",
        min_value=0.0,
        max_value=15.0,
        value=3.0,
        step=0.5
    )

    if "drive_freq" not in st.session_state:
        st.session_state.drive_freq = round(natural_freq_hz, 2)

    if st.sidebar.button("Match Natural Frequency (Resonance)", width="stretch"):
        st.session_state.drive_freq = round(natural_freq_hz, 2)

    drive_freq_hz = st.sidebar.slider(
        "Driving frequency (Hz)",
        min_value=0.10,
        max_value=2.50,
        key="drive_freq",
        step=0.02
    )

    render_spring_system(
        mass_kg, spring_k, damping_c, initial_disp_cm=0,
        show_graph=True, forced_mode=True,
        drive_force_n=drive_force_n, drive_freq_hz=drive_freq_hz
    )
