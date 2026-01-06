import uuid
import random
from datetime import datetime, timedelta

from faker import Faker

fake = Faker()

def _uuid():
    return str(uuid.uuid4())


def _random_past_date(years_back=3):
    days = random.randint(0, 365 * years_back)
    return datetime.utcnow() - timedelta(days=days)

def generate_users(conn, org_size: int):
    """
    Generates:
    - One organization
    - Multiple teams
    - Users
    - Team memberships

    Returns:
    - users: list of dicts
    - teams: list of dicts
    """

    cursor = conn.cursor()

    org_id = _uuid()
    org_name = "Acme Software Inc"
    domain = "acme.com"
    created_at = _random_past_date(4)

    cursor.execute(
        """
        INSERT INTO organizations (org_id, name, domain, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (org_id, org_name, domain, created_at),
    )

    team_specs = [
        ("Platform Engineering", "Engineering"),
        ("Payments Engineering", "Engineering"),
        ("Growth Marketing", "Marketing"),
        ("Product Marketing", "Marketing"),
        ("Business Operations", "Operations"),
        ("Customer Operations", "Operations"),
    ]

    teams = []
    for name, function in team_specs:
        team = {
            "team_id": _uuid(),
            "org_id": org_id,
            "name": name,
            "function": function,
            "created_at": _random_past_date(3),
        }
        teams.append(team)

        cursor.execute(
            """
            INSERT INTO teams (team_id, org_id, name, function, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                team["team_id"],
                team["org_id"],
                team["name"],
                team["function"],
                team["created_at"],
            ),
        )

    users = []

    role_distribution = (
        ["IC"] * 80
        + ["Manager"] * 18
        + ["Admin"] * 2
    )

    for _ in range(org_size):
        first = fake.first_name()
        last = fake.last_name()

        user = {
            "user_id": _uuid(),
            "org_id": org_id,
            "full_name": f"{first} {last}",
            "email": f"{first.lower()}.{last.lower()}@{domain}",
            "role": random.choice(role_distribution),
            "created_at": _random_past_date(3),
        }

        users.append(user)

        cursor.execute(
            """
            INSERT INTO users (user_id, org_id, full_name, email, role, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user["user_id"],
                user["org_id"],
                user["full_name"],
                user["email"],
                user["role"],
                user["created_at"],
            ),
        )

    for user in users:
        # Most users belong to exactly one team
        num_teams = 1 if random.random() < 0.85 else 2
        assigned_teams = random.sample(teams, k=num_teams)

        for team in assigned_teams:
            joined_at = max(user["created_at"], team["created_at"])

            cursor.execute(
                """
                INSERT INTO team_memberships (team_id, user_id, joined_at)
                VALUES (?, ?, ?)
                """,
                (team["team_id"], user["user_id"], joined_at),
            )

    conn.commit()
    return users, teams
