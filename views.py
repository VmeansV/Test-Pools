from django.http import JsonResponse
from django.shortcuts import get_object_or_404

from .models import Poll, PollSession, Question, UserAnswer


def next_question(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id)
    session, _ = PollSession.objects.get_or_create(user=request.user, poll=poll)
    answered_ids = UserAnswer.objects.filter(session=session).values_list(
        "question_id", flat=True
    )

    question = (
        Question.objects.filter(poll=poll)
        .exclude(id__in=answered_ids)
        .order_by("order")
        .first()
    )

    if question is None:
        return JsonResponse({"completed": True, "question": None})

    options = list(question.options.order_by("order").values("id", "text"))

    return JsonResponse(
        {
            "completed": False,
            "question": {"id": question.id, "text": question.text, "options": options},
        }
    )
