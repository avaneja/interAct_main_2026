"""Sessions API. Each route calls the interview service and shapes the response."""

import logging
import uuid

from fastapi import APIRouter, BackgroundTasks, HTTPException, status
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.routes.deps import LLM, CurrentUser, DbSession
from app.models import InterviewSession
from app.models.enums import SessionState
from app.schemas import InterviewConfig, InterviewContext, QuestionView
from app.schemas.api import (
    AnswerResult,
    AnswerSubmit,
    ChatMessage,
    ChatReplyView,
    PlannedQuestion,
    PrepareMessage,
    PreparationMessageView,
    PreparationView,
    ReportView,
    SessionCreate,
    SessionView,
)
from app.services import interview as svc
from app.services import preparation
from app.models.enums import QuestionType as _QuestionType
from app.services.question_styles import coding_slots, competency_for, mix_plan

router = APIRouter(prefix="/api/v1/sessions", tags=["sessions"])
logger = logging.getLogger(__name__)


def _prepare_next(db: DbSession, session_id: uuid.UUID, llm: LLM, background: BackgroundTasks) -> None:
    """After the response, write the next planned question while the candidate answers.

    It runs with its own database session, since the request's is closed by then.
    """
    bind = db.get_bind()

    def run() -> None:
        try:
            with Session(bind) as own:
                svc.prepare_next_question(own, session_id, llm)
        except Exception:
            logger.exception("Preparing the next question failed; it will be written when needed.")

    background.add_task(run)


def _plan(session: InterviewSession) -> list[PlannedQuestion] | None:
    if not session.context_json or not session.config_json:
        return None
    try:
        context = InterviewContext.model_validate(session.context_json)
        config = InterviewConfig.model_validate(session.config_json)
    except ValidationError:
        return None
    coding = coding_slots(config.question_count, config.coding_questions)
    return [
        PlannedQuestion(
            sequence=sequence,
            question_type=_QuestionType.CODING if sequence in coding else question_type,
            competency=svc.CODING_COMPETENCY if sequence in coding else competency_for(
                context.topic, context.subtopics, sequence
            ),
        )
        for sequence, question_type in enumerate(mix_plan(config.question_type, config.question_count), start=1)
    ]


