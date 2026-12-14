
import numpy as np


def initialize_lattice(N, rng):
    """
    Создание случайной решётки спинов N x N.
    Каждый спин принимает значение -1 или +1.
    """

    spins = rng.choice([-1, 1], size=(N, N))

    return spins.astype(np.int8)


def calculate_energy(spins, J, h):
    """
    Расчёт полной энергии системы.
    Используются периодические граничные условия.
    """

    right = np.roll(spins, -1, axis=1)
    down = np.roll(spins, -1, axis=0)

    interaction_energy = -J * np.sum(
        spins * (right + down)
    )

    magnetic_energy = -h * np.sum(spins)

    return interaction_energy + magnetic_energy


def calculate_magnetization(spins):
    """
    Расчёт суммарного магнитного момента.
    """

    return np.sum(spins)


def metropolis_step(spins, T, J, h, rng):
    """
    Одна попытка переворота случайного спина.
    """

    N = spins.shape[0]

    i = rng.integers(0, N)
    j = rng.integers(0, N)

    spin = spins[i, j]

    neighbors = (
        spins[(i + 1) % N, j]
        + spins[(i - 1) % N, j]
        + spins[i, (j + 1) % N]
        + spins[i, (j - 1) % N]
    )

    delta_E = 2 * spin * (J * neighbors + h)

    if delta_E <= 0:
        spins[i, j] = -spin
        return True

    probability = np.exp(-delta_E / T)

    if rng.random() < probability:
        spins[i, j] = -spin
        return True

    return False


def run_simulation(
    N,
    T,
    J=1.0,
    h=0.0,
    equilibration_sweeps=200,
    measurement_sweeps=500,
    measure_interval=10,
    seed=42
):
    """
    Полное моделирование системы Изинга.

    Один MCS = N*N попыток переворота спинов.
    """

    rng = np.random.default_rng(seed)

    spins = initialize_lattice(N, rng)

    # Термализация

    for _ in range(equilibration_sweeps):

        for _ in range(N * N):

            metropolis_step(spins, T, J, h, rng)

    # Сбор статистики

    energies = []
    magnetizations = []
    measurements = []

    accepted = 0
    attempts = 0

    for sweep in range(1, measurement_sweeps + 1):

        for _ in range(N * N):

            if metropolis_step(spins, T, J, h, rng):
                accepted += 1

            attempts += 1

        # Сохраняем измерения через заданный интервал

        if (
            sweep % measure_interval == 0
            or sweep == measurement_sweeps
        ):

            energy = calculate_energy(spins, J, h)
            magnetization = calculate_magnetization(spins)

            energies.append(energy)
            magnetizations.append(magnetization)

            measurements.append((
                sweep,
                float(energy),
                float(magnetization)
            ))

    energies = np.array(energies, dtype=float)
    magnetizations = np.array(magnetizations, dtype=float)

    # Статистические средние

    N_spins = N * N

    mean_E = np.mean(energies)
    mean_E2 = np.mean(energies ** 2)

    mean_M = np.mean(magnetizations)
    mean_abs_M = np.mean(np.abs(magnetizations))
    mean_M2 = np.mean(magnetizations ** 2)

    # Физические характеристики на один спин

    energy_per_spin = mean_E / N_spins

    magnetization_per_spin = mean_M / N_spins

    abs_magnetization_per_spin = mean_abs_M / N_spins

    heat_capacity = (
        (mean_E2 - mean_E ** 2)
        / (N_spins * T ** 2)
    )

    susceptibility = (
        (mean_M2 - mean_abs_M ** 2)
        / (N_spins * T)
    )

    acceptance_rate = accepted / attempts

    results = {
        "avg_energy_per_spin": energy_per_spin,
        "avg_magnetization_per_spin": magnetization_per_spin,
        "avg_abs_magnetization_per_spin": abs_magnetization_per_spin,
        "heat_capacity_per_spin": heat_capacity,
        "susceptibility_per_spin": susceptibility,
        "acceptance_rate": acceptance_rate
    }

    return results, measurements, spins


if __name__ == "__main__":

    results, measurements, spins = run_simulation(
        N=20,
        T=2.3,
        J=1.0,
        h=0.0,
        equilibration_sweeps=200,
        measurement_sweeps=500,
        measure_interval=10,
        seed=42
    )

    print("SIMULATION RESULTS")

    for name, value in results.items():
        print(f"{name}: {value:.6f}")

    print("\nNumber of measurements:", len(measurements))

    print("\nFinal lattice:")
    print(spins)
