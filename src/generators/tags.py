import uuid
import random

def _uuid():
    return str(uuid.uuid4())

def generate_tags(conn, tasks):
    """
    Generates global tags and sparse task–tag associations.
    """

    cursor = conn.cursor()

    # Global tag vocabulary (curated, realistic)
    TAG_NAMES = [
        "urgent",
        "blocked",
        "customer-facing",
        "high-priority",
        "low-priority",
        "tech-debt",
        "follow-up",
        "compliance",
    ]

    tags = []

    for name in TAG_NAMES:
        tag = {
            "tag_id": _uuid(),
            "name": name,
        }
        tags.append(tag)

        cursor.execute(
            """
            INSERT INTO tags (tag_id, name)
            VALUES (?, ?)
            """,
            (tag["tag_id"], tag["name"]),
        )

    tag_ids = [t["tag_id"] for t in tags]

    for task in tasks:
        # Most tasks have 0–1 tags, few have 2
        num_tags = random.choices(
            population=[0, 1, 2],
            weights=[0.6, 0.3, 0.1],
            k=1,
        )[0]

        if num_tags == 0:
            continue

        assigned_tags = random.sample(tag_ids, k=num_tags)

        for tag_id in assigned_tags:
            cursor.execute(
                """
                INSERT INTO task_tags (task_id, tag_id)
                VALUES (?, ?)
                """,
                (task["task_id"], tag_id),
            )

    conn.commit()
