import streamlit as st
from academic import show


# ---------------------------------------
# SHARED SIMULATION ENGINE
# ---------------------------------------

def render_ecosystem(
    initial_rabbits: int,
    initial_foxes: int,
    rabbit_repro_rate: float,
    fox_hunt_efficiency: float,
    fox_starvation_rate: float,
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
        .rabbit-text { color: #15803d; }
        .fox-text { color: #ea580c; }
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
            background: #14281d;
        }
        canvas#meadowCanvas {
            width: 100%;
            height: 520px;
            display: block;
            cursor: crosshair;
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

            <div style="display: flex; align-items: center; gap: 8px; margin-left: 6px;">
                <label for="clickMode" style="font-size: 13px; font-weight: 600; color: #475569;">Click Meadow:</label>
                <select id="clickMode">
                    <option value="rabbit" selected>+5 Rabbits</option>
                    <option value="fox">+2 Foxes</option>
                </select>
            </div>

            <div style="margin-left: auto; display: flex; align-items: center; gap: 8px;">
                <label for="speed" style="font-size: 14px; font-weight: 600;">Speed:</label>
                <select id="speed">
                    <option value="0.5">0.5x</option>
                    <option value="1" selected>1x (Normal)</option>
                    <option value="2">2x (Fast)</option>
                    <option value="4">4x (Very Fast)</option>
                </select>
            </div>
        </div>

        <div class="stats">
            <div class="stat-card">
                <p class="stat-label">Rabbits (Prey)</p>
                <p class="stat-value rabbit-text" id="rabbitCount">0</p>
            </div>
            <div class="stat-card">
                <p class="stat-label">Foxes (Predators)</p>
                <p class="stat-value fox-text" id="foxCount">0</p>
            </div>
            <div class="stat-card">
                <p class="stat-label">Ecosystem Phase</p>
                <p class="stat-value" id="phaseVal" style="font-size: 20px;">Ready</p>
            </div>
            <div class="stat-card">
                <p class="stat-label">Elapsed Time</p>
                <p class="stat-value" id="timeElapsed">0.0 days</p>
            </div>
        </div>

        <div class="main-stage">
            <div class="canvas-container">
                <canvas id="meadowCanvas" width="900" height="520"></canvas>
            </div>

            <div class="graph-container">
                <div class="graph-header">
                    <p class="graph-title" id="graphTitle">Time vs. Species Populations</p>
                    <select id="graphMode" class="graph-select" onchange="drawGraph()">
                        <option value="timeseries" selected>Population vs. Time</option>
                        <option value="phase">Phase Portrait (Rabbits vs. Foxes)</option>
                    </select>
                </div>
                <canvas id="graphCanvas" width="600" height="455"></canvas>
            </div>
        </div>

        <div class="status-bar" id="statusText">
            Press <strong>Play</strong> to start the ecosystem simulation. You can also click anywhere in the meadow to introduce new rabbits or foxes.
        </div>

    </div>

    <script>
    const INIT_RABBITS = __INIT_RABBITS__;
    const INIT_FOXES = __INIT_FOXES__;
    const RABBIT_REPRO = __RABBIT_REPRO__;
    const FOX_HUNT = __FOX_HUNT__;
    const FOX_STARVE = __FOX_STARVE__;
    const SHOW_GRAPH = __SHOW_GRAPH__;

    // Continuous Lotka-Volterra rate parameters scaled cleanly for visual pacing
    const ALPHA = RABBIT_REPRO * 0.55;         // Prey intrinsic growth rate
    const BETA = FOX_HUNT * 0.024;            // Predation encounter rate
    const GAMMA = FOX_STARVE * 0.55;          // Predator mortality rate
    const DELTA = FOX_HUNT * 0.0085;          // Predator reproduction from prey consumed
    const CARRYING_K = 320.0;                 // Gentle environmental ceiling

    const MAX_VISUAL_RABBITS = 240;
    const MAX_VISUAL_FOXES = 90;

    const canvas = document.getElementById("meadowCanvas");
    const ctx = canvas.getContext("2d");

    const graphCanvas = document.getElementById("graphCanvas");
    const gctx = graphCanvas ? graphCanvas.getContext("2d") : null;

    // Continuous state variables for smooth RK4 trajectories
    let popRabbits = INIT_RABBITS;
    let popFoxes = INIT_FOXES;

    // Visual agents synchronized smoothly to continuous population state
    let rabbits = [];
    let foxes = [];
    let grassTufts = [];
    let rippleEffects = [];
    let history = [];
    let elapsedDays = 0;
    let lastRecordedTime = -1;
    let isRunning = false;
    let lastTimestamp = null;

    function initMeadowDecor() {
        grassTufts = [];
        for (let i = 0; i < 85; i++) {
            grassTufts.push({
                x: 20 + Math.random() * (canvas.width - 40),
                y: 20 + Math.random() * (canvas.height - 40),
                size: 4 + Math.random() * 6,
                swayOffset: Math.random() * Math.PI * 2
            });
        }
    }

    // RK4 differential equation solver for smooth continuous curves
    function derivatives(r, f) {
        const growthMod = Math.max(0, 1 - r / CARRYING_K);
        const dr = ALPHA * r * growthMod - BETA * r * f;
        const df = DELTA * r * f - GAMMA * f;
        return [dr, df];
    }

    function stepContinuousODE(dt) {
        const [k1_r, k1_f] = derivatives(popRabbits, popFoxes);
        const [k2_r, k2_f] = derivatives(popRabbits + 0.5 * dt * k1_r, popFoxes + 0.5 * dt * k1_f);
        const [k3_r, k3_f] = derivatives(popRabbits + 0.5 * dt * k2_r, popFoxes + 0.5 * dt * k2_f);
        const [k4_r, k4_f] = derivatives(popRabbits + dt * k3_r, popFoxes + dt * k3_f);

        popRabbits = Math.max(0, popRabbits + (dt / 6) * (k1_r + 2 * k2_r + 2 * k3_r + k4_r));
        popFoxes = Math.max(0, popFoxes + (dt / 6) * (k1_f + 2 * k2_f + 2 * k3_f + k4_f));

        if (popRabbits < 0.25) popRabbits = 0;
        if (popFoxes < 0.25) popFoxes = 0;
    }

    class Rabbit {
        constructor(x, y) {
            this.x = x;
            this.y = y;
            this.angle = Math.random() * Math.PI * 2;
            this.speed = 38 + Math.random() * 16;
            this.hopPhase = Math.random() * Math.PI * 2;
        }

        update(dt, foxesList) {
            this.hopPhase += dt * 11;

            let nearestFox = null;
            let minDistSq = 95 * 95;
            for (const f of foxesList) {
                const dx = f.x - this.x;
                const dy = f.y - this.y;
                const dSq = dx * dx + dy * dy;
                if (dSq < minDistSq) {
                    minDistSq = dSq;
                    nearestFox = f;
                }
            }

            let currentSpeed = this.speed;
            if (nearestFox) {
                const fleeAngle = Math.atan2(this.y - nearestFox.y, this.x - nearestFox.x);
                this.angle = fleeAngle + (Math.random() - 0.5) * 0.3;
                currentSpeed = this.speed * 1.65;
            } else {
                this.angle += (Math.random() - 0.5) * 3.2 * dt;
            }

            const hopMultiplier = 0.65 + 0.55 * Math.abs(Math.sin(this.hopPhase));
            this.x += Math.cos(this.angle) * currentSpeed * hopMultiplier * dt;
            this.y += Math.sin(this.angle) * currentSpeed * hopMultiplier * dt;

            const margin = 24;
            if (this.x < margin) { this.x = margin; this.angle = 0; }
            if (this.x > canvas.width - margin) { this.x = canvas.width - margin; this.angle = Math.PI; }
            if (this.y < margin) { this.y = margin; this.angle = Math.PI / 2; }
            if (this.y > canvas.height - margin) { this.y = canvas.height - margin; this.angle = -Math.PI / 2; }
        }

        draw(ctx) {
            const hopOffset = -Math.abs(Math.sin(this.hopPhase)) * 2.5;

            ctx.save();
            ctx.translate(this.x, this.y + hopOffset);
            ctx.rotate(this.angle);

            ctx.fillStyle = "rgba(0, 0, 0, 0.25)";
            ctx.beginPath();
            ctx.ellipse(0, 4 - hopOffset, 7, 4, 0, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = "#ffffff";
            ctx.beginPath();
            ctx.arc(-7, 0, 2.8, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = "#f8fafc";
            ctx.beginPath();
            ctx.ellipse(0, 0, 7.5, 5.2, 0, 0, Math.PI * 2);
            ctx.fill();
            ctx.strokeStyle = "#cbd5e1";
            ctx.lineWidth = 1;
            ctx.stroke();

            ctx.fillStyle = "#ffffff";
            ctx.beginPath();
            ctx.arc(6.5, 0, 4.0, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = "#f1f5f9";
            ctx.beginPath();
            ctx.ellipse(4.5, -2.5, 4.2, 1.5, -0.35, 0, Math.PI * 2);
            ctx.ellipse(4.5, 2.5, 4.2, 1.5, 0.35, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = "#0f172a";
            ctx.beginPath();
            ctx.arc(8.2, -1.3, 1.0, 0, Math.PI * 2);
            ctx.fill();

            ctx.restore();
        }
    }

    class Fox {
        constructor(x, y) {
            this.x = x;
            this.y = y;
            this.angle = Math.random() * Math.PI * 2;
            this.baseSpeed = 58 + Math.random() * 14;
            this.stridePhase = Math.random() * Math.PI * 2;
        }

        update(dt, rabbitsList) {
            this.stridePhase += dt * 10;

            let target = null;
            let minDistSq = 185 * 185;
            for (const r of rabbitsList) {
                const dx = r.x - this.x;
                const dy = r.y - this.y;
                const dSq = dx * dx + dy * dy;
                if (dSq < minDistSq) {
                    minDistSq = dSq;
                    target = r;
                }
            }

            let moveSpeed = this.baseSpeed;
            if (target) {
                const targetAngle = Math.atan2(target.y - this.y, target.x - this.x);
                let diff = targetAngle - this.angle;
                while (diff > Math.PI) diff -= Math.PI * 2;
                while (diff < -Math.PI) diff += Math.PI * 2;
                this.angle += diff * Math.min(1, dt * 6.5);
                moveSpeed = this.baseSpeed * (1.15 + 0.2 * FOX_HUNT);
            } else {
                this.angle += (Math.random() - 0.5) * 2.4 * dt;
            }

            this.x += Math.cos(this.angle) * moveSpeed * dt;
            this.y += Math.sin(this.angle) * moveSpeed * dt;

            const margin = 26;
            if (this.x < margin) { this.x = margin; this.angle = 0; }
            if (this.x > canvas.width - margin) { this.x = canvas.width - margin; this.angle = Math.PI; }
            if (this.y < margin) { this.y = margin; this.angle = Math.PI / 2; }
            if (this.y > canvas.height - margin) { this.y = canvas.height - margin; this.angle = -Math.PI / 2; }
        }

        draw(ctx) {
            const tailWag = Math.sin(this.stridePhase) * 0.25;

            ctx.save();
            ctx.translate(this.x, this.y);
            ctx.rotate(this.angle);

            ctx.fillStyle = "rgba(0, 0, 0, 0.3)";
            ctx.beginPath();
            ctx.ellipse(0, 5, 11, 5.5, 0, 0, Math.PI * 2);
            ctx.fill();

            ctx.save();
            ctx.translate(-9, 0);
            ctx.rotate(tailWag);
            ctx.fillStyle = "#ea580c";
            ctx.beginPath();
            ctx.ellipse(-6, 0, 7.5, 3.2, 0, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = "#fff7ed";
            ctx.beginPath();
            ctx.ellipse(-11.5, 0, 3.2, 2.2, 0, 0, Math.PI * 2);
            ctx.fill();
            ctx.restore();

            ctx.fillStyle = "#f97316";
            ctx.beginPath();
            ctx.ellipse(0, 0, 10.5, 6.2, 0, 0, Math.PI * 2);
            ctx.fill();
            ctx.strokeStyle = "#c2410c";
            ctx.lineWidth = 1.2;
            ctx.stroke();

            ctx.fillStyle = "#fb923c";
            ctx.beginPath();
            ctx.moveTo(15, 0);
            ctx.lineTo(7, -5.2);
            ctx.lineTo(7, 5.2);
            ctx.closePath();
            ctx.fill();

            ctx.fillStyle = "#431407";
            ctx.beginPath();
            ctx.arc(7.5, -4.5, 2.1, 0, Math.PI * 2);
            ctx.arc(7.5, 4.5, 2.1, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = "#0f172a";
            ctx.beginPath();
            ctx.arc(15, 0, 1.3, 0, Math.PI * 2);
            ctx.fill();

            ctx.restore();
        }
    }

    function syncVisualAgents() {
        const targetR = Math.min(MAX_VISUAL_RABBITS, Math.round(popRabbits));
        const targetF = Math.min(MAX_VISUAL_FOXES, Math.round(popFoxes));

        // Add rabbits near existing parents
        while (rabbits.length < targetR) {
            if (rabbits.length > 0) {
                const parent = rabbits[Math.floor(Math.random() * rabbits.length)];
                rabbits.push(new Rabbit(
                    Math.min(canvas.width - 30, Math.max(30, parent.x + (Math.random() - 0.5) * 20)),
                    Math.min(canvas.height - 30, Math.max(30, parent.y + (Math.random() - 0.5) * 20))
                ));
            } else {
                rabbits.push(new Rabbit(
                    30 + Math.random() * (canvas.width - 60),
                    30 + Math.random() * (canvas.height - 60)
                ));
            }
        }

        // Remove hunted rabbits (preferring ones near a fox for realistic hunting visuals)
        while (rabbits.length > targetR && rabbits.length > 0) {
            let removeIdx = Math.floor(Math.random() * rabbits.length);
            if (foxes.length > 0) {
                const hunter = foxes[Math.floor(Math.random() * foxes.length)];
                let bestDist = Infinity;
                for (let i = 0; i < rabbits.length; i++) {
                    const dx = rabbits[i].x - hunter.x;
                    const dy = rabbits[i].y - hunter.y;
                    const d = dx * dx + dy * dy;
                    if (d < bestDist) {
                        bestDist = d;
                        removeIdx = i;
                    }
                }
                const victim = rabbits[removeIdx];
                rippleEffects.push({
                    x: victim.x,
                    y: victim.y,
                    r: 4,
                    alpha: 0.65,
                    color: "#fb923c"
                });
            }
            rabbits.splice(removeIdx, 1);
        }

        // Add foxes near existing predators
        while (foxes.length < targetF) {
            if (foxes.length > 0) {
                const parent = foxes[Math.floor(Math.random() * foxes.length)];
                foxes.push(new Fox(
                    Math.min(canvas.width - 30, Math.max(30, parent.x + (Math.random() - 0.5) * 24)),
                    Math.min(canvas.height - 30, Math.max(30, parent.y + (Math.random() - 0.5) * 24))
                ));
            } else {
                foxes.push(new Fox(
                    30 + Math.random() * (canvas.width - 60),
                    30 + Math.random() * (canvas.height - 60)
                ));
            }
        }

        while (foxes.length > targetF && foxes.length > 0) {
            foxes.pop();
        }
    }

    function drawMeadow() {
        const bgGrad = ctx.createRadialGradient(
            canvas.width / 2, canvas.height / 2, 60,
            canvas.width / 2, canvas.height / 2, canvas.width * 0.68
        );
        bgGrad.addColorStop(0, "#1e3f2b");
        bgGrad.addColorStop(0.75, "#152e20");
        bgGrad.addColorStop(1, "#0d1f15");

        ctx.fillStyle = bgGrad;
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        ctx.strokeStyle = "rgba(255, 255, 255, 0.025)";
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

        ctx.strokeStyle = "rgba(74, 222, 128, 0.22)";
        ctx.lineWidth = 1.5;
        for (const g of grassTufts) {
            const sway = Math.sin(elapsedDays * 2 + g.swayOffset) * 2;
            ctx.beginPath();
            ctx.moveTo(g.x, g.y);
            ctx.lineTo(g.x - 3 + sway, g.y - g.size);
            ctx.moveTo(g.x, g.y);
            ctx.lineTo(g.x + 1 + sway, g.y - g.size * 1.15);
            ctx.moveTo(g.x, g.y);
            ctx.lineTo(g.x + 4 + sway, g.y - g.size * 0.85);
            ctx.stroke();
        }

        for (const rp of rippleEffects) {
            ctx.strokeStyle = rp.color;
            ctx.globalAlpha = rp.alpha;
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.arc(rp.x, rp.y, rp.r, 0, Math.PI * 2);
            ctx.stroke();
        }
        ctx.globalAlpha = 1.0;
    }

    function recordDataPoint() {
        history.push({
            t: elapsedDays,
            rabbits: popRabbits,
            foxes: popFoxes
        });
        lastRecordedTime = elapsedDays;
        if (history.length > 3500) {
            history.shift();
        }
    }

    // Catmull-Rom cubic spline helper for silky-smooth curves
    function strokeSmoothSpline(context, points, tension = 0.5) {
        if (points.length === 0) return;
        context.beginPath();
        context.moveTo(points[0].x, points[0].y);

        if (points.length === 1) return;
        if (points.length === 2) {
            context.lineTo(points[1].x, points[1].y);
            context.stroke();
            return;
        }

        for (let i = 0; i < points.length - 1; i++) {
            const p0 = i === 0 ? points[0] : points[i - 1];
            const p1 = points[i];
            const p2 = points[i + 1];
            const p3 = i + 2 < points.length ? points[i + 2] : p2;

            const cp1x = p1.x + ((p2.x - p0.x) / 6) * tension * 2;
            const cp1y = p1.y + ((p2.y - p0.y) / 6) * tension * 2;
            const cp2x = p2.x - ((p3.x - p1.x) / 6) * tension * 2;
            const cp2y = p2.y - ((p3.y - p1.y) / 6) * tension * 2;

            context.bezierCurveTo(cp1x, cp1y, cp2x, cp2y, p2.x, p2.y);
        }
        context.stroke();
    }

    function drawTimeSeriesGraph(w, h) {
        document.getElementById("graphTitle").innerText = "Time vs. Species Populations";

        const padLeft = 60;
        const padRight = 24;
        const padTop = 34;
        const padBottom = 46;
        const plotW = w - padLeft - padRight;
        const plotH = h - padTop - padBottom;

        const windowDays = 45.0;
        const tMax = Math.max(windowDays, elapsedDays);
        const tMin = Math.max(0, tMax - windowDays);

        const visiblePts = history.filter(pt => pt.t >= tMin);
        if (visiblePts.length === 0) return;

        let maxPop = 40;
        for (const pt of visiblePts) {
            if (pt.rabbits > maxPop) maxPop = pt.rabbits;
            if (pt.foxes > maxPop) maxPop = pt.foxes;
        }
        const yMax = Math.ceil((maxPop * 1.15) / 10) * 10;

        const mapX = t => padLeft + ((t - tMin) / (tMax - tMin)) * plotW;
        const mapY = v => padTop + plotH - (v / yMax) * plotH;

        gctx.strokeStyle = "#e2e8f0";
        gctx.lineWidth = 1;
        gctx.fillStyle = "#64748b";
        gctx.font = "12px -apple-system, sans-serif";
        gctx.textAlign = "right";

        for (let i = 0; i <= 4; i++) {
            const frac = i / 4;
            const y = padTop + plotH - frac * plotH;
            const val = Math.round(frac * yMax);
            gctx.beginPath();
            gctx.moveTo(padLeft, y);
            gctx.lineTo(w - padRight, y);
            gctx.stroke();
            gctx.fillText(val.toString(), padLeft - 10, y + 4);
        }

        gctx.textAlign = "center";
        for (let i = 0; i <= 4; i++) {
            const t = tMin + ((tMax - tMin) * i) / 4;
            gctx.fillText(t.toFixed(0) + "d", mapX(t), padTop + plotH + 20);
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
        gctx.fillText("Time (days)", padLeft + plotW / 2, h - 8);

        gctx.save();
        gctx.translate(16, padTop + plotH / 2);
        gctx.rotate(-Math.PI / 2);
        gctx.fillText("Population Count", 0, 0);
        gctx.restore();

        gctx.font = "600 12px -apple-system, sans-serif";
        gctx.textAlign = "left";
        gctx.fillStyle = "#16a34a";
        gctx.fillText("● Rabbits (Prey)", padLeft + 10, 18);
        gctx.fillStyle = "#ea580c";
        gctx.fillText("● Foxes (Predators)", padLeft + 135, 18);

        function drawSmoothSeries(accessor, color) {
            const screenPts = visiblePts.map(pt => ({
                x: mapX(pt.t),
                y: mapY(accessor(pt))
            }));

            gctx.save();
            gctx.strokeStyle = color;
            gctx.lineWidth = 2.8;
            gctx.lineCap = "round";
            gctx.lineJoin = "round";
            strokeSmoothSpline(gctx, screenPts, 0.5);
            gctx.restore();

            const last = screenPts[screenPts.length - 1];
            gctx.fillStyle = color;
            gctx.beginPath();
            gctx.arc(last.x, last.y, 4.8, 0, Math.PI * 2);
            gctx.fill();
            gctx.strokeStyle = "#ffffff";
            gctx.lineWidth = 1.5;
            gctx.stroke();
        }

        drawSmoothSeries(pt => pt.rabbits, "#16a34a");
        drawSmoothSeries(pt => pt.foxes, "#ea580c");
    }

    function drawPhasePortrait(w, h) {
        document.getElementById("graphTitle").innerText = "Phase Portrait: Rabbits vs. Foxes";

        const padLeft = 64;
        const padRight = 24;
        const padTop = 34;
        const padBottom = 46;
        const plotW = w - padLeft - padRight;
        const plotH = h - padTop - padBottom;

        let maxR = Math.max(INIT_RABBITS * 1.6, 80);
        let maxF = Math.max(INIT_FOXES * 1.8, 25);

        for (const pt of history) {
            if (pt.rabbits > maxR) maxR = pt.rabbits;
            if (pt.foxes > maxF) maxF = pt.foxes;
        }

        const xMax = Math.ceil((maxR * 1.12) / 10) * 10;
        const yMax = Math.ceil((maxF * 1.15) / 5) * 5;

        const mapX = r => padLeft + (r / xMax) * plotW;
        const mapY = f => padTop + plotH - (f / yMax) * plotH;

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
            gctx.fillText(Math.round(frac * yMax).toString(), padLeft - 10, y + 4);
        }

        gctx.textAlign = "center";
        for (let i = 0; i <= 4; i++) {
            const frac = i / 4;
            const x = padLeft + frac * plotW;
            gctx.beginPath();
            gctx.moveTo(x, padTop);
            gctx.lineTo(x, padTop + plotH);
            gctx.stroke();
            gctx.fillText(Math.round(frac * xMax).toString(), x, padTop + plotH + 20);
        }

        gctx.strokeStyle = "#94a3b8";
        gctx.lineWidth = 1.5;
        gctx.beginPath();
        gctx.moveTo(padLeft, padTop);
        gctx.lineTo(padLeft, padTop + plotH);
        gctx.lineTo(w - padRight, padTop + plotH);
        gctx.stroke();

        gctx.fillStyle = "#15803d";
        gctx.font = "600 12px -apple-system, sans-serif";
        gctx.fillText("Rabbit Population (Prey)", padLeft + plotW / 2, h - 8);

        gctx.save();
        gctx.translate(16, padTop + plotH / 2);
        gctx.rotate(-Math.PI / 2);
        gctx.fillStyle = "#ea580c";
        gctx.fillText("Fox Population (Predators)", 0, 0);
        gctx.restore();

        if (history.length === 0) return;

        // Draw smooth spline trajectory in subtle trail + vibrant active segment
        const recentPts = history.slice(-900).map(pt => ({
            x: mapX(pt.rabbits),
            y: mapY(pt.foxes)
        }));

        gctx.save();
        gctx.lineCap = "round";
        gctx.lineJoin = "round";

        if (recentPts.length > 2) {
            const splitIdx = Math.max(0, recentPts.length - 180);
            if (splitIdx > 1) {
                gctx.strokeStyle = "rgba(2, 132, 199, 0.25)";
                gctx.lineWidth = 2.0;
                strokeSmoothSpline(gctx, recentPts.slice(0, splitIdx + 1), 0.5);
            }
            gctx.strokeStyle = "#0284c7";
            gctx.lineWidth = 2.8;
            strokeSmoothSpline(gctx, recentPts.slice(splitIdx), 0.5);
        }
        gctx.restore();

        const first = history[0];
        gctx.fillStyle = "#64748b";
        gctx.beginPath();
        gctx.arc(mapX(first.rabbits), mapY(first.foxes), 4.5, 0, Math.PI * 2);
        gctx.fill();

        const last = recentPts[recentPts.length - 1];
        gctx.fillStyle = "#0284c7";
        gctx.beginPath();
        gctx.arc(last.x, last.y, 6, 0, Math.PI * 2);
        gctx.fill();
        gctx.strokeStyle = "#ffffff";
        gctx.lineWidth = 2;
        gctx.stroke();

        gctx.font = "600 11px -apple-system, sans-serif";
        gctx.textAlign = "left";
        gctx.fillStyle = "#64748b";
        gctx.fillText("● Start", padLeft + 10, 18);
        gctx.fillStyle = "#0284c7";
        gctx.fillText("● Current State (Counterclockwise Cycle)", padLeft + 65, 18);
    }

    function drawGraph() {
        if (!SHOW_GRAPH || !gctx) return;

        const w = graphCanvas.width;
        const h = graphCanvas.height;
        gctx.clearRect(0, 0, w, h);

        const mode = document.getElementById("graphMode").value;
        if (mode === "phase") {
            drawPhasePortrait(w, h);
        } else {
            drawTimeSeriesGraph(w, h);
        }
    }

    function stepEcosystem(dt) {
        elapsedDays += dt;

        for (let i = rippleEffects.length - 1; i >= 0; i--) {
            rippleEffects[i].r += dt * 32;
            rippleEffects[i].alpha -= dt * 1.2;
            if (rippleEffects[i].alpha <= 0) {
                rippleEffects.splice(i, 1);
            }
        }

        // Sub-step RK4 for ultra-smooth mathematical trajectories
        const subSteps = 6;
        const subDt = dt / subSteps;
        for (let i = 0; i < subSteps; i++) {
            stepContinuousODE(subDt);
        }

        syncVisualAgents();

        for (const r of rabbits) r.update(dt, foxes);
        for (const f of foxes) f.update(dt, rabbits);

        if (elapsedDays - lastRecordedTime >= 0.04) {
            recordDataPoint();
        }
    }

    function updateUI() {
        const rDisplay = Math.round(popRabbits);
        const fDisplay = Math.round(popFoxes);

        document.getElementById("rabbitCount").innerText = rDisplay;
        document.getElementById("foxCount").innerText = fDisplay;
        document.getElementById("timeElapsed").innerText = elapsedDays.toFixed(1) + " days";

        const phaseEl = document.getElementById("phaseVal");
        const statusEl = document.getElementById("statusText");

        if (!isRunning && elapsedDays === 0) {
            phaseEl.innerText = "Ready";
            phaseEl.style.color = "#475569";
            statusEl.innerHTML = "Press <strong>Play</strong> to start the ecosystem simulation, or click inside the meadow to drop animals.";
        } else if (rDisplay === 0 && fDisplay === 0) {
            phaseEl.innerText = "Extinct";
            phaseEl.style.color = "#dc2626";
            statusEl.innerHTML = "Both populations have vanished. Click the meadow to reintroduce species or press <strong>Reset</strong>.";
        } else if (fDisplay === 0) {
            phaseEl.innerText = "Prey Boom";
            phaseEl.style.color = "#16a34a";
            statusEl.innerHTML = "No predators remain — the rabbit population expands smoothly across the meadow.";
        } else if (rDisplay > fDisplay * 4.5) {
            phaseEl.innerText = "Prey Surge";
            phaseEl.style.color = "#16a34a";
            statusEl.innerHTML = "<strong>Abundant Prey:</strong> Rabbits are thriving, providing plentiful food for foxes to multiply.";
        } else if (fDisplay > rDisplay * 0.45) {
            phaseEl.innerText = "Predator Peak";
            phaseEl.style.color = "#ea580c";
            statusEl.innerHTML = "<strong>Heavy Predation:</strong> High fox numbers are driving down the rabbit population.";
        } else {
            phaseEl.innerText = "Balanced Cycle";
            phaseEl.style.color = "#0284c7";
            statusEl.innerHTML = "Predators and prey are coexisting in smooth cyclical waves.";
        }
    }

    function render() {
        drawMeadow();
        for (const r of rabbits) r.draw(ctx);
        for (const f of foxes) f.draw(ctx);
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
        const dtSim = dtReal * speed * 1.4;

        stepEcosystem(dtSim);
        render();

        requestAnimationFrame(loop);
    }

    canvas.addEventListener("click", (e) => {
        const rect = canvas.getBoundingClientRect();
        const scaleX = canvas.width / rect.width;
        const scaleY = canvas.height / rect.height;
        const clickX = (e.clientX - rect.left) * scaleX;
        const clickY = (e.clientY - rect.top) * scaleY;

        const mode = document.getElementById("clickMode").value;
        if (mode === "rabbit") {
            popRabbits = Math.min(CARRYING_K, popRabbits + 5);
            for (let i = 0; i < 5; i++) {
                if (rabbits.length < MAX_VISUAL_RABBITS) {
                    rabbits.push(new Rabbit(
                        clickX + (Math.random() - 0.5) * 24,
                        clickY + (Math.random() - 0.5) * 24
                    ));
                }
            }
            rippleEffects.push({ x: clickX, y: clickY, r: 6, alpha: 0.85, color: "#4ade80" });
        } else {
            popFoxes = Math.min(120, popFoxes + 2);
            for (let i = 0; i < 2; i++) {
                if (foxes.length < MAX_VISUAL_FOXES) {
                    foxes.push(new Fox(
                        clickX + (Math.random() - 0.5) * 24,
                        clickY + (Math.random() - 0.5) * 24
                    ));
                }
            }
            rippleEffects.push({ x: clickX, y: clickY, r: 6, alpha: 0.85, color: "#fb923c" });
        }
        recordDataPoint();
        render();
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
        lastTimestamp = null;
        elapsedDays = 0;
        lastRecordedTime = 0;
        popRabbits = INIT_RABBITS;
        popFoxes = INIT_FOXES;
        rabbits = [];
        foxes = [];
        rippleEffects = [];
        history = [];
        initMeadowDecor();

        for (let i = 0; i < INIT_RABBITS; i++) {
            rabbits.push(new Rabbit(
                30 + Math.random() * (canvas.width - 60),
                30 + Math.random() * (canvas.height - 60)
            ));
        }

        for (let i = 0; i < INIT_FOXES; i++) {
            foxes.push(new Fox(
                30 + Math.random() * (canvas.width - 60),
                30 + Math.random() * (canvas.height - 60)
            ));
        }

        recordDataPoint();
        render();
    }

    resetSim();
    </script>
    </body>
    </html>
    """

    html = html.replace("__INIT_RABBITS__", str(initial_rabbits))
    html = html.replace("__INIT_FOXES__", str(initial_foxes))
    html = html.replace("__RABBIT_REPRO__", str(rabbit_repro_rate))
    html = html.replace("__FOX_HUNT__", str(fox_hunt_efficiency))
    html = html.replace("__FOX_STARVE__", str(fox_starvation_rate))
    html = html.replace("__SHOW_GRAPH__", "true" if show_graph else "false")
    html = html.replace("__GRID_COLS__", "1.1fr 1fr" if show_graph else "1fr")
    html = html.replace("__GRAPH_DISPLAY__", "flex" if show_graph else "none")

    show(html, 755)


def parameters():
    global fox_hunt_efficiency, fox_starvation_rate, initial_foxes, initial_rabbits, rabbit_repro_rate

    # ---------------------------------------
    # SHARED SIDEBAR PARAMETERS
    # ---------------------------------------

    st.sidebar.header("Ecosystem Parameters")

    initial_rabbits = st.sidebar.slider(
        "Initial Rabbits (Prey)",
        min_value=10,
        max_value=120,
        value=55,
        step=5
    )

    initial_foxes = st.sidebar.slider(
        "Initial Foxes (Predators)",
        min_value=2,
        max_value=40,
        value=12,
        step=1
    )

    rabbit_repro_rate = st.sidebar.slider(
        "Rabbit reproduction rate",
        min_value=0.1,
        max_value=1.5,
        value=0.65,
        step=0.05
    )

    fox_hunt_efficiency = st.sidebar.slider(
        "Fox hunting efficiency",
        min_value=0.2,
        max_value=1.8,
        value=0.90,
        step=0.05
    )

    fox_starvation_rate = st.sidebar.slider(
        "Fox starvation rate",
        min_value=0.1,
        max_value=1.2,
        value=0.45,
        step=0.05
    )


# ---------------------------------------
# TWO STREAMLIT PAGES
# ---------------------------------------

def page_simulation_only():
    render_ecosystem(
        initial_rabbits, initial_foxes,
        rabbit_repro_rate, fox_hunt_efficiency, fox_starvation_rate,
        show_graph=False
    )


def page_simulation_with_graph():
    render_ecosystem(
        initial_rabbits, initial_foxes,
        rabbit_repro_rate, fox_hunt_efficiency, fox_starvation_rate,
        show_graph=True
    )
