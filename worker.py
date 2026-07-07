import asyncio

from temporalio.client import Client
from temporalio.worker import Worker

import activities
from workflows import LoanApplicationWorkflow

TASK_QUEUE = "loan-application-task-queue"


async def main() -> None:
    client = await Client.connect("localhost:7233")
    worker = Worker(
        client,
        task_queue=TASK_QUEUE,
        workflows=[LoanApplicationWorkflow],
        activities=[
            activities.fetch_applicant_profile,
            activities.fetch_credit_score,
            activities.open_account,
            activities.schedule_disbursement,
            activities.send_welcome_email,
            activities.send_rejection_email,
            activities.notify_manager,
        ],
    )
    print(f"Worker started, polling task queue '{TASK_QUEUE}'... (Ctrl+C to stop)")
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
