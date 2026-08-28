import csv
from pathlib import Path
from datetime import datetime


LOG_FILE = Path("logs/audit_log.csv")


def save_review(case_id, ai_diagnosis, decision, reviewer_comment=""):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    file_exists = LOG_FILE.exists()

    with open(LOG_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "timestamp",
                "case_id",
                "ai_root_cause",
                "decision",
                "reviewer_comment"
            ])

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            case_id,
            ai_diagnosis.get("root_cause", ""),
            decision,
            reviewer_comment
        ])