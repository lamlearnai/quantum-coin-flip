"""
streamlit_app.py - Quantum Coin Flip Dashboard
A Glassmorphism-styled Streamlit app with dual-mode execution:
  - Local Simulator  (AerSimulator, instant)
  - Real IBM Hardware (SamplerV2 via qiskit-ibm-runtime)
"""

import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit.transpiler import generate_preset_pass_manager

# ── Page configuration ──────────────────────────────────────────────────────
st.set_page_config(
    page_title="Quantum Coin Flip",
    page_icon="",
    layout="centered",
)

# ── Glassmorphism CSS ───────────────────────────────────────────────────────
GLASS_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* ── global reset ─────────────────────────────────────────────── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* subtle gradient background */
.stApp {
    background: linear-gradient(135deg, #e0e7ff 0%, #f0e6ff 50%, #dbeafe 100%);
}

/* ── glass card base ──────────────────────────────────────────── */
.glass-card {
    background: rgba(255, 255, 255, 0.55);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid rgba(255, 255, 255, 0.7);
    border-radius: 20px;
    padding: 2rem 2.2rem;
    margin-bottom: 1.4rem;
    box-shadow: 0 8px 32px rgba(100, 100, 180, 0.10);
}

/* ── result display ───────────────────────────────────────────── */
.result-heads {
    font-size: 3rem;
    font-weight: 800;
    text-align: center;
    color: #6366f1;
    letter-spacing: -0.03em;
    margin: 0.4rem 0;
}
.result-tails {
    font-size: 3rem;
    font-weight: 800;
    text-align: center;
    color: #ec4899;
    letter-spacing: -0.03em;
    margin: 0.4rem 0;
}
.result-label {
    text-align: center;
    font-size: 0.95rem;
    font-weight: 500;
    color: #64748b;
    margin-bottom: 0.2rem;
}

/* ── title styling ────────────────────────────────────────────── */
.app-title {
    font-size: 2.2rem;
    font-weight: 800;
    text-align: center;
    margin-bottom: 0.1rem;
    letter-spacing: -0.03em;
    background: linear-gradient(135deg, #6366f1, #a855f7, #ec4899);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.app-subtitle {
    text-align: center;
    font-size: 1rem;
    color: #94a3b8;
    margin-bottom: 1.6rem;
    font-weight: 500;
}

/* ── stat boxes ───────────────────────────────────────────────── */
.stat-box {
    background: rgba(255, 255, 255, 0.50);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(255, 255, 255, 0.6);
    border-radius: 16px;
    padding: 1.2rem 1rem;
    text-align: center;
    box-shadow: 0 4px 20px rgba(100, 100, 180, 0.07);
}
.stat-value {
    font-size: 2rem;
    font-weight: 700;
    color: #334155;
}
.stat-label {
    font-size: 0.82rem;
    color: #94a3b8;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-top: 0.2rem;
}

/* ── section headers ──────────────────────────────────────────── */
.section-header {
    font-size: 1.1rem;
    font-weight: 700;
    color: #475569;
    margin-bottom: 0.8rem;
    letter-spacing: -0.01em;
}

/* ── button styling ───────────────────────────────────────────── */
div.stButton > button {
    width: 100%;
    background: linear-gradient(135deg, #6366f1, #a855f7);
    color: white;
    border: none;
    border-radius: 14px;
    padding: 0.85rem 2rem;
    font-size: 1.1rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    cursor: pointer;
    transition: all 0.3s ease;
    box-shadow: 0 4px 20px rgba(99, 102, 241, 0.30);
}
div.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 30px rgba(99, 102, 241, 0.45);
}
div.stButton > button:active {
    transform: translateY(0);
}

/* ── backend badge ────────────────────────────────────────────── */
.backend-badge {
    display: inline-block;
    padding: 0.3rem 0.8rem;
    border-radius: 8px;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.03em;
}
.badge-local {
    background: #dbeafe;
    color: #3b82f6;
}
.badge-ibm {
    background: #fce7f3;
    color: #db2777;
}
</style>
"""
st.markdown(GLASS_CSS, unsafe_allow_html=True)


# ── Quantum helpers ─────────────────────────────────────────────────────────
def build_circuit() -> QuantumCircuit:
    """Return a 1-qubit Hadamard + measure circuit."""
    qc = QuantumCircuit(1, 1)
    qc.h(0)
    qc.measure(0, 0)
    return qc


def run_local(qc: QuantumCircuit) -> str:
    """Run on AerSimulator (shots=1), return '0' or '1'."""
    simulator = AerSimulator()
    result = simulator.run(qc, shots=1).result()
    counts = result.get_counts(qc)
    return list(counts.keys())[0]


def run_ibm_hardware(qc: QuantumCircuit) -> tuple[str, str]:
    """Run on real IBM Quantum hardware via SamplerV2.

    Returns (measured_bit, backend_name).
    """
    from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2

    service = QiskitRuntimeService(channel="ibm_quantum_platform")
    backend = service.least_busy(operational=True, simulator=False, min_num_qubits=1)
    backend_name = backend.name

    # Transpile to the target backend's instruction set
    pm = generate_preset_pass_manager(optimization_level=1, backend=backend)
    isa_circuit = pm.run(qc)

    # Execute via SamplerV2
    sampler = SamplerV2(mode=backend)
    job = sampler.run([(isa_circuit,)], shots=1)
    result = job.result()

    # Extract the measurement outcome
    pub_result = result[0]
    bitstring = pub_result.data.c.get_bitstrings()[0]
    measured_bit = bitstring  # single-bit string like '0' or '1'

    return measured_bit, backend_name


def draw_circuit_figure(qc: QuantumCircuit) -> plt.Figure:
    """Render the circuit as a matplotlib Figure with a white background."""
    fig, ax = plt.subplots(figsize=(5, 2))
    qc.draw(output="mpl", ax=ax)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    fig.tight_layout()
    return fig


# ── Session state initialisation ────────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []          # list of '0' / '1' strings
if "last_result" not in st.session_state:
    st.session_state.last_result = None    # '0', '1', or None
if "backend_name" not in st.session_state:
    st.session_state.backend_name = None


# ── Sidebar: Backend selector ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("### Backend")
    mode = st.radio(
        "Choose execution target",
        ["Local Simulator", "Real IBM Hardware"],
        index=0,
        help="Local Simulator is instant. Real IBM Hardware sends jobs to a cloud QPU.",
    )

    if mode == "Local Simulator":
        st.markdown(
            '<span class="backend-badge badge-local">AerSimulator</span>',
            unsafe_allow_html=True,
        )
        st.caption("Instant results, no token needed.")
    else:
        st.markdown(
            '<span class="backend-badge badge-ibm">IBM Quantum QPU</span>',
            unsafe_allow_html=True,
        )
        st.caption(
            "Requires a saved IBM Quantum token.  \n"
            "Run `save_ibm_token.py` first if you haven't."
        )

    st.divider()
    if st.button("Clear History"):
        st.session_state.history = []
        st.session_state.last_result = None
        st.session_state.backend_name = None
        st.rerun()


# ── Layout ──────────────────────────────────────────────────────────────────
# Title
st.markdown('<div class="app-title">Quantum Coin Flip</div>', unsafe_allow_html=True)

subtitle_text = (
    "Powered by Qiskit &middot; AerSimulator"
    if mode == "Local Simulator"
    else "Powered by Qiskit &middot; IBM Quantum Hardware"
)
st.markdown(
    f'<div class="app-subtitle">{subtitle_text}</div>',
    unsafe_allow_html=True,
)

# ── Flip button ─────────────────────────────────────────────────────────────
qc = build_circuit()

if st.button("FLIP QUANTUM COIN"):
    if mode == "Local Simulator":
        bit = run_local(qc)
        st.session_state.last_result = bit
        st.session_state.history.append(bit)
        st.session_state.backend_name = "aer_simulator"
    else:
        try:
            with st.spinner("Connecting to IBM Quantum and selecting the least-busy QPU..."):
                bit, hw_name = run_ibm_hardware(qc)
            st.session_state.last_result = bit
            st.session_state.history.append(bit)
            st.session_state.backend_name = hw_name
        except Exception as e:
            st.error(
                f"**IBM Quantum error:** {e}\n\n"
                "Make sure you have saved your API token by running:\n"
                "```\n.\\venv\\Scripts\\python.exe save_ibm_token.py\n```"
            )

# ── Result card ─────────────────────────────────────────────────────────────
if st.session_state.last_result is not None:
    outcome = "Heads" if st.session_state.last_result == "1" else "Tails"
    css_class = "result-heads" if outcome == "Heads" else "result-tails"
    emoji = "&#x1F451;" if outcome == "Heads" else "&#x1FA99;"

    backend_label = st.session_state.backend_name or "unknown"
    st.markdown(
        f"""
        <div class="glass-card" style="margin-top:0.8rem;">
            <div class="result-label">Measurement Result</div>
            <div class="{css_class}">{emoji} {outcome}</div>
            <div class="result-label">
                qubit collapsed to |{st.session_state.last_result}&#10217;
                &nbsp;&middot;&nbsp; backend: <strong>{backend_label}</strong>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ── Stats row ───────────────────────────────────────────────────────────────
total = len(st.session_state.history)
count_0 = st.session_state.history.count("0")
count_1 = st.session_state.history.count("1")
pct_0 = f"{count_0 / total * 100:.1f}" if total else "—"
pct_1 = f"{count_1 / total * 100:.1f}" if total else "—"

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(
        f'<div class="stat-box">'
        f'<div class="stat-value">{total}</div>'
        f'<div class="stat-label">Total Flips</div></div>',
        unsafe_allow_html=True,
    )
with col2:
    st.markdown(
        f'<div class="stat-box">'
        f'<div class="stat-value">{pct_0}%</div>'
        f'<div class="stat-label">Tails  |0&#10217;</div></div>',
        unsafe_allow_html=True,
    )
with col3:
    st.markdown(
        f'<div class="stat-box">'
        f'<div class="stat-value">{pct_1}%</div>'
        f'<div class="stat-label">Heads  |1&#10217;</div></div>',
        unsafe_allow_html=True,
    )

# ── Live bar chart ──────────────────────────────────────────────────────────
st.markdown(
    '<div class="section-header" style="margin-top:1.4rem;">'
    "Distribution History</div>",
    unsafe_allow_html=True,
)

chart_container = st.container()
with chart_container:
    if total > 0:
        fig_chart, ax_chart = plt.subplots(figsize=(5, 3))
        bars = ax_chart.bar(
            ["|0\u27E9  (Tails)", "|1\u27E9  (Heads)"],
            [count_0, count_1],
            color=["#6366f1", "#ec4899"],
            width=0.45,
            edgecolor="white",
            linewidth=1.5,
            zorder=3,
        )
        # Annotate bars
        for bar, val in zip(bars, [count_0, count_1]):
            if val > 0:
                ax_chart.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + total * 0.02,
                    str(val),
                    ha="center",
                    va="bottom",
                    fontsize=12,
                    fontweight="bold",
                    color="#334155",
                )
        # Theoretical 50 % line
        ax_chart.axhline(
            y=total / 2,
            color="#94a3b8",
            linestyle="--",
            linewidth=1,
            label=f"50% ({total / 2:.0f})",
            zorder=2,
        )
        ax_chart.set_ylabel("Count", fontsize=11, color="#475569")
        ax_chart.set_ylim(0, max(count_0, count_1, 1) * 1.25)
        ax_chart.legend(fontsize=9, loc="upper right")
        ax_chart.tick_params(colors="#64748b")
        for spine in ax_chart.spines.values():
            spine.set_visible(False)
        ax_chart.grid(axis="y", alpha=0.25, zorder=1)
        fig_chart.patch.set_facecolor("white")
        ax_chart.set_facecolor("white")
        fig_chart.tight_layout()
        st.pyplot(fig_chart)
        plt.close(fig_chart)
    else:
        st.info("Click **FLIP QUANTUM COIN** to start collecting data.")

# ── Circuit diagram ─────────────────────────────────────────────────────────
st.markdown(
    '<div class="section-header" style="margin-top:0.6rem;">'
    "Circuit Diagram</div>",
    unsafe_allow_html=True,
)

fig_circ = draw_circuit_figure(qc)
st.pyplot(fig_circ)
plt.close(fig_circ)
