import uuid
import random
from datetime import datetime, timedelta

def _uuid():
    return str(uuid.uuid4())


def _business_day_after(date, days):
    """
    Returns a date after N business days (approx).
    """
    return date + timedelta(days=int(days * 1.4))

def generate_tasks(conn, projects, sections, users):
    """
    Generates tasks and subtasks with realistic distributions.

    Returns:
    - tasks
    - subtasks
    """

    cursor = conn.cursor()

    tasks = []
    subtasks = []

    # Map users by team
    users_by_team = {}
    for user in users:
        users_by_team.setdefault(user["org_id"], []).append(user)

    for project in projects:
        project_id = project["project_id"]
        project_type = project["project_type"]

        # Sections belonging to this project
        project_sections = [
            s for s in sections if s["project_id"] == project_id
        ]

        # Some projects intentionally have very few tasks
        num_tasks = random.choice(
            [0, random.randint(5, 15), random.randint(20, 40)]
        )

        for _ in range(num_tasks):
            section = random.choice(project_sections)

            created_at = datetime.utcnow() - timedelta(
                days=random.randint(1, 120)
            )

            if project_type in ("Sprint", "Bug Tracking"):
                name = random.choice(
                    [
                        "Improve API latency",
                        "Fix authentication edge case",
                        "Refactor payment service",
                        "Add unit tests for billing",
                        "Handle null response scenario",
                    ]
                )
            elif project_type == "Campaign":
                name = random.choice(
                    [
                        "Design launch creatives",
                        "Publish blog announcement",
                        "Prepare email marketing copy",
                        "Coordinate influencer outreach",
                    ]
                )
            else:
                name = random.choice(
                    [
                        "Update onboarding checklist",
                        "Audit internal process",
                        "Resolve customer escalation",
                        "Document SOP changes",
                    ]
                )

            assignee_id = None
            if random.random() > 0.15:  # ~15% unassigned
                assignee_id = random.choice(users)["user_id"]

            due_date = None
            roll = random.random()

            if roll < 0.25:
                due_date = _business_day_after(created_at, 5).date()
            elif roll < 0.65:
                due_date = _business_day_after(created_at, 20).date()
            elif roll < 0.85:
                due_date = _business_day_after(created_at, 60).date()
            elif roll < 0.95:
                due_date = None
            else:
                # Overdue task
                due_date = (created_at - timedelta(days=5)).date()

            completion_rates = {
                "Sprint": random.uniform(0.7, 0.85),
                "Bug Tracking": random.uniform(0.6, 0.7),
                "Campaign": random.uniform(0.6, 0.75),
                "Operational": random.uniform(0.4, 0.55),
            }

            completed = random.random() < completion_rates[project_type]
            completed_at = None

            if completed:
                completed_at = created_at + timedelta(
                    days=random.randint(1, 14)
                )

            task = {
                "task_id": _uuid(),
                "project_id": project_id,
                "section_id": section["section_id"],
                "name": name,
                "description": None,
                "assignee_id": assignee_id,
                "due_date": due_date,
                "created_at": created_at,
                "completed": completed,
                "completed_at": completed_at,
            }

            tasks.append(task)

            cursor.execute(
                """
                INSERT INTO tasks (
                    task_id, project_id, section_id, name,
                    description, assignee_id, due_date,
                    created_at, completed, completed_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    task["task_id"],
                    task["project_id"],
                    task["section_id"],
                    task["name"],
                    task["description"],
                    task["assignee_id"],
                    task["due_date"],
                    task["created_at"],
                    task["completed"],
                    task["completed_at"],
                ),
            )

            if random.random() < 0.5:
                for _ in range(random.randint(1, 4)):
                    sub_completed = random.random() < 0.75
                    sub_completed_at = None

                    if sub_completed:
                        sub_completed_at = created_at + timedelta(
                            days=random.randint(1, 10)
                        )

                    subtask = {
                        "subtask_id": _uuid(),
                        "parent_task_id": task["task_id"],
                        "name": random.choice(
                            [
                                "Write tests",
                                "Update documentation",
                                "Handle edge case",
                                "Code review changes",
                            ]
                        ),
                        "assignee_id": assignee_id,
                        "due_date": due_date,
                        "completed": sub_completed,
                        "completed_at": sub_completed_at,
                    }

                    subtasks.append(subtask)

                    cursor.execute(
                        """
                        INSERT INTO subtasks (
                            subtask_id, parent_task_id, name,
                            assignee_id, due_date,
                            completed, completed_at
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            subtask["subtask_id"],
                            subtask["parent_task_id"],
                            subtask["name"],
                            subtask["assignee_id"],
                            subtask["due_date"],
                            subtask["completed"],
                            subtask["completed_at"],
                        ),
                    )

    conn.commit()
    return tasks, subtasks
