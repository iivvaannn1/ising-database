
import matplotlib.pyplot as plt

from database import get_connection


EXPERIMENT_NAME = "Ising model: finite-size scaling study"

TC = 2.269


def load_results():

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT
                s.temperature,
                s.N,

                AVG(rr.avg_energy_per_spin)
                    AS energy,

                AVG(rr.avg_abs_magnetization_per_spin)
                    AS magnetization,

                AVG(rr.heat_capacity_per_spin)
                    AS heat_capacity,

                AVG(rr.susceptibility_per_spin)
                    AS susceptibility,

                COUNT(*) AS repetitions

            FROM simulation_runs s

            JOIN run_results rr
                ON s.run_id = rr.run_id

            JOIN experiments e
                ON s.experiment_id = e.experiment_id

            WHERE e.name = ?
              AND s.status = 'completed'

            GROUP BY s.N, s.temperature

            ORDER BY s.N, s.temperature
        """, (EXPERIMENT_NAME,)).fetchall()

        return [dict(row) for row in rows]


def plot_results():

    data = load_results()

    if not data:
        print("No results found!")
        print("Check experiment name in visualization.py")
        return

    lattice_sizes = sorted(set(
        row["N"] for row in data
    ))

    plots = [
    ("energy", "Energy per spin", r"$E/N^2$"),
    ("magnetization", "Magnetization", r"$|M|/N^2$"),
    ("heat_capacity", "Heat capacity", r"$C/N^2$"),
    ("susceptibility", "Susceptibility", r"$\chi/N^2$")
    ]

    for parameter, title, ylabel in plots:

        plt.figure(figsize=(9, 6))

        for N in lattice_sizes:

            subset = [
                row for row in data
                if row["N"] == N
            ]

            temperatures = [
                row["temperature"] for row in subset
            ]

            values = [
                row[parameter] for row in subset
            ]

            plt.plot(
                temperatures,
                values,
                marker="o",
                markersize=4,
                label=f"N = {N}"
            )

        plt.axvline(
            TC,
            color="red",
            linestyle="--",
            label=f"Theoretical Tc = {TC}"
        )

        plt.xlabel("Temperature T")
        plt.ylabel(ylabel)

        plt.title(title)

        plt.grid(True)
        plt.legend()

        plt.tight_layout()

        plt.savefig(
            f"results/{parameter}.png",
            dpi=300
        )

    plt.show()

    print("\nGraphs saved in results/")


if __name__ == "__main__":

    plot_results()
