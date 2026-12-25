from apscheduler.schedulers.blocking import BlockingScheduler

def send_reminders():

    print("Sending daily reminders...")

scheduler = BlockingScheduler()

scheduler.add_job(
    send_reminders,
    "cron",
    hour=9,
    minute=0
)

scheduler.start()