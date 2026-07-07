from dataclasses import dataclass

import httpx
from temporalio import activity


@dataclass
class ApplicantProfile:
    applicant_id: int
    name: str
    email: str
    city: str


@dataclass
class CreditCheckResult:
    applicant_id: int
    credit_score: int


@activity.defn
async def fetch_applicant_profile(applicant_id: int) -> ApplicantProfile:
    """Real HTTP call standing in for an internal customer-profile service."""
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"https://jsonplaceholder.typicode.com/users/{applicant_id}",
            timeout=10.0,
        )
        resp.raise_for_status()
        data = resp.json()
    return ApplicantProfile(
        applicant_id=applicant_id,
        name=data["name"],
        email=data["email"],
        city=data["address"]["city"],
    )


@activity.defn
async def fetch_credit_score(applicant_id: int) -> CreditCheckResult:
    """Real HTTP call standing in for a credit bureau lookup.

    random.org's integer generator has no API key requirement; `rnd` is seeded
    on applicant_id so the same applicant gets the same "score" every retry.
    """
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            "https://www.random.org/integers/",
            params={
                "num": 1,
                "min": 300,
                "max": 850,
                "col": 1,
                "base": 10,
                "format": "plain",
                "rnd": f"id.{applicant_id}",
            },
            timeout=10.0,
        )
        resp.raise_for_status()
        score = int(resp.text.strip())
    return CreditCheckResult(applicant_id=applicant_id, credit_score=score)


@activity.defn
async def open_account(applicant_id: int) -> str:
    activity.logger.info(f"Opening account for applicant {applicant_id}")
    return f"account-{applicant_id}-opened"


@activity.defn
async def schedule_disbursement(applicant_id: int, loan_amount: float) -> str:
    activity.logger.info(
        f"Scheduling disbursement of {loan_amount} for applicant {applicant_id}"
    )
    return f"disbursement-{applicant_id}-scheduled"


@activity.defn
async def send_welcome_email(applicant_id: int, email: str) -> str:
    activity.logger.info(f"Sending welcome email to {email}")
    return f"welcome-email-sent-to-{email}"


@activity.defn
async def send_rejection_email(applicant_id: int, email: str) -> str:
    activity.logger.info(f"Sending rejection email to {email}")
    return f"rejection-email-sent-to-{email}"


@activity.defn
async def notify_manager(applicant_id: int, credit_score: int) -> str:
    activity.logger.info(
        f"Escalating applicant {applicant_id} (score={credit_score}) to manager"
    )
    return f"manager-notified-for-{applicant_id}"
