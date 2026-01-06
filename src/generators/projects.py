import uuid
import random
from datetime import datetime, timedelta


def _uuid():
    return str(uuid.uuid4())


def _random_past_date(months_back=12):
    days = random.randint(0, months_back * 30)
    return datetime.utcnow() - timedelta(days=days)

def generate_projects(conn, teams):
    """
    Generates projects and sections for each team.

    Returns:
    - projects: list of dicts
    - sections: list of dicts
    """

    cursor = conn.cursor()

    projects = []
    sections = []

    # Section templates by project type
    SECTION_TEMPLATES = {
        "Sprint": ["Backlog", "In Progress", "Code Review", "Done"],
        "Bug Tracking": ["New", "Investigating", "Fixing", "Verified"],
        "Campaign": ["Planned", "In Design", "Live", "Completed"],
        "Operational": ["To Do", "In Progress", "Blocked", "Done"],
    }

    # Project name templates by function
    PROJECT_NAME_TEMPLATES = {
        "Engineering": [
            "Q{q} Platform Sprint",
            "Infrastructure Improvements Q{q}",
            "Payments Reliability Sprint",
            "API Performance Enhancements",
        ],
        "Marketing": [
            "Product Launch Campaign",
            "Q{q} Demand Generation",
            "Brand Awareness Initiative",
            "Content Marketing Sprint",
        ],
        "Operations": [
            "Customer Support Optimization",
            "Internal Process Improvements",
            "Compliance & Audit Prep",
            "Onboarding Workflow Cleanup",
        ],
    }

    PROJECT_TYPES_BY_FUNCTION = {
        "Engineering": ["Sprint", "Bug Tracking"],
        "Marketing": ["Campaign"],
        "Operations": ["Operational"],
    }

    for team in teams:
        function = team["function"]

        # Each team owns multiple projects
        num_projects = random.randint(3, 7)

        for _ in range(num_projects):
            project_type = random.choice(PROJECT_TYPES_BY_FUNCTION[function])
            template = random.choice(PROJECT_NAME_TEMPLATES[function])

            project_name = template.format(q=random.randint(1, 4))
            created_at = _random_past_date(9)

            # Start & end dates
            start_date = created_at.date()
            end_date = None

            if project_type == "Sprint":
                end_date = start_date + timedelta(days=14)
            elif project_type == "Campaign":
                end_date = start_date + timedelta(days=random.randint(30, 90))

            project = {
                "project_id": _uuid(),
                "team_id": team["team_id"],
                "name": project_name,
                "project_type": project_type,
                "start_date": start_date,
                "end_date": end_date,
                "created_at": created_at,
            }

            projects.append(project)

            cursor.execute(
                """
                INSERT INTO projects (
                    project_id, team_id, name, project_type,
                    start_date, end_date, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    project["project_id"],
                    project["team_id"],
                    project["name"],
                    project["project_type"],
                    project["start_date"],
                    project["end_date"],
                    project["created_at"],
                ),
            )

            section_names = SECTION_TEMPLATES[project_type]

            for position, section_name in enumerate(section_names):
                section = {
                    "section_id": _uuid(),
                    "project_id": project["project_id"],
                    "name": section_name,
                    "position": position,
                }

                sections.append(section)

                cursor.execute(
                    """
                    INSERT INTO sections (
                        section_id, project_id, name, position
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        section["section_id"],
                        section["project_id"],
                        section["name"],
                        section["position"],
                    ),
                )

    conn.commit()
    return projects, sections
