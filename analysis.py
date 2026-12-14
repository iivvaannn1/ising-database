
from database import get_connection


def show_experiments():

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT *
            FROM experiments
        """).fetchall()

        print("\nEXPERIMENTS")

        for row in rows:
            print(dict(row))


def show_simulation_runs():

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                run_id,
                N,
                temperature,
                J,
                h,
                status
            FROM simulation_runs
        """).fetchall()

        print("\nSIMULATION RUNS")

        for row in rows:
            print(dict(row))


def show_results():

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                s.run_id,
                s.temperature,
                rr.avg_energy_per_spin,
                rr.avg_abs_magnetization_per_spin,
                rr.heat_capacity_per_spin,
                rr.susceptibility_per_spin
            FROM simulation_runs s
            JOIN run_results rr
                ON s.run_id = rr.run_id
            ORDER BY s.temperature
        """).fetchall()

        print("\nSIMULATION RESULTS")

        for row in rows:
            print(dict(row))


def find_max_susceptibility():

    with get_connection() as conn:
        row = conn.execute("""
            SELECT
                s.N,
                s.temperature,
                rr.susceptibility_per_spin
            FROM simulation_runs s
            JOIN run_results rr
                ON s.run_id = rr.run_id
            ORDER BY rr.susceptibility_per_spin DESC
            LIMIT 1
        """).fetchone()

        print("\nMAX SUSCEPTIBILITY")
        print(dict(row))


def check_real_experiment():

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT
                e.name,
                s.run_id,
                s.N,
                s.temperature,
                rr.avg_energy_per_spin,
                rr.avg_abs_magnetization_per_spin,
                rr.heat_capacity_per_spin,
                rr.susceptibility_per_spin
            FROM experiments e
            JOIN simulation_runs s
                ON e.experiment_id = s.experiment_id
            JOIN run_results rr
                ON s.run_id = rr.run_id
            WHERE e.name = ?
            ORDER BY s.temperature
        """, (
            "Ising model: real temperature study",
        )).fetchall()

        print("\nREAL PHYSICAL RESULTS")

        for row in rows:
            print(dict(row))


def check_data_counts():

    with get_connection() as conn:

        tables = [
            "experiments",
            "simulation_runs",
            "run_results",
            "measurements",
            "snapshots"
        ]

        print("\nDATABASE STATISTICS")

        for table in tables:

            count = conn.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {count}")



def average_energy_by_temperature():

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT
                s.temperature,
                AVG(rr.avg_energy_per_spin) AS mean_energy
            FROM simulation_runs s

            JOIN run_results rr
                ON s.run_id = rr.run_id

            JOIN experiments e
                ON s.experiment_id = e.experiment_id

            WHERE e.name = 'Ising model: real temperature study'

            GROUP BY s.temperature
            ORDER BY s.temperature
        """).fetchall()

        print("\nAVERAGE ENERGY")

        for row in rows:
            print(dict(row))



def find_ordered_states():

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                s.temperature,
                s.N,
                rr.avg_abs_magnetization_per_spin
            FROM simulation_runs s
            JOIN run_results rr
                ON s.run_id = rr.run_id
            WHERE rr.avg_abs_magnetization_per_spin > 0.8
            ORDER BY rr.avg_abs_magnetization_per_spin DESC
        """).fetchall()

        print("\nORDERED STATES")

        for row in rows:
            print(dict(row))


def find_max_heat_capacity():

    with get_connection() as conn:
        row = conn.execute("""
            SELECT
                s.temperature,
                s.N,
                rr.heat_capacity_per_spin
            FROM simulation_runs s
            JOIN run_results rr
                ON s.run_id = rr.run_id
            ORDER BY rr.heat_capacity_per_spin DESC
            LIMIT 1
        """).fetchone()

        print("\nMAX HEAT CAPACITY")
        print(dict(row))


def get_time_evolution(run_id):

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                step,
                energy_total,
                magnetization_total
            FROM measurements
            WHERE run_id = ?
            ORDER BY step
        """, (run_id,)).fetchall()

        print("\nTIME EVOLUTION")

        for row in rows:
            print(dict(row))


if __name__ == "__main__":

    check_real_experiment()
    check_data_counts()
    show_experiments()
    show_simulation_runs()
    show_results()

    find_max_susceptibility()
    average_energy_by_temperature()
    find_ordered_states()
    find_max_heat_capacity()

    get_time_evolution(1)
