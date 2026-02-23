<br/># ⚛️ Quantum Coin Flip Dashboard

A beautifully designed **Streamlit** dashboard that flips a coin using **real quantum mechanics** — powered by [Qiskit](https://qiskit.org/) and [IBM Quantum](https://quantum.ibm.com/).

Instead of pseudorandom number generators, this app harnesses the **Hadamard gate** to place a qubit into genuine quantum superposition, then collapses it with a measurement to produce a truly random result.

<!-- Replace the path below with your own screenshot -->
<!-- ![App Preview](screenshot.png) -->

---

## ✨ Features

- 🎰 **Quantum Coin Flip** — Uses a single-qubit Hadamard circuit to produce true quantum randomness
- 🖥️ **Dual-Mode Execution**
  - **Local Simulator** — Instant results via Qiskit AerSimulator (no account needed)
  - **Real IBM Hardware** — Sends jobs to a live IBM Quantum QPU in the cloud
- 📊 **Live Statistics** — Tracks flip history with running percentages and a dynamic bar chart
- 🔬 **Circuit Visualization** — Displays the quantum circuit diagram in real-time
- 🎨 **Glassmorphism UI** — Modern frosted-glass design with gradient accents and smooth transitions

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| **Python** | Core language |
| **Qiskit** | Quantum circuit construction & transpilation |
| **Qiskit Aer** | Local quantum simulator |
| **Qiskit IBM Runtime** | Cloud access to real IBM Quantum hardware |
| **Streamlit** | Interactive web dashboard |
| **Matplotlib** | Chart & circuit rendering |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- (Optional) A free [IBM Quantum](https://quantum.ibm.com/) account for real hardware mode

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/quantum-coin-flip.git
cd quantum-coin-flip

# Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

# Install dependencies
pip install -r requirements.txt
```

### Run the App

```bash
streamlit run streamlit_app.py
```

The app will open at [http://localhost:8501](http://localhost:8501).

### (Optional) Connect to IBM Quantum Hardware

```bash
python save_ibm_token.py
```

Paste your API token when prompted. You only need to do this once — the token is saved locally. After setup, select **Real IBM Hardware** in the sidebar to run on a live quantum processor.

---

## 📁 Project Structure

```
quantum-coin-flip/
├── streamlit_app.py       # Main dashboard (Streamlit)
├── quantum_coin.py        # CLI quantum coin flip + distribution analysis
├── save_ibm_token.py      # One-time IBM Quantum account setup
├── test_setup.py          # Environment verification script
├── requirements.txt       # Python dependencies
├── .streamlit/
│   └── config.toml        # Streamlit theme configuration
└── quantum_distribution.png  # Sample output histogram
```

---

## 🧠 How It Works

```
1. Build a 1-qubit quantum circuit
2. Apply a Hadamard gate → puts qubit into superposition: |ψ⟩ = (|0⟩ + |1⟩) / √2
3. Measure the qubit → collapses to |0⟩ (Tails) or |1⟩ (Heads) with 50/50 probability
4. Display the result with live statistics
```

Unlike classical random number generators that use deterministic algorithms, the outcome here is determined by the fundamental laws of quantum mechanics — making it **truly random**.

---

## 📜 License

This project is open source and available under the [MIT License](LICENSE).

---

## 🙏 Acknowledgements

- [Qiskit](https://qiskit.org/) by IBM for the quantum computing SDK
- [Streamlit](https://streamlit.io/) for the interactive dashboard framework
- [IBM Quantum](https://quantum.ibm.com/) for free access to real quantum hardware