def _view(db: DbSession, session: InterviewSession) -> SessionView:
    asked, answered = svc.question_counts(db, session.id)
    return SessionView(
        id=session.id,
        input_model=session.input_model,
        state=session.state,
        context=session.context_json,
        config=session.config_json,
        questions_asked=asked,
        questions_answered=answered,
        plan=_plan(session),
        created_at=session.created_at,
        updated_at=session.updated_at,
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def create_session(body: SessionCreate, db: DbSession, user: CurrentUser) -> SessionView:
    return _view(db, svc.create_session(db, user, body.input_model))


@router.get("")
def list_sessions(db: DbSession, user: CurrentUser) -> list[SessionView]:
    """The user's interview history, newest first."""
    return [_view(db, session) for session in svc.list_sessions(db, user)]


@router.get("/{session_id}")
def get_session(session_id: uuid.UUID, db: DbSession, user: CurrentUser) -> SessionView:
    return _view(db, svc.get_session(db, user, session_id))


def _preparation_view(prepared: preparation.Preparation) -> PreparationView:
    return PreparationView(
        messages=[
            PreparationMessageView(role=message.role.value, kind=message.kind, content=message.content)
            for message in prepared.messages
        ],
        context=prepared.context.model_dump(mode="json") if prepared.context else None,
        question=prepared.question,
        done=prepared.done,
        questions_asked=prepared.questions_asked,
        max_questions=preparation.MAX_QUESTIONS,
    )


@router.get("/{session_id}/prepare")
def get_preparation(session_id: uuid.UUID, db: DbSession, user: CurrentUser) -> PreparationView:
    """The clarification chat so far and the draft scope."""
    return _preparation_view(preparation.get_preparation(db, user, session_id))


@router.post("/{session_id}/prepare/message")
def prepare_message(
    session_id: uuid.UUID, body: PrepareMessage, db: DbSession, user: CurrentUser, llm: LLM
) -> PreparationView:
    """Model A clarification: the candidate's request or reply, then the planner's next
    question or a summary of the scope. Confirm the scope with PUT /context."""
    return _preparation_view(
        preparation.send_message(db, user, session_id, body.text, llm, skip=body.skip, enough=body.enough)
    )


@router.put("/{session_id}/context")
def set_context(
    session_id: uuid.UUID, body: InterviewContext, db: DbSession, user: CurrentUser, llm: LLM
) -> SessionView:
    """Save the context. Missing or vague subtopics are replaced by concrete ones the model suggests."""
    return _view(db, svc.set_context(db, user, session_id, body, llm))


@router.put("/{session_id}/config")
def set_config(
    session_id: uuid.UUID, body: InterviewConfig, db: DbSession, user: CurrentUser
) -> SessionView:
    return _view(db, svc.set_config(db, user, session_id, body))


@router.post("/{session_id}/confirm")
def confirm_plan(session_id: uuid.UUID, db: DbSession, user: CurrentUser) -> SessionView:
    return _view(db, svc.confirm_plan(db, user, session_id))


@router.post("/{session_id}/start")
def start(
    session_id: uuid.UUID, db: DbSession, user: CurrentUser, llm: LLM, background: BackgroundTasks
) -> QuestionView:
    question = QuestionView.model_validate(svc.start(db, user, session_id, llm))
    _prepare_next(db, session_id, llm, background)
    return question


@router.get("/{session_id}/current-question")
def current_question(session_id: uuid.UUID, db: DbSession, user: CurrentUser) -> QuestionView:
    question = svc.current_question(db, user, session_id)
    if question is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No question is waiting for an answer.")
    return QuestionView.model_validate(question)


@router.post("/{session_id}/answers")
def submit_answer(
    session_id: uuid.UUID, body: AnswerSubmit, db: DbSession, user: CurrentUser, llm: LLM, background: BackgroundTasks
) -> AnswerResult:
    result = _answer_result(
        svc.submit_answer(db, user, session_id, body.question_id, body.text, llm, delivery=body.delivery, code=body.code)
    )
    _prepare_next(db, session_id, llm, background)
    return result


def _answer_result(result: svc.SubmitResult) -> AnswerResult:
    return AnswerResult(
        state=result.session.state,
        next_question=QuestionView.model_validate(result.next_question) if result.next_question else None,
        completed=result.session.state is SessionState.COMPLETED,
        reaction=result.reaction,
    )


@router.post("/{session_id}/retry")
def retry(
    session_id: uuid.UUID, db: DbSession, user: CurrentUser, llm: LLM, background: BackgroundTasks
) -> AnswerResult:
    """After a model failure, finish the interrupted step: the interviewer's next step."""
    result = _answer_result(svc.retry(db, user, session_id, llm))
    _prepare_next(db, session_id, llm, background)
    return result


@router.post("/{session_id}/pause")
def pause(session_id: uuid.UUID, db: DbSession, user: CurrentUser) -> SessionView:
    return _view(db, svc.pause(db, user, session_id))


@router.post("/{session_id}/resume")
def resume(session_id: uuid.UUID, db: DbSession, user: CurrentUser) -> SessionView:
    return _view(db, svc.resume(db, user, session_id))


@router.post("/{session_id}/chat")
def chat(session_id: uuid.UUID, body: ChatMessage, db: DbSession, user: CurrentUser, llm: LLM) -> ChatReplyView:
    """Small talk that is not scored: the warm-up while running, or the candidate's questions in the wrap-up."""
    reply = svc.chat(db, user, session_id, body.stage, body.text, llm)
    return ChatReplyView(reply=reply.reply, done=reply.done)


@router.post("/{session_id}/finish")
def finish(session_id: uuid.UUID, db: DbSession, user: CurrentUser, llm: LLM) -> SessionView:
    """Score every answer and write the report: after the wrap-up, or early.
    Scoring can take a while with a local model."""
    return _view(db, svc.finish(db, user, session_id, llm))


@router.get("/{session_id}/report")
def get_report(session_id: uuid.UUID, db: DbSession, user: CurrentUser) -> ReportView:
    report = svc.get_report(db, user, session_id)
    return ReportView(session_id=report.session_id, generated_at=report.generated_at, summary=report.summary_json)
