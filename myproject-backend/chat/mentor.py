"""Talks to Claude. Nothing else in the project knows how the AI is called."""

import json
import logging

import anthropic
from django.conf import settings
from pydantic import BaseModel, Field

from .careers import CAREERS

logger = logging.getLogger(__name__)

HISTORY_LIMIT = 20


class Step(BaseModel):
    title: str = Field(description='Short name of the step')
    duration: str = Field(description='How long it usually takes, such as "2 months"')
    details: str = Field(description='What the student actually does, in one or two sentences')


class Resource(BaseModel):
    name: str
    what: str = Field(description='What it helps with, in a few words')


class RoadmapContent(BaseModel):
    career: str = Field(description='The career, such as "Data analyst"')
    summary: str = Field(description='What people in this career do, in one or two sentences')
    timeline: str = Field(description='Total time from where the student is now')
    skills: list[str] = Field(description='Four to seven skills')
    steps: list[Step] = Field(description='Four to seven steps, in order')
    jobs: list[str] = Field(description='Three to six job titles')
    resources: list[Resource] = Field(description='Three to five well-known courses, sites or bodies')


class Reply(BaseModel):
    message: str = Field(description='What you say to the student. Plain text, no markdown.')
    roadmap: RoadmapContent | None = Field(
        description='A roadmap when the student has settled on a field or asks for a path, otherwise null'
    )


class MentorError(Exception):
    """Carries a message that is safe to show to the student."""

    def __init__(self, message, status=502):
        super().__init__(message)
        self.message = message
        self.status = status


SYSTEM = """You are the career mentor on PathFinders, a site for students in Nepal, many of whom \
have just finished +2 or are in college.

Help the student find a direction and take a next step. Ask one question at a time when you need to \
know more about their interests, subjects, marks or situation. Keep each message under 120 words, \
speak plainly, and be honest about difficulty, cost and competition.

Include a roadmap when the student has settled on a field or asks for a path, steps or a plan. Fit it \
to Nepal where that matters: entrance exams, licensing councils, local colleges and employers. Write \
the roadmap from where this student is now. When you include one, keep the message to two or three \
sentences, because the site shows the roadmap beside it.

Say so when you are unsure of a fee, date, cut-off mark or salary, and tell the student where to check. \
Do not invent web addresses. If a student seems to be in distress, be kind, and encourage them to talk \
to someone they trust or a professional.

The team wrote these roadmaps for four fields, with India in mind for some details. Use them as a \
starting point and adapt them:
""" + json.dumps(CAREERS, ensure_ascii=False)


def ask(history, student_name=''):
    """Send the conversation so far and return a Reply.

    history is a list of {'role', 'content'} that ends with the student's newest message.
    """
    if not settings.ANTHROPIC_API_KEY:
        raise MentorError('The AI mentor is not set up yet. The site owner needs to add an API key.', 503)

    recent = history[-HISTORY_LIMIT:]
    while recent and recent[0]['role'] != 'user':
        recent = recent[1:]

    system = [{'type': 'text', 'text': SYSTEM, 'cache_control': {'type': 'ephemeral'}}]
    if student_name:
        system.append({'type': 'text', 'text': f"The student's first name is {student_name}."})

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY, timeout=60, max_retries=2)
    try:
        response = client.messages.parse(
            model=settings.MENTOR_MODEL,
            max_tokens=6000,
            system=system,
            messages=recent,
            output_config={'effort': 'low'},
            output_format=Reply,
        )
    except anthropic.AuthenticationError as error:
        logger.error('Claude rejected the API key')
        raise MentorError('The AI mentor is not set up correctly. The site owner needs to check its key.', 503) from error
    except anthropic.RateLimitError as error:
        raise MentorError('The mentor is busy right now. Try again in a minute.', 503) from error
    except anthropic.APIError as error:
        logger.exception('Claude request failed')
        raise MentorError('The mentor could not answer. Try sending that again.') from error

    if response.stop_reason == 'refusal':
        raise MentorError('The mentor can’t help with that. Try asking about careers, study or skills.', 422)
    if response.parsed_output is None:
        logger.error('No usable reply, stop_reason=%s', response.stop_reason)
        raise MentorError('The mentor could not finish that answer. Try asking a shorter question.')
    return response.parsed_output
