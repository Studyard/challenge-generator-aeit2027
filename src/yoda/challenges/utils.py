from pydantic import BaseModel, Field
from typing import List


class Challenge(BaseModel):
    """Set of challenges generated for the user."""

    challenge: str = Field(description="The full challenge generated for the user")
    objective: str = Field(
        description="The main objective/learning goal of the challenge"
    )
    deliverable: str = Field(
        description="The expected deliverable or output format from the challenge"
    )


class Challenges(BaseModel):
    """Collection of challenges generated for the user."""

    challenges: list[Challenge] = Field(
        description="A list of challenges generated for the user"
    )
