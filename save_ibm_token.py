"""
save_ibm_token.py - One-time IBM Quantum account setup.

Run this script once to save your IBM Quantum API token locally.
After that, streamlit_app.py will authenticate automatically.

Get your free token at: https://quantum.ibm.com
"""

from qiskit_ibm_runtime import QiskitRuntimeService


def main():
    print("=" * 55)
    print("  IBM Quantum Account Setup")
    print("=" * 55)
    print()
    print("  Get your API token from: https://quantum.ibm.com")
    print()

    token = input("  Paste your API token: ").strip()

    if not token:
        print("\n  No token provided. Aborting.")
        return

    print("\n  Saving account...")
    QiskitRuntimeService.save_account(
        channel="ibm_quantum_platform",
        token=token,
        overwrite=True,
    )
    print("  Account saved successfully!\n")

    # Verify by listing available backends
    print("  Verifying connection...")
    service = QiskitRuntimeService(channel="ibm_quantum_platform")
    backends = service.backends(operational=True)
    print(f"  Found {len(backends)} available backend(s):\n")
    for b in backends[:10]:
        print(f"    - {b.name}  ({b.num_qubits} qubits)")
    if len(backends) > 10:
        print(f"    ... and {len(backends) - 10} more")

    print("\n" + "=" * 55)
    print("  Setup complete! You can now use Real IBM Hardware")
    print("  mode in the Streamlit dashboard.")
    print("=" * 55)


if __name__ == "__main__":
    main()
