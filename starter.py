import argparse
import asyncio

from temporalio.client import Client

from workflows import LoanApplicationInput, LoanApplicationWorkflow

TASK_QUEUE = "loan-application-task-queue"


async def main(applicant_id: int, loan_amount: float) -> None:
    client = await Client.connect("localhost:7233")
    workflow_id = f"loan-application-{applicant_id}"
    handle = await client.start_workflow(
        LoanApplicationWorkflow.run,
        LoanApplicationInput(applicant_id=applicant_id, loan_amount=loan_amount),
        id=workflow_id,
        task_queue=TASK_QUEUE,
    )
    print(f"Started workflow: {handle.id} (run_id={handle.result_run_id})")
    print(f"Watch it in the UI, then run: uv run python decide.py {workflow_id}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--applicant-id", type=int, default=1)
    parser.add_argument("--loan-amount", type=float, default=15000.0)
    args = parser.parse_args()
    asyncio.run(main(args.applicant_id, args.loan_amount))
