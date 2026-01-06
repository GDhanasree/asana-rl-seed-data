import uuid
import random
from datetime import timedelta

def _uuid():
    return str(uuid.uuid4())

def generate_comments(conn, tasks, users):
    """
    Generates realistic task comments (stories/activity).
    """

    cursor = conn.cursor()

    user_ids = [u["user_id"] for u in users]

    COMMENT_TEMPLATES = [
        "Blocked on dependency, will update once resolved.",
        "Pushed initial changes, please review.",
        "Following up on this task.",
        "This is ready for review.",
        "Waiting for confirmation from stakeholders.",
        "Addressed feedback, updated the task.",
        "Investigating the issue further.",
        "Can we reprioritize this?",
    ]

    for task in tasks:
        created_at = task["created_at"]

        # Comment count logic
        # Most tasks: 0–1 comments
        # Overdue / incomplete tasks: more discussion
        if not task["completed"] and task["due_date"] is not None:
            num_comments = random.choice([0, 1, 2, 3])
        else:
            num_comments = random.choice([0, 0, 1])

        for _ in range(num_comments):
            author_id = (
                task["assignee_id"]
                if task["assignee_id"] and random.random() < 0.6
                else random.choice(user_ids)
            )

            comment_time = created_at + timedelta(
                days=random.randint(0, 14)
            )

            cursor.execute(
                """
                INSERT INTO comments (
                    comment_id, task_id, author_id,
                    content, created_at
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    _uuid(),
                    task["task_id"],
                    author_id,
                    random.choice(COMMENT_TEMPLATES),
                    comment_time,
                ),
            )

    conn.commit()
