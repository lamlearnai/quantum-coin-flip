"""
test_setup.py - Verify that the Qiskit + Aer environment is correctly configured.
"""

from qiskit_aer import AerSimulator

def main():
    # Initialize the AerSimulator backend
    simulator = AerSimulator()

    # Retrieve and display backend details
    print(f"Backend name : {simulator.name}")
    print(f"Max qubits   : {simulator.configuration().n_qubits}")
    print("\nEnvironment is successfully configured!")

if __name__ == "__main__":
    main()
