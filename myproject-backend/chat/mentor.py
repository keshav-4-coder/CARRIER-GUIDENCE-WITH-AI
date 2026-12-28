"""Talks to Gemini or Claude. Nothing else in the project knows how the AI is called."""

import json
import logging

from django.conf import settings
from pydantic import BaseModel, Field, ValidationError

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


def ready():
    return bool(settings.GEMINI_API_KEY or settings.ANTHROPIC_API_KEY)


def ask(history, student_name=''):
    """Send the conversation so far and return a Reply.

    history is a list of {'role', 'content'} that ends with the student's newest message.
    Gemini answers when it has a key, because its free plan is enough for a demo. Otherwise Claude does.
    """
    if not ready():
        raise MentorError('The AI mentor is not set up yet. The site owner needs to add an API key.', 503)

    recent = history[-HISTORY_LIMIT:]
    while recent and recent[0]['role'] != 'user':
        recent = recent[1:]
    about = f"The student's first name is {student_name}." if student_name else ''
    return (_ask_gemini if settings.GEMINI_API_KEY else _ask_claude)(recent, about)


BUSY = 'The mentor is busy right now. Try again in a minute.'
BAD_KEY = 'The AI mentor is not set up correctly. The site owner needs to check its key.'
REFUSED = 'The mentor can’t help with that. Try asking about careers, study or skills.'
NO_ANSWER = 'The mentor could not answer. Try sending that again.'
CUT_OFF = 'The mentor could not finish that answer. Try asking a shorter question.'


# Each library is loaded on first use. They are large, and a free server takes many seconds to read them.

def _ask_gemini(messages, about):
    import httpx2
    from google import genai
    from google.genai import errors, types

    client = genai.Client(
        api_key=settings.GEMINI_API_KEY,
        http_options=types.HttpOptions(timeout=60_000, retry_options=types.HttpRetryOptions(attempts=2)),
    )
    contents = [
        types.Content(role='user' if m['role'] == 'user' else 'model', parts=[types.Part.from_text(text=m['content'])])
        for m in messages
    ]
    config = types.GenerateContentConfig(
        system_instruction=f'{SYSTEM}\n\n{about}', max_output_tokens=6000,
        response_mime_type='application/json', response_schema=Reply,
    )
    for model in settings.GEMINI_MODELS:
        try:
            response = client.models.generate_content(model=model, contents=contents, config=config)
            break
        except errors.ClientError as error:
            if error.code == 429:  # The free plan counts each model separately, so try the next one
                continue
            logger.error('Gemini refused the request: %s', error)
            raise MentorError(BAD_KEY, 503) from error
        except errors.ServerError as error:  # Often one model is overloaded while another is free
            logger.error('%s is unavailable: %s', model, error)
        except (errors.APIError, httpx2.HTTPError) as error:
            logger.error('Gemini request failed: %s', error)
            raise MentorError(NO_ANSWER) from error
    else:
        raise MentorError(BUSY, 503)

    try:
        return Reply.model_validate_json(response.text or '')
    except ValidationError as error:
        blocked = response.prompt_feedback and response.prompt_feedback.block_reason
        logger.error('No usable reply from Gemini, blocked=%s', blocked)
        raise MentorError(*((REFUSED, 422) if blocked else (CUT_OFF,))) from error


def _ask_claude(messages, about):
    import anthropic

    system = [{'type': 'text', 'text': SYSTEM, 'cache_control': {'type': 'ephemeral'}}]
    if about:
        system.append({'type': 'text', 'text': about})
    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY, timeout=60, max_retries=2)
    try:
        response = client.messages.parse(
            model=settings.MENTOR_MODEL,
            max_tokens=6000,
            system=system,
            messages=messages,
            output_config={'effort': 'low'},
            output_format=Reply,
        )
    except anthropic.AuthenticationError as error:
        logger.error('Claude rejected the API key')
        raise MentorError(BAD_KEY, 503) from error
    except anthropic.RateLimitError as error:
        raise MentorError(BUSY, 503) from error
    except anthropic.APIError as error:
        logger.exception('Claude request failed')
        raise MentorError(NO_ANSWER) from error

    if response.stop_reason == 'refusal':
        raise MentorError(REFUSED, 422)
    if response.parsed_output is None:
        logger.error('No usable reply, stop_reason=%s', response.stop_reason)
        raise MentorError(CUT_OFF)
    return response.parsed_output
