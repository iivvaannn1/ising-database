
import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).parent / "database" / "ising.db"


def save_measurements(run_id, measurements):

    with get_connection() as conn:

        conn.executemany(
            """
            INSERT INTO measurements (
                run_id,
                step,
                energy_total,
                magnetization_total
            )
            VALUES (?, ?, ?, ?)
            """,
            [
                (run_id, step, energy, magnetization)
                for step, energy, magnetization in measurements
            ]
        )

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():

    with get_connection() as conn:

        conn.executescript("""

        CREATE TABLE IF NOT EXISTS experiments (
            experiment_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );


        CREATE TABLE IF NOT EXISTS simulation_runs (
            run_id INTEGER PRIMARY KEY,

            experiment_id INTEGER NOT NULL,

            N INTEGER NOT NULL,
            temperature REAL NOT NULL,
            J REAL NOT NULL,
            h REAL NOT NULL DEFAULT 0,

            equilibration_sweeps INTEGER NOT NULL,
            measurement_sweeps INTEGER NOT NULL,

            seed INTEGER,

            status TEXT NOT NULL DEFAULT 'pending',

            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (experiment_id)
                REFERENCES experiments(experiment_id)
                ON DELETE CASCADE,

            CHECK (N > 0),
            CHECK (temperature > 0),
            CHECK (J > 0),
            CHECK (equilibration_sweeps >= 0),
            CHECK (measurement_sweeps > 0),

            CHECK (
                status IN (
                    'pending',
                    'running',
                    'completed',
                    'failed'
                )
            )
        );


        CREATE TABLE IF NOT EXISTS run_results (
            run_id INTEGER PRIMARY KEY,

            avg_energy_per_spin REAL,
            avg_magnetization_per_spin REAL,
            avg_abs_magnetization_per_spin REAL,

            heat_capacity_per_spin REAL,
            susceptibility_per_spin REAL,

            acceptance_rate REAL,

            FOREIGN KEY (run_id)
                REFERENCES simulation_runs(run_id)
                ON DELETE CASCADE,

            CHECK (
                acceptance_rate IS NULL
                OR acceptance_rate BETWEEN 0 AND 1
            )
        );


        CREATE TABLE IF NOT EXISTS measurements (
            measurement_id INTEGER PRIMARY KEY,

            run_id INTEGER NOT NULL,
            step INTEGER NOT NULL,

            energy_total REAL NOT NULL,
            magnetization_total REAL NOT NULL,

            FOREIGN KEY (run_id)
                REFERENCES simulation_runs(run_id)
                ON DELETE CASCADE,

            UNIQUE (run_id, step),
            CHECK (step >= 0)
        );


        CREATE TABLE IF NOT EXISTS snapshots (
            snapshot_id INTEGER PRIMARY KEY,

            run_id INTEGER NOT NULL,
            step INTEGER NOT NULL,

            spin_data BLOB NOT NULL,

            encoding TEXT NOT NULL DEFAULT 'int8',

            FOREIGN KEY (run_id)
                REFERENCES simulation_runs(run_id)
                ON DELETE CASCADE,

            UNIQUE (run_id, step),
            CHECK (step >= 0)
        );


        CREATE INDEX IF NOT EXISTS idx_runs_temperature
        ON simulation_runs(temperature);


        CREATE INDEX IF NOT EXISTS idx_runs_size_temperature
        ON simulation_runs(N, temperature);


        CREATE INDEX IF NOT EXISTS idx_runs_experiment
        ON simulation_runs(experiment_id);


        CREATE INDEX IF NOT EXISTS idx_measurements_run
        ON measurements(run_id, step);


        CREATE INDEX IF NOT EXISTS idx_snapshots_run
        ON snapshots(run_id, step);

        """)


def create_experiment(name, description=""):

    with get_connection() as conn:

        cursor = conn.execute(
            """
            INSERT INTO experiments (name, description)
            VALUES (?, ?)
            """,
            (name, description)
        )

        return cursor.lastrowid


def create_run(
    experiment_id,
    N,
    temperature,
    J=1.0,
    h=0.0,
    equilibration_sweeps=5000,
    measurement_sweeps=10000,
    seed=None
):

    with get_connection() as conn:

        cursor = conn.execute(
            """
            INSERT INTO simulation_runs (
                experiment_id,
                N,
                temperature,
                J,
                h,
                equilibration_sweeps,
                measurement_sweeps,
                seed
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                experiment_id,
                N,
                temperature,
                J,
                h,
                equilibration_sweeps,
                measurement_sweeps,
                seed
            )
        )

        return cursor.lastrowid


def save_results(
    run_id,
    energy,
    magnetization,
    abs_magnetization,
    heat_capacity,
    susceptibility,
    acceptance_rate
):

    with get_connection() as conn:

        conn.execute(
            """
            INSERT INTO run_results (
                run_id,
                avg_energy_per_spin,
                avg_magnetization_per_spin,
                avg_abs_magnetization_per_spin,
                heat_capacity_per_spin,
                susceptibility_per_spin,
                acceptance_rate
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                energy,
                magnetization,
                abs_magnetization,
                heat_capacity,
                susceptibility,
                acceptance_rate
            )
        )

        conn.execute(
            """
            UPDATE simulation_runs
            SET status = 'completed'
            WHERE run_id = ?
            """,
            (run_id,)
        )


def save_measurement(run_id, step, energy, magnetization):

    with get_connection() as conn:

        conn.execute(
            """
            INSERT INTO measurements (
                run_id,
                step,
                energy_total,
                magnetization_total
            )
            VALUES (?, ?, ?, ?)
            """,
            (run_id, step, energy, magnetization)
        )


def save_snapshot(run_id, step, spin_data):

    with get_connection() as conn:

        conn.execute(
            """
            INSERT INTO snapshots (
                run_id,
                step,
                spin_data
            )
            VALUES (?, ?, ?)
            """,
            (run_id, step, sqlite3.Binary(spin_data))
        )


def get_snapshot(snapshot_id):

    with get_connection() as conn:

        row = conn.execute(
            """
            SELECT spin_data
            FROM snapshots
            WHERE snapshot_id = ?
            """,
            (snapshot_id,)
        ).fetchone()

        if row is None:
            return None

        return row["spin_data"]
