"""
quantum_coin.py - A quantum coin flip using the Hadamard gate.

Demonstrates superposition by placing a single qubit in an equal
probability state of |0> and |1>, then measuring it.
"""

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
import matplotlib
matplotlib.use("Agg")                  # Non-interactive backend (no GUI needed)
import matplotlib.pyplot as plt


def flip_quantum_coin() -> str:
    """Execute a single-qubit Hadamard circuit and return 'Heads' or 'Tails'."""

    # 1. Initialize a circuit with 1 qubit and 1 classical bit
    qc = QuantumCircuit(1, 1)

    # 2. Apply a Hadamard gate to put the qubit into superposition
    qc.h(0)

    # 3. Measure the qubit and store the result in the classical bit
    qc.measure(0, 0)

    # 4. Run the circuit on the AerSimulator with a single shot
    simulator = AerSimulator()
    result = simulator.run(qc, shots=1).result()
    counts = result.get_counts(qc)

    # 5. Interpret the measurement outcome
    measured_bit = list(counts.keys())[0]
    return "Heads" if measured_bit == "1" else "Tails"


def verify_quantum_distribution(shots: int = 1024) -> dict:
    """Run the Hadamard circuit *shots* times and analyse the distribution.

    - Prints a formatted statistical summary to the console.
    - Saves a labelled histogram as ``quantum_distribution.png``.
    - Returns the raw counts dict for programmatic use.
    """

    # --- Build the circuit (identical to flip_quantum_coin) ----------------
    qc = QuantumCircuit(1, 1)
    qc.h(0)
    qc.measure(0, 0)

    # --- Execute on the local AerSimulator --------------------------------
    simulator = AerSimulator()
    result = simulator.run(qc, shots=shots).result()
    counts = result.get_counts(qc)

    # --- Extract counts (default to 0 if a state was never observed) ------
    count_0 = counts.get("0", 0)
    count_1 = counts.get("1", 0)
    pct_0 = (count_0 / shots) * 100
    pct_1 = (count_1 / shots) * 100

    # --- Console summary --------------------------------------------------
    print("=" * 50)
    print("  QUANTUM DISTRIBUTION VERIFICATION")
    print("=" * 50)
    print(f"  Total shots      : {shots}")
    print(f"  |0> (Tails) count: {count_0:>6}  ({pct_0:5.1f}%)")
    print(f"  |1> (Heads) count: {count_1:>6}  ({pct_1:5.1f}%)")
    print("-" * 50)
    print(f"  Deviation from 50%: {abs(pct_0 - 50):.1f}%")
    print(f"  Theoretical ideal : 50.0% / 50.0%")
    print("=" * 50)

    # --- Histogram --------------------------------------------------------
    labels = ["|0> (Tails)", "|1> (Heads)"]
    values = [count_0, count_1]
    colours = ["#3498db", "#e74c3c"]

    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(labels, values, color=colours, width=0.5, edgecolor="white")

    # Annotate each bar with count and percentage
    for bar, val, pct in zip(bars, values, [pct_0, pct_1]):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + shots * 0.015,
            f"{val}  ({pct:.1f}%)",
            ha="center", va="bottom", fontsize=11, fontweight="bold",
        )

    # Reference line for theoretical 50 %
    ax.axhline(y=shots / 2, color="gray", linestyle="--", linewidth=1,
               label=f"Theoretical 50% ({shots // 2})")

    ax.set_title("Quantum Coin Flip Distribution", fontsize=14, fontweight="bold")
    ax.set_ylabel("Measurement Count", fontsize=12)
    ax.set_xlabel("Qubit State", fontsize=12)
    ax.set_ylim(0, max(values) * 1.2)
    ax.legend(fontsize=10)
    fig.tight_layout()

    output_path = "quantum_distribution.png"
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    print(f"\n  Histogram saved to: {output_path}")

    return counts


if __name__ == "__main__":
    # Single coin flip
    outcome = flip_quantum_coin()
    print(f"Quantum Coin Flip Result: {outcome}\n")

    # Statistical verification
    verify_quantum_distribution()
