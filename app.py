"""Mathematical Modelling Laboratory: run with `streamlit run app.py`."""
import streamlit as st

import academic
from simulations import (bacterial_growth as bac, simple_pendulum as pen, mass_spring as spr,
                         predator_prey as eco, wave_equation as w1d, wave_equation_3d as w3d)

st.set_page_config(page_title="Mathematical Modelling Laboratory", page_icon="📐", layout="wide")

PENDULUM = r"\frac{d^2\theta}{dt^2} + \gamma\frac{d\theta}{dt} + \frac{g}{L}\sin\theta = 0"
SPRING = r"m\ddot{x} + c\dot{x} + kx = 0"
PREY = (r"\frac{dR}{dt} = \alpha R\left(1-\frac{R}{K}\right) - \beta RF, \qquad "
        r"\frac{dF}{dt} = \delta RF - \gamma F")
WAVE = r"\frac{\partial^2 u}{\partial t^2} + \gamma\frac{\partial u}{\partial t} = c^2\frac{\partial^2 u}{\partial x^2}"
EXPONENTIAL = r"\frac{dN}{dt} = rN, \qquad N(t) = N_0\,2^{t/T_d}, \qquad r = \frac{\ln 2}{T_d}"

# Chapter: (title, module, [(function, page title, url, summary, equation, figure caption)])
CHAPTERS = [
    ("Bacterial growth", bac, [
        (bac.page_simulation_only, "Cell division", "cell-division",
         "Binary fission observed under a simulated microscope.", EXPONENTIAL,
         "Rod-shaped cells elongate, constrict and divide."),
        (bac.page_exponential_with_graph, "Exponential growth", "exponential-growth",
         "The microscope view alongside the population curve.", EXPONENTIAL,
         "Cell culture and total population against time."),
        (bac.page_logistic_growth, "Logistic growth", "logistic-growth",
         "Growth slows as the population approaches the carrying capacity.",
         r"\frac{dN}{dt} = rN\left(1-\frac{N}{K}\right)",
         "Limited nutrients produce a sigmoid growth curve."),
        (bac.page_differential_equation_model, "Equations and plotter", "growth-plotter",
         "The growth models, their solutions, and a plotter for any function N(t).", None,
         "Analytical models and the plotted function."),
    ]),
    ("Simple pendulum", pen, [
        (pen.page_simulation_only, "Pendulum motion", "pendulum",
         "The nonlinear pendulum, integrated by the fourth-order Runge–Kutta method.", PENDULUM,
         "Swing of the bob with its angular scale."),
        (pen.page_simulation_with_graph, "Motion and graphs", "pendulum-graphs",
         "Angle, angular velocity and energy recorded as the bob swings.", PENDULUM,
         "Pendulum motion and its time series."),
    ]),
    ("Mass–spring system", spr, [
        (spr.page_simulation_only, "Damped oscillator", "mass-spring",
         "How stiffness and damping govern the return to equilibrium.", SPRING,
         "Spring, dashpot and mass. Displacement is positive downward."),
        (spr.page_simulation_with_graph, "Motion and graphs", "mass-spring-graphs",
         "Underdamped, critically damped and overdamped responses.", SPRING,
         "Oscillator with displacement, velocity or energy plots."),
        (spr.page_forced_resonance, "Forced resonance", "resonance",
         "Periodic forcing and the growth of amplitude near the natural frequency.",
         r"m\ddot{x} + c\dot{x} + kx = F_0\sin(2\pi f t)", "Motor-driven oscillator and its response."),
    ]),
    ("Predator–prey", eco, [
        (eco.page_simulation_only, "Meadow ecosystem", "predator-prey",
         "Rabbits and foxes in a shared meadow: a Lotka–Volterra model with limited prey growth.", PREY,
         "Click in the meadow to introduce animals."),
        (eco.page_simulation_with_graph, "Populations and phase portrait", "predator-prey-graphs",
         "Population cycles in time and in the phase plane.", PREY,
         "Meadow with time series or phase portrait."),
    ]),
    ("Wave equation", w1d, [
        (w1d.page_simulation_only, "Vibrating string", "string",
         "Transverse waves on a string. Click or drag on the string to pluck it.", WAVE,
         "String displacement under the chosen boundary conditions."),
        (w1d.page_simulation_with_graph, "Sensor and energy analysis", "string-analysis",
         "A probe on the string, its energy balance and the spatial profile.", WAVE,
         "String with probe record, energy or profile plots."),
    ]),
    ("Wave equation in 3D", w3d, [
        (w3d.page_membrane, "Vibrating membrane", "membrane",
         "Waves on a square membrane, shown as a surface in three dimensions. Drag to rotate, scroll to zoom.",
         r"\frac{\partial^2 u}{\partial t^2} + \gamma\frac{\partial u}{\partial t} = "
         r"c^2\left(\frac{\partial^2 u}{\partial x^2} + \frac{\partial^2 u}{\partial y^2}\right)",
         "Finite-difference solution on an 80 × 80 grid."),
    ]),
]


def home():
    for number, (name, _, _) in enumerate(CHAPTERS, 1):
        left, right = st.columns([1, 2], gap="large")
        left.subheader(f"{number}. {name}")
        for page, meta in links[number - 1]:
            right.page_link(page, label=f"**{meta[1]}**")
            right.markdown(meta[3])
        st.divider()


home_page = st.Page(home, title="Contents", default=True)
links = [[(st.Page(meta[0], title=meta[1], url_path=meta[2]), meta) for meta in pages]
         for _, _, pages in CHAPTERS]
current = st.navigation([home_page] + [p for group in links for p, _ in group], position="hidden")

# Locate the open page
chapter = next((i for i, group in enumerate(links) if any(p == current for p, _ in group)), None)

with st.sidebar:
    st.html('<div class="side-title">Mathematical Modelling Laboratory</div>')
    st.page_link(home_page, label="Contents")
    for i, (name, _, _) in enumerate(CHAPTERS):
        st.page_link(links[i][0][0], label=f"{'**' if i == chapter else ''}{i + 1}. {name}{'**' if i == chapter else ''}")
        if i == chapter and len(links[i]) > 1:
            with st.container(key="subnav"):
                for j, (page, meta) in enumerate(links[i], 1):
                    st.page_link(page, label=f"{i + 1}.{j} {meta[1]}")
    st.divider()

if chapter is None:
    academic.header("Mathematical Modelling Laboratory",
                    "Interactive simulations in differential equations and mathematical physics.")
    current.run()
else:
    name, module, _ = CHAPTERS[chapter]
    number, meta = next((j, m) for j, (p, m) in enumerate(links[chapter], 1) if p == current)
    _, title, _, summary, equation, figure = meta
    academic.header(title, summary)
    if equation:
        st.latex(equation)
    module.parameters()   # sidebar controls shared by this chapter
    current.run()
    academic.caption(f"<strong>Figure {chapter + 1}.{number}.</strong> {figure}")

academic.sidebar_author()
academic.footer()
