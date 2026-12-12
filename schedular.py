
import schedule
import time
from db.classes import TaskRequest
from datetime import datetime, timezone
from sqlalchemy import update
from db.database import SessionLocal
from db.models import ScheduledTask

from tools import get_send_email
#get_send_email(to_email, subject, html_body, plain_body):
def execute_task(task):


    if not task.email:
        print("Email not found in the task ")

    res=get_send_email(task.email,task.task_name,task.task_description,task.task_description)

    if res:
        print("Email sent successfully")
    else:
        print("Failed to send email")
        


    


def check_database():

    db = SessionLocal()

    try:
        query = (
            update(ScheduledTask)
            .where(
                ScheduledTask.status == "pending",
                ScheduledTask.run_at <= datetime.now(timezone.utc)
            )
            .values(status="running")
            .returning(
                ScheduledTask.id,
                ScheduledTask.task_name,
                ScheduledTask.email,
                ScheduledTask.task_description
            )
        )

        tasks = db.execute(query).all()
        db.commit()

        for task in tasks:

            try:
                execute_task(
                    task
                )

                db.execute(
                    update(ScheduledTask)
                    .where(ScheduledTask.id == task.id)
                    .values(status="completed")
                )

            except Exception as e:

                print("Task failed:", e)

                db.execute(
                    update(ScheduledTask)
                    .where(ScheduledTask.id == task.id)
                    .values(status="failed")
                )

            db.commit()

    finally:
        db.close()


schedule.every(1).seconds.do(check_database)


while True:
    schedule.run_pending()
    time.sleep(1)