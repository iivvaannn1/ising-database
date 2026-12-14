
import numpy as np
import time

from database import (
    initialize_database,
    create_experiment,
    create_run,
    save_results,
    save_measurements,
    save_snapshot,
)

from ising_model import run_simulation


def main():

    initialize_database()

    # ========================================================
    # ПАРАМЕТРЫ ИССЛЕДОВАНИЯ
    # ========================================================

    lattice_sizes = [20, 40, 60]

    temperatures = np.round(
        np.arange(1.80, 2.801, 0.05), 2
    )

    J = 1.0
    h = 0.0

    equilibration_sweeps = 5000
    measurement_sweeps = 5000
    measure_interval = 10

    repetitions = 5

    experiment_name = "Ising model: finite-size scaling study"

    # ========================================================
    # СОЗДАНИЕ ЭКСПЕРИМЕНТА
    # ========================================================

    experiment_id = create_experiment(
        experiment_name,
        description=(
            "Исследование конечномерных эффектов "
            "двумерной модели Изинга методом Монте-Карло. "
            "Сравнение решёток 20x20, 40x40 и 60x60. "
            "Температурный диапазон 1.80-2.80."
        )
    )

    total_runs = (
        len(lattice_sizes)
        * len(temperatures)
        * repetitions
    )

    current_run = 0

    start_time = time.time()

    print("=" * 60)
    print("ISING MODEL: FINITE-SIZE SCALING STUDY")
    print("=" * 60)

    print(f"Experiment ID: {experiment_id}")
    print(f"Lattice sizes: {lattice_sizes}")
    print(f"Number of temperatures: {len(temperatures)}")
    print(f"Repetitions: {repetitions}")
    print(f"Total runs: {total_runs}")

    # ========================================================
    # ОСНОВНОЙ ЦИКЛ МОДЕЛИРОВАНИЯ
    # ========================================================

    for size_index, N in enumerate(lattice_sizes):

        print("\n" + "=" * 60)
        print(f"LATTICE SIZE: {N} x {N}")
        print("=" * 60)

        for temp_index, T in enumerate(temperatures):

            print(f"\nTemperature: {T:.2f}")

            for repetition in range(repetitions):

                current_run += 1

                # Уникальное начальное значение генератора
                seed = (
                    10000
                    + size_index * 10000
                    + temp_index * 100
                    + repetition
                )

                print(
                    f"\nRun {current_run}/{total_runs} "
                    f"| N={N} | T={T:.2f} "
                    f"| Repetition={repetition + 1}",
                    flush=True
                )

                # Создание записи запуска в БД
                run_id = create_run(
                    experiment_id=experiment_id,
                    N=N,
                    temperature=float(T),
                    J=J,
                    h=h,
                    equilibration_sweeps=equilibration_sweeps,
                    measurement_sweeps=measurement_sweeps,
                    seed=seed,
                )

                # Проведение моделирования
                results, measurements, spins = run_simulation(
                    N=N,
                    T=float(T),
                    J=J,
                    h=h,
                    equilibration_sweeps=equilibration_sweeps,
                    measurement_sweeps=measurement_sweeps,
                    measure_interval=measure_interval,
                    seed=seed,
                )

                # Сохранение физических характеристик
                save_results(
                    run_id,
                    results["avg_energy_per_spin"],
                    results["avg_magnetization_per_spin"],
                    results["avg_abs_magnetization_per_spin"],
                    results["heat_capacity_per_spin"],
                    results["susceptibility_per_spin"],
                    results["acceptance_rate"],
                )

                # Сохранение временных измерений
                save_measurements(
                    run_id,
                    measurements
                )

                # Сохранение конечной конфигурации спинов
                save_snapshot(
                    run_id,
                    measurement_sweeps,
                    spins.tobytes()
                )

                print(
                    f"E/N = {results['avg_energy_per_spin']:.5f}, "
                    f"|M|/N = {results['avg_abs_magnetization_per_spin']:.5f}, "
                    f"C = {results['heat_capacity_per_spin']:.5f}, "
                    f"chi = {results['susceptibility_per_spin']:.5f}, "
                    f"acceptance = {results['acceptance_rate']:.5f}",
                    flush=True
                )

    # ========================================================
    # ЗАВЕРШЕНИЕ ЭКСПЕРИМЕНТА
    # ========================================================

    elapsed_time = time.time() - start_time

    print("\n" + "=" * 60)
    print("EXPERIMENT COMPLETED")
    print("=" * 60)

    print(f"Experiment ID: {experiment_id}")
    print(f"Total runs: {total_runs}")
    print(f"Elapsed time: {elapsed_time / 60:.2f} minutes")


if __name__ == "__main__":
    main()
