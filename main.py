from run_experiments import main as run_experiments
from visualization import plot_results


def main():
    print("=" * 50)
    print("ISING MODEL — NUMERICAL SIMULATION")
    print("=" * 50)

    # Этап 1. Проведение экспериментов
    print("\n[1/2] Running simulations...")

    run_experiments()

    # Этап 2. Построение графиков
    print("\n[2/2] Building graphs...")

    plot_results()

    print("\nProject completed successfully!")


if __name__ == "__main__":
    main()