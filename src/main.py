import os
import sqlite3
from datetime import datetime
from dotenv import load_dotenv

from generators.users import generate_users
from generators.projects import generate_projects
from generators.tasks import generate_tasks
from generators.comments import generate_comments
from generators.tags import generate_tags

from utils.db_utils import initialize_database
from utils.distributions import set_global_seed

def main():
    """
    Orchestrates end-to-end generation of a realistic Asana workspace
    and persists it as a SQLite database.
    """

    load_dotenv()

    DB_PATH = os.getenv("DB_PATH", "output/asana_simulation.sqlite")
    RANDOM_SEED = int(os.getenv("RANDOM_SEED", 42))
    ORG_SIZE = int(os.getenv("ORG_SIZE", 6000))  

    print(" Initializing Asana workspace simulation...")
    print(f"Target org size: {ORG_SIZE} users")

    set_global_seed(RANDOM_SEED)

    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    initialize_database(conn)

    print("Generating organization, teams, and users...")
    users, teams = generate_users(conn, org_size=ORG_SIZE)

    print("Generating projects and sections...")
    projects, sections = generate_projects(conn, teams)

    print("Generating tasks and subtasks...")
    tasks, subtasks = generate_tasks(conn, projects, sections, users)

    print("Generating comments...")
    generate_comments(conn, tasks, users)

    print("Generating tags...")
    generate_tags(conn, tasks)

    conn.commit()
    conn.close()

    print("Asana simulation complete!")
    print(f"Database written to: {DB_PATH}")


if __name__ == "__main__":
    main()
