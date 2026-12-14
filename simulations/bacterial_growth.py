import streamlit as st
from academic import show
import numpy as np
import math


# ---------------------------------------
# SHARED SIMULATION ENGINE
# ---------------------------------------

def render_simulation(
    initial_population: int,
    doubling_time: float,
    show_graph: bool = False,
    logistic_mode: bool = False,
    carrying_capacity: int = 200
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
        .btn-play { background: #16a34a; color: white; }
        .btn-play:hover { background: #15803d; }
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
            background: #0b191e;
        }
        canvas#petriCanvas {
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
            margin-bottom: 10px;
        }
        .graph-title {
            font-size: 15px;
            font-weight: 700;
            color: #0f172a;
            margin: 0;
        }
        .scale-toggle {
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
            border-left: 4px solid #16a34a;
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

            <div style="margin-left: auto; display: flex; align-items: center; gap: 8px;">
                <label for="speed" style="font-size: 14px; font-weight: 600;">Simulation Speed:</label>
                <select id="speed">
                    <option value="0.5">0.5x (Slow)</option>
                    <option value="1" selected>1x (Normal)</option>
                    <option value="2">2x (Fast)</option>
                    <option value="4">4x (Very Fast)</option>
                </select>
            </div>
        </div>

        <div class="stats">
            <div class="stat-card">
                <p class="stat-label">Total Population</p>
                <p class="stat-value" id="popCount">0</p>
            </div>
            <div class="stat-card">
                <p class="stat-label" id="secondMetricLabel">Generations</p>
                <p class="stat-value" id="secondMetricValue">0</p>
            </div>
            <div class="stat-card">
                <p class="stat-label">Elapsed Time</p>
                <p class="stat-value" id="timeElapsed">0.00 hrs</p>
            </div>
        </div>

        <div class="main-stage">
            <div class="canvas-container">
                <canvas id="petriCanvas" width="900" height="520"></canvas>
            </div>

            <div class="graph-container">
                <div class="graph-header">
                    <p class="graph-title">Time vs. Total Population</p>
                    <select id="scaleMode" class="scale-toggle" onchange="drawGraph()">
                        <option value="linear" selected>Linear Scale</option>
                        <option value="log">Log Scale</option>
                    </select>
                </div>
                <canvas id="graphCanvas" width="600" height="455"></canvas>
            </div>
        </div>

        <div class="status-bar" id="statusText">
            Press <strong>Play</strong> to start the microscope simulation.
        </div>

    </div>

    <script>
    const INITIAL_POP = __INITIAL_POP__;
    const DOUBLING_TIME = __DOUBLING_TIME__;
    const SHOW_GRAPH = __SHOW_GRAPH__;
    const LOGISTIC_MODE = __LOGISTIC_MODE__;
    const CARRYING_CAPACITY = __CARRYING_CAPACITY__;
    const MAX_VISIBLE_CELLS = 600;

    const canvas = document.getElementById("petriCanvas");
    const ctx = canvas.getContext("2d");

    const graphCanvas = document.getElementById("graphCanvas");
    const gctx = graphCanvas ? graphCanvas.getContext("2d") : null;

    let bacteria = [];
    let particles = [];
    let history = [];
    let elapsedHours = 0;
    let isRunning = false;
    let lastTimestamp = null;
    let lastRecordedTime = -1;

    if (LOGISTIC_MODE) {
        document.getElementById("secondMetricLabel").innerText = "Growth Phase";
    }

    function initParticles() {
        particles = [];
        for (let i = 0; i < 90; i++) {
            particles.push({
                x: Math.random() * canvas.width,
                y: Math.random() * canvas.height,
                r: 0.6 + Math.random() * 1.6,
                vx: (Math.random() - 0.5) * 4,
                vy: (Math.random() - 0.5) * 4,
                alpha: 0.08 + Math.random() * 0.15
            });
        }
    }

    class Bacterium {
        constructor(x, y, angle, initialAge = 0) {
            this.x = x;
            this.y = y;
            this.angle = angle;
            this.divisionDuration = DOUBLING_TIME * (0.92 + Math.random() * 0.16);
            this.age = initialAge;
            this.vx = (Math.random() - 0.5) * 10;
            this.vy = (Math.random() - 0.5) * 10;
            this.wobbleOffset = Math.random() * Math.PI * 2;
            this.radius = 6.5;
        }

        get progress() {
            return Math.min(this.age / this.divisionDuration, 1.0);
        }

        get currentLength() {
            return 22 + this.progress * 22;
        }

        update(dt, growthMultiplier = 1.0) {
            this.age += dt * growthMultiplier;
            this.wobbleOffset += dt * 3;
            this.angle += Math.sin(this.wobbleOffset) * 0.35 * dt * (0.3 + 0.7 * growthMultiplier);

            this.vx += (Math.random() - 0.5) * 12 * dt;
            this.vy += (Math.random() - 0.5) * 12 * dt;

            this.vx *= 0.92;
            this.vy *= 0.92;

            this.x += this.vx * dt;
            this.y += this.vy * dt;

            const margin = 35;
            if (this.x < margin) { this.x = margin; this.vx *= -0.7; }
            if (this.x > canvas.width - margin) { this.x = canvas.width - margin; this.vx *= -0.7; }
            if (this.y < margin) { this.y = margin; this.vy *= -0.7; }
            if (this.y > canvas.height - margin) { this.y = canvas.height - margin; this.vy *= -0.7; }
        }

        draw(ctx, resourceRatio = 1.0) {
            const p = this.progress;
            const len = this.currentLength;
            const r = this.radius;

            ctx.save();
            ctx.translate(this.x, this.y);
            ctx.rotate(this.angle);

            ctx.shadowColor = resourceRatio > 0.2
                ? "rgba(110, 231, 183, 0.25)"
                : "rgba(251, 191, 36, 0.18)";
            ctx.shadowBlur = 10;

            const pinch = p > 0.65 ? ((p - 0.65) / 0.35) * (r * 0.72) : 0;
            const halfLen = len / 2;

            const grad = ctx.createLinearGradient(0, -r, 0, r);
            if (resourceRatio > 0.25) {
                grad.addColorStop(0, "#6ee7b7");
                grad.addColorStop(0.5, "#10b981");
                grad.addColorStop(1, "#047857");
            } else {
                grad.addColorStop(0, "#a3e635");
                grad.addColorStop(0.5, "#65a30d");
                grad.addColorStop(1, "#3f6212");
            }

            ctx.fillStyle = grad;
            ctx.strokeStyle = resourceRatio > 0.25 ? "#a7f3d0" : "#d9f99d";
            ctx.lineWidth = 1.2;

            ctx.beginPath();
            ctx.arc(-halfLen + r, 0, r, Math.PI * 0.5, Math.PI * 1.5);
            ctx.quadraticCurveTo(0, -r + pinch, halfLen - r, -r);
            ctx.arc(halfLen - r, 0, r, Math.PI * 1.5, Math.PI * 0.5);
            ctx.quadraticCurveTo(0, r - pinch, -halfLen + r, r);
            ctx.closePath();

            ctx.fill();
            ctx.shadowBlur = 0;
            ctx.stroke();

            const dnaSpread = 3 + p * (halfLen * 0.48);
            ctx.fillStyle = "rgba(236, 253, 245, 0.45)";

            ctx.beginPath();
            ctx.ellipse(-dnaSpread, 0, 3.5 + p * 1.5, 2.2, 0, 0, Math.PI * 2);
            ctx.fill();

            ctx.beginPath();
            ctx.ellipse(dnaSpread, 0, 3.5 + p * 1.5, 2.2, 0, 0, Math.PI * 2);
            ctx.fill();

            if (p > 0.75) {
                ctx.strokeStyle = "rgba(6, 78, 59, 0.85)";
                ctx.lineWidth = 1.4;
                ctx.beginPath();
                ctx.moveTo(0, -r + pinch);
                ctx.lineTo(0, r - pinch);
                ctx.stroke();
            }

            ctx.restore();
        }
    }

    function resolveCollisions() {
        const minDist = 19;
        const count = Math.min(bacteria.length, MAX_VISIBLE_CELLS);
        for (let i = 0; i < count; i++) {
            for (let j = i + 1; j < count; j++) {
                const a = bacteria[i];
                const b = bacteria[j];
                const dx = b.x - a.x;
                const dy = b.y - a.y;
                const distSq = dx * dx + dy * dy;

                if (distSq > 0 && distSq < minDist * minDist) {
                    const dist = Math.sqrt(distSq);
                    const overlap = (minDist - dist) * 0.16;
                    const nx = dx / dist;
                    const ny = dy / dist;

                    a.x -= nx * overlap;
                    a.y -= ny * overlap;
                    b.x += nx * overlap;
                    b.y += ny * overlap;
                }
            }
        }
    }

    function drawMicroscopeBackground(resourceRatio = 1.0) {
        const bgGrad = ctx.createRadialGradient(
            canvas.width / 2, canvas.height / 2, 60,
            canvas.width / 2, canvas.height / 2, canvas.width * 0.65
        );
        bgGrad.addColorStop(0, "#132a32");
        bgGrad.addColorStop(0.7, "#0b191e");
        bgGrad.addColorStop(1, "#050c0f");

        ctx.fillStyle = bgGrad;
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        ctx.strokeStyle = "rgba(255, 255, 255, 0.03)";
        ctx.lineWidth = 1;
        const step = 50;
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

        const visibleParticles = Math.floor(particles.length * (0.15 + 0.85 * resourceRatio));
        for (let i = 0; i < visibleParticles; i++) {
            const pt = particles[i];
            ctx.fillStyle = `rgba(167, 243, 208, ${pt.alpha * (0.3 + 0.7 * resourceRatio)})`;
            ctx.beginPath();
            ctx.arc(pt.x, pt.y, pt.r, 0, Math.PI * 2);
            ctx.fill();
        }
    }

    function getContinuousPopulation(t = elapsedHours) {
        if (!LOGISTIC_MODE) {
            return INITIAL_POP * Math.pow(2, t / DOUBLING_TIME);
        }
        const r = Math.LN2 / DOUBLING_TIME;
        const k = CARRYING_CAPACITY;
        const n0 = Math.min(INITIAL_POP, k);
        return k / (1 + ((k - n0) / n0) * Math.exp(-r * t));
    }

    function getExactPopulationBigInt() {
        if (LOGISTIC_MODE) {
            return BigInt(bacteria.length);
        }
        const generations = Math.floor(elapsedHours / DOUBLING_TIME + 1e-9);
        if (bacteria.length < MAX_VISIBLE_CELLS) {
            return BigInt(bacteria.length);
        }
        return BigInt(INITIAL_POP) * (2n ** BigInt(generations));
    }

    function formatCompact(val) {
        if (val >= 1e9) return val.toExponential(1);
        if (val >= 1e6) return (val / 1e6).toFixed(1) + "M";
        if (val >= 1e3) return (val / 1e3).toFixed(1) + "k";
        return Math.round(val).toString();
    }

    function drawGraph() {
        if (!SHOW_GRAPH || !gctx) return;

        const w = graphCanvas.width;
        const h = graphCanvas.height;
        gctx.clearRect(0, 0, w, h);

        const padLeft = 68;
        const padRight = 24;
        const padTop = 24;
        const padBottom = 46;
        const plotW = w - padLeft - padRight;
        const plotH = h - padTop - padBottom;

        const scaleMode = document.getElementById("scaleMode").value;

        const baseGenerations = LOGISTIC_MODE ? 10 : 6;
        const currentGenFloat = elapsedHours / DOUBLING_TIME;
        const displayGenerations = Math.max(baseGenerations, Math.ceil(currentGenFloat));
        const maxTime = displayGenerations * DOUBLING_TIME;

        const maxPop = LOGISTIC_MODE
            ? CARRYING_CAPACITY * 1.15
            : INITIAL_POP * Math.pow(2, displayGenerations);

        const maxVal = scaleMode === "log" ? Math.log10(Math.max(maxPop, 10)) : maxPop;
        const minVal = scaleMode === "log" ? Math.log10(Math.max(INITIAL_POP, 1)) : 0;

        const mapX = t => padLeft + (t / maxTime) * plotW;
        const mapY = v => padTop + plotH - ((v - minVal) / (maxVal - minVal || 1)) * plotH;

        gctx.strokeStyle = "#e2e8f0";
        gctx.lineWidth = 1;
        gctx.fillStyle = "#64748b";
        gctx.font = "12px -apple-system, sans-serif";
        gctx.textAlign = "right";

        const gridSteps = 5;
        for (let i = 0; i <= gridSteps; i++) {
            const frac = i / gridSteps;
            const y = padTop + plotH - frac * plotH;
            const val = minVal + frac * (maxVal - minVal);

            gctx.beginPath();
            gctx.moveTo(padLeft, y);
            gctx.lineTo(w - padRight, y);
            gctx.stroke();

            const label = scaleMode === "log"
                ? formatCompact(Math.pow(10, val))
                : formatCompact(val);
            gctx.fillText(label, padLeft - 10, y + 4);
        }

        gctx.textAlign = "center";
        const tickStep = displayGenerations > 10 ? 2 : 1;
        for (let g = 0; g <= displayGenerations; g += tickStep) {
            const t = g * DOUBLING_TIME;
            const x = mapX(t);

            gctx.strokeStyle = "#f1f5f9";
            gctx.beginPath();
            gctx.moveTo(x, padTop);
            gctx.lineTo(x, padTop + plotH);
            gctx.stroke();

            gctx.fillText(t.toFixed(1) + "h", x, padTop + plotH + 20);
        }

        if (LOGISTIC_MODE) {
            const capVal = scaleMode === "log" ? Math.log10(CARRYING_CAPACITY) : CARRYING_CAPACITY;
            const capY = mapY(capVal);

            gctx.save();
            gctx.strokeStyle = "#d97706";
            gctx.lineWidth = 1.8;
            gctx.setLineDash([6, 5]);
            gctx.beginPath();
            gctx.moveTo(padLeft, capY);
            gctx.lineTo(w - padRight, capY);
            gctx.stroke();
            gctx.restore();

            gctx.fillStyle = "#b45309";
            gctx.font = "600 11px -apple-system, sans-serif";
            gctx.textAlign = "right";
            gctx.fillText(`Carrying Capacity (${CARRYING_CAPACITY})`, w - padRight - 6, capY - 6);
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
        gctx.textAlign = "center";
        gctx.fillText("Time (hours)", padLeft + plotW / 2, h - 8);

        gctx.save();
        gctx.translate(16, padTop + plotH / 2);
        gctx.rotate(-Math.PI / 2);
        gctx.fillText(scaleMode === "log" ? "Total Population (Log Scale)" : "Total Population", 0, 0);
        gctx.restore();

        if (history.length > 0) {
            gctx.strokeStyle = "#16a34a";
            gctx.lineWidth = 3;
            gctx.beginPath();

            history.forEach((pt, idx) => {
                const v = scaleMode === "log" ? Math.log10(Math.max(pt.pop, 1)) : pt.pop;
                const x = mapX(pt.t);
                const y = mapY(v);
                if (idx === 0) gctx.moveTo(x, y);
                else gctx.lineTo(x, y);
            });
            gctx.stroke();

            const lastPt = history[history.length - 1];
            const lastV = scaleMode === "log" ? Math.log10(Math.max(lastPt.pop, 1)) : lastPt.pop;
            gctx.lineTo(mapX(lastPt.t), padTop + plotH);
            gctx.lineTo(mapX(history[0].t), padTop + plotH);
            gctx.closePath();
            gctx.fillStyle = "rgba(22, 163, 74, 0.12)";
            gctx.fill();

            gctx.fillStyle = "#15803d";
            gctx.beginPath();
            gctx.arc(mapX(lastPt.t), mapY(lastV), 5, 0, Math.PI * 2);
            gctx.fill();
            gctx.strokeStyle = "#ffffff";
            gctx.lineWidth = 2;
            gctx.stroke();
        }
    }

    function updateUI() {
        const popBig = getExactPopulationBigInt();
        document.getElementById("popCount").innerText = popBig.toLocaleString("en-US");
        document.getElementById("timeElapsed").innerText = elapsedHours.toFixed(2) + " hrs";

        const secondValEl = document.getElementById("secondMetricValue");
        const statusEl = document.getElementById("statusText");

        if (!LOGISTIC_MODE) {
            const generations = Math.floor(elapsedHours / DOUBLING_TIME + 1e-9);
            secondValEl.innerText = generations;

            if (!isRunning && elapsedHours === 0) {
                statusEl.innerHTML = "Press <strong>Play</strong> to begin observing exponential growth and binary fission.";
            } else if (bacteria.length >= MAX_VISIBLE_CELLS) {
                statusEl.innerHTML = `Microscope view is saturated (showing ${MAX_VISIBLE_CELLS} representative cells). Total population continues doubling every <strong>${DOUBLING_TIME} hrs</strong>.`;
            } else if (generations === 0) {
                statusEl.innerHTML = "Cells are elongating and duplicating internal DNA before their first division.";
            } else {
                statusEl.innerHTML = `Generation <strong>${generations}</strong> reached. Cells continue dividing exponentially every <strong>${DOUBLING_TIME} hrs</strong>.`;
            }
        } else {
            const ratio = bacteria.length / CARRYING_CAPACITY;
            if (!isRunning && elapsedHours === 0) {
                secondValEl.innerText = "Ready";
                secondValEl.style.color = "#475569";
                statusEl.innerHTML = `Press <strong>Play</strong> to observe logistic growth up to a carrying capacity of <strong>${CARRYING_CAPACITY}</strong> cells.`;
            } else if (ratio >= 0.96) {
                secondValEl.innerText = "Stationary";
                secondValEl.style.color = "#d97706";
                statusEl.innerHTML = `<strong>Stationary Phase:</strong> Population has stabilized at the carrying capacity (<strong>${CARRYING_CAPACITY}</strong> cells) as nutrients are depleted.`;
            } else if (ratio >= 0.55) {
                secondValEl.innerText = "Decelerating";
                secondValEl.style.color = "#0284c7";
                statusEl.innerHTML = `<strong>Deceleration Phase:</strong> Space and nutrients are becoming limited; division rate is slowing down.`;
            } else {
                secondValEl.innerText = "Exponential";
                secondValEl.style.color = "#16a34a";
                statusEl.innerHTML = `<strong>Rapid Growth Phase:</strong> Abundant nutrients allow fast binary fission before crowding sets in.`;
            }
        }
    }

    function stepSimulation(dtHours, dtReal) {
        elapsedHours += dtHours;

        const resourceRatio = LOGISTIC_MODE
            ? Math.max(0, 1 - bacteria.length / CARRYING_CAPACITY)
            : 1.0;

        for (const pt of particles) {
            pt.x = (pt.x + pt.vx * dtReal + canvas.width) % canvas.width;
            pt.y = (pt.y + pt.vy * dtReal + canvas.height) % canvas.height;
        }

        const nextGeneration = [];
        const maxCellsAllowed = LOGISTIC_MODE ? CARRYING_CAPACITY : MAX_VISIBLE_CELLS;

        for (const b of bacteria) {
            b.update(dtHours, resourceRatio);

            if (b.age >= b.divisionDuration) {
                if (bacteria.length + nextGeneration.length < maxCellsAllowed) {
                    const offset = 11;
                    const cos = Math.cos(b.angle);
                    const sin = Math.sin(b.angle);

                    const d1 = new Bacterium(
                        b.x - cos * offset,
                        b.y - sin * offset,
                        b.angle + (Math.random() - 0.5) * 0.25,
                        0
                    );
                    const d2 = new Bacterium(
                        b.x + cos * offset,
                        b.y + sin * offset,
                        b.angle + (Math.random() - 0.5) * 0.25,
                        0
                    );

                    d1.vx = b.vx - cos * 12;
                    d1.vy = b.vy - sin * 12;
                    d2.vx = b.vx + cos * 12;
                    d2.vy = b.vy + sin * 12;

                    nextGeneration.push(d1, d2);
                } else if (!LOGISTIC_MODE) {
                    b.age = 0;
                    nextGeneration.push(b);
                } else {
                    nextGeneration.push(b);
                }
            } else {
                nextGeneration.push(b);
            }
        }

        bacteria = nextGeneration;
        resolveCollisions();

        if (elapsedHours - lastRecordedTime >= 0.02) {
            history.push({ t: elapsedHours, pop: getContinuousPopulation(elapsedHours) });
            lastRecordedTime = elapsedHours;
        }
    }

    function render() {
        const resourceRatio = LOGISTIC_MODE
            ? Math.max(0, 1 - bacteria.length / CARRYING_CAPACITY)
            : 1.0;

        drawMicroscopeBackground(resourceRatio);
        for (const b of bacteria) {
            b.draw(ctx, resourceRatio);
        }

        if (!LOGISTIC_MODE && bacteria.length >= MAX_VISIBLE_CELLS) {
            ctx.fillStyle = "rgba(15, 23, 42, 0.82)";
            ctx.fillRect(16, canvas.height - 42, 330, 28);
            ctx.fillStyle = "#a7f3d0";
            ctx.font = "600 13px -apple-system, sans-serif";
            ctx.fillText(`Showing ${MAX_VISIBLE_CELLS} representative cells in microscope view`, 26, canvas.height - 23);
        }

        if (LOGISTIC_MODE) {
            const pct = Math.max(0, Math.round(resourceRatio * 100));
            ctx.fillStyle = "rgba(15, 23, 42, 0.82)";
            ctx.fillRect(16, canvas.height - 42, 230, 28);
            ctx.fillStyle = pct > 25 ? "#a7f3d0" : "#fde047";
            ctx.font = "600 13px -apple-system, sans-serif";
            ctx.fillText(`Available Nutrients: ${pct}%`, 26, canvas.height - 23);
        }

        drawGraph();
        updateUI();
    }

    function loop(timestamp) {
        if (!isRunning) return;

        if (lastTimestamp === null) {
            lastTimestamp = timestamp;
        }

        const dtReal = Math.min((timestamp - lastTimestamp) / 1000, 0.1);
        lastTimestamp = timestamp;

        const speed = parseFloat(document.getElementById("speed").value);
        const dtHours = dtReal * 0.4 * speed;

        stepSimulation(dtHours, dtReal);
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
        elapsedHours = 0;
        lastRecordedTime = 0;
        bacteria = [];
        initParticles();

        const centerX = canvas.width / 2;
        const centerY = canvas.height / 2;
        const startCount = LOGISTIC_MODE ? Math.min(INITIAL_POP, CARRYING_CAPACITY) : INITIAL_POP;

        for (let i = 0; i < startCount; i++) {
            const angle = Math.random() * Math.PI * 2;
            const spread = 85;
            const x = centerX + (Math.random() - 0.5) * spread * 2;
            const y = centerY + (Math.random() - 0.5) * spread * 2;
            const startAge = Math.random() * (DOUBLING_TIME * 0.2);
            bacteria.push(new Bacterium(x, y, angle, startAge));
        }

        history = [{ t: 0, pop: startCount }];
        render();
    }

    resetSim();
    </script>
    </body>
    </html>
    """

    html = html.replace("__INITIAL_POP__", str(initial_population))
    html = html.replace("__DOUBLING_TIME__", str(doubling_time))
    html = html.replace("__SHOW_GRAPH__", "true" if show_graph else "false")
    html = html.replace("__LOGISTIC_MODE__", "true" if logistic_mode else "false")
    html = html.replace("__CARRYING_CAPACITY__", str(carrying_capacity))
    html = html.replace("__GRID_COLS__", "1.15fr 1fr" if show_graph else "1fr")
    html = html.replace("__GRAPH_DISPLAY__", "flex" if show_graph else "none")

    show(html, 755)


def parameters():
    global doubling_time, initial_population

    # ---------------------------------------
    # SHARED SIDEBAR PARAMETERS
    # ---------------------------------------

    st.sidebar.header("Simulation Parameters")

    initial_population = st.sidebar.slider(
        "Initial number of bacteria",
        min_value=1,
        max_value=20,
        value=2,
        step=1
    )

    doubling_time = st.sidebar.slider(
        "Doubling time (hours)",
        min_value=0.5,
        max_value=12.0,
        value=2.0,
        step=0.5
    )


# ---------------------------------------
# FOUR STREAMLIT PAGES
# ---------------------------------------

def page_simulation_only():
    render_simulation(initial_population, doubling_time, show_graph=False, logistic_mode=False)


def page_exponential_with_graph():
    render_simulation(initial_population, doubling_time, show_graph=True, logistic_mode=False)


def page_logistic_growth():
    carrying_capacity = st.sidebar.slider(
        "Carrying capacity (max cells)",
        min_value=40,
        max_value=400,
        value=160,
        step=20,
        help="Maximum population the petri dish environment can sustain."
    )
    render_simulation(
        initial_population,
        doubling_time,
        show_graph=True,
        logistic_mode=True,
        carrying_capacity=carrying_capacity
    )


def page_differential_equation_model():
    carrying_capacity = st.sidebar.slider(
        "Carrying capacity K",
        min_value=40,
        max_value=500,
        value=160,
        step=20
    )

    r = math.log(2) / doubling_time


    col_theory, col_plotter = st.columns([1.05, 1.15], gap="large")

    # ---------------------------------------
    # LEFT COLUMN: DIFFERENTIAL EQUATION EXPLANATION
    # ---------------------------------------
    with col_theory:
        st.subheader("1. Exponential Growth Model")
        st.markdown(
            "When resources are unlimited, the rate of population change $\\frac{dN}{dt}$ "
            "is directly proportional to the current population $N$:"
        )
        st.latex(r"\frac{dN}{dt} = rN")
        st.markdown("Integrating from initial population $N_0$ at $t = 0$ yields:")
        st.latex(r"N(t) = N_0 e^{rt} = N_0 \, 2^{t / T_d}")

        st.divider()

        st.subheader("2. Logistic Growth Model")
        st.markdown(
            "When space and nutrients are limited by a carrying capacity $K$, "
            "the growth rate slows down as $N$ approaches $K$:"
        )
        st.latex(r"\frac{dN}{dt} = rN\left(1 - \frac{N}{K}\right)")
        st.markdown("Solving this separable differential equation gives the sigmoid curve:")
        st.latex(r"N(t) = \frac{K}{1 + \left(\frac{K - N_0}{N_0}\right)e^{-rt}}")

        st.info(
            f"**Current Sidebar Parameters:**  \n"
            f"- $N_0 = {initial_population}$ cells  \n"
            f"- $T_d = {doubling_time}\\text{{ hrs}}$  \n"
            f"- $r = \\frac{{\\ln 2}}{{T_d}} \\approx {r:.4f}\\text{{ hr}}^{{-1}}$  \n"
            f"- $K = {carrying_capacity}$ cells"
        )

    # ---------------------------------------
    # RIGHT COLUMN: INTERACTIVE FUNCTION PLOTTER
    # ---------------------------------------
    with col_plotter:
        st.subheader("Interactive Function Plotter")

        if "func_input" not in st.session_state:
            st.session_state.func_input = "K / (1 + ((K - N0) / N0) * exp(-r * t))"

        preset_col1, preset_col2, preset_col3 = st.columns(3)
        with preset_col1:
            if st.button("Exponential N(t)", width="stretch"):
                st.session_state.func_input = "N0 * exp(r * t)"
        with preset_col2:
            if st.button("Logistic N(t)", width="stretch"):
                st.session_state.func_input = "K / (1 + ((K - N0) / N0) * exp(-r * t))"
        with preset_col3:
            if st.button("Doubling 2^(t/Td)", width="stretch"):
                st.session_state.func_input = "N0 * (2 ** (t / Td))"

        expr = st.text_input(
            "Enter a function of t:",
            key="func_input",
            help="Available variables: t, N0, Td, r, K, e, pi. Functions: exp(), log(), log10(), sin(), cos(), sqrt(), abs()."
        )

        t_max = st.slider(
            "Time range (0 to T hours)",
            min_value=2.0,
            max_value=48.0,
            value=round(doubling_time * 8, 1),
            step=1.0
        )

        # Safe mathematical evaluation environment
        t_vals = np.linspace(0, t_max, 400)
        safe_namespace = {
            "__builtins__": {},
            "t": t_vals,
            "N0": float(initial_population),
            "Td": float(doubling_time),
            "r": float(r),
            "K": float(carrying_capacity),
            "e": math.e,
            "pi": math.pi,
            "exp": np.exp,
            "log": np.log,
            "log10": np.log10,
            "sin": np.sin,
            "cos": np.cos,
            "tan": np.tan,
            "sqrt": np.sqrt,
            "abs": np.abs,
            "power": np.power,
        }

        try:
            # Allow ^ as exponentiation for convenience
            cleaned_expr = expr.replace("^", "**").strip()
            if not cleaned_expr:
                st.warning("Enter an expression above to plot.")
            else:
                y_vals = eval(cleaned_expr, safe_namespace, {})
                if np.isscalar(y_vals):
                    y_vals = np.full_like(t_vals, float(y_vals))
                else:
                    y_vals = np.asarray(y_vals, dtype=float)

                if y_vals.shape != t_vals.shape or not np.all(np.isfinite(y_vals)):
                    st.error("The function produced undefined or infinite values in this range.")
                else:
                    import pandas as pd
                    chart_df = pd.DataFrame({
                        "Time (hours)": t_vals,
                        "N(t)": y_vals
                    }).set_index("Time (hours)")

                    st.line_chart(chart_df, height=380, color="#1F3A68")
                    st.caption(f"Plotting `N(t) = {expr}` over $t \\in [0, {t_max}]$ hours.")
        except Exception as exc:
            st.error(f"Could not evaluate function: `{exc}`")
