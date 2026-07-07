import argparse
import asyncio

from temporalio.client import Client

from workflows import LoanApplicationWorkflow


async def main(workflow_id: str, decision: str | None) -> None:
    client = await Client.connect("localhost:7233")
    handle = client.get_workflow_handle(workflow_id)

    status = await handle.query(LoanApplicationWorkflow.status)
    print("Current status:")
    print(f"  profile:      {status.profile}")
    print(f"  credit_score: {status.credit_score}")
    print(f"  decision:     {status.decision}")

    if decision is None:
        decision = input("\nEnter decision [approve/reject/escalate]: ").strip().lower()
    if decision not in ("approve", "reject", "escalate"):
        raise SystemExit(f"invalid decision: {decision!r}")

    await handle.signal(LoanApplicationWorkflow.submit_decision, decision)
    print(f"Signaled '{decision}'. Waiting for workflow to finish...")

    result = await handle.result()
    print(f"\nWorkflow result: {result}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("workflow_id")
    parser.add_argument(
        "decision", nargs="?", choices=["approve", "reject", "escalate"], default=None
    )
    args = parser.parse_args()
    asyncio.run(main(args.workflow_id, args.decision))
