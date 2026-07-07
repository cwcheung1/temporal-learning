import asyncio
from dataclasses import dataclass
from datetime import timedelta
from typing import Literal, Optional

from temporalio import workflow

with workflow.unsafe.imports_passed_through():
    from activities import (
        ApplicantProfile,
        fetch_applicant_profile,
        fetch_credit_score,
        notify_manager,
        open_account,
        schedule_disbursement,
        send_rejection_email,
        send_welcome_email,
    )

Decision = Literal["approve", "reject", "escalate"]


@dataclass
class LoanApplicationInput:
    applicant_id: int
    loan_amount: float


@dataclass
class LoanStatus:
    profile: Optional[ApplicantProfile]
    credit_score: Optional[int]
    decision: Optional[str]


@workflow.defn
class LoanApplicationWorkflow:
    def __init__(self) -> None:
        self._profile: Optional[ApplicantProfile] = None
        self._credit_score: Optional[int] = None
        self._decision: Optional[Decision] = None

    @workflow.run
    async def run(self, input: LoanApplicationInput) -> str:
        # Two sequential API calls, one after the other.
        self._profile = await workflow.execute_activity(
            fetch_applicant_profile,
            input.applicant_id,
            start_to_close_timeout=timedelta(seconds=10),
        )
        credit_result = await workflow.execute_activity(
            fetch_credit_score,
            input.applicant_id,
            start_to_close_timeout=timedelta(seconds=10),
        )
        self._credit_score = credit_result.credit_score

        # Pause here until a human (a loan officer) sends a decision signal.
        # The workflow is durable while parked — killing the worker now and
        # restarting it later resumes exactly here.
        await workflow.wait_condition(lambda: self._decision is not None)

        if self._decision == "approve":
            # Fan out: run these three independently and wait for all of them.
            account, disbursement, email = await asyncio.gather(
                workflow.execute_activity(
                    open_account,
                    input.applicant_id,
                    start_to_close_timeout=timedelta(seconds=10),
                ),
                workflow.execute_activity(
                    schedule_disbursement,
                    args=[input.applicant_id, input.loan_amount],
                    start_to_close_timeout=timedelta(seconds=10),
                ),
                workflow.execute_activity(
                    send_welcome_email,
                    args=[input.applicant_id, self._profile.email],
                    start_to_close_timeout=timedelta(seconds=10),
                ),
            )
            return f"APPROVED: {account}, {disbursement}, {email}"

        elif self._decision == "reject":
            result = await workflow.execute_activity(
                send_rejection_email,
                args=[input.applicant_id, self._profile.email],
                start_to_close_timeout=timedelta(seconds=10),
            )
            return f"REJECTED: {result}"

        else:  # escalate
            result = await workflow.execute_activity(
                notify_manager,
                args=[input.applicant_id, self._credit_score],
                start_to_close_timeout=timedelta(seconds=10),
            )
            return f"ESCALATED: {result}"

    @workflow.signal
    async def submit_decision(self, decision: Decision) -> None:
        self._decision = decision

    @workflow.query
    def status(self) -> LoanStatus:
        return LoanStatus(
            profile=self._profile,
            credit_score=self._credit_score,
            decision=self._decision,
        )
