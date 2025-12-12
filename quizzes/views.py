from django.shortcuts import render, get_object_or_404, redirect
from .models import Category, QuizTemplate, QuestionBank, QuizAttempt, AttemptItem
from django.contrib.auth.decorators import login_required
from django.utils import timezone
import random
from django.http import JsonResponse

def home(request):
    categories = Category.objects.all()[:6]
    return render(request, 'quizzes/home.html', {'categories': categories})

@login_required
def dashboard(request):
    # sample stats for the user
    attempts = QuizAttempt.objects.filter(user=request.user).order_by('-created_at')[:10]
    return render(request, 'quizzes/dashboard.html', {'attempts': attempts})

def quiz_list(request):
    templates = QuizTemplate.objects.all()
    return render(request, 'quizzes/quiz_list.html', {'templates': templates})

@login_required
def take_quiz(request, template_id):
    template = get_object_or_404(QuizTemplate, pk=template_id)
    # simple selection: pick random questions from QuestionBank matching the template.category/subcategory
    qs = QuestionBank.objects.filter(subcategory=template.subcategory)[:]
    qs = list(qs)
    random.shuffle(qs)
    selected = qs[:template.total_questions]
    # create attempt
    attempt = QuizAttempt.objects.create(
        user=request.user,
        category=template.category,
        subcategory=template.subcategory,
        template=template,
        difficulty='M',
        time_limit_seconds=template.time_limit_seconds,
        total_questions=len(selected),
        started_at=timezone.now(),
    )
    # save questions snapshot & create AttemptItem rows
    q_snapshot = []
    for i, q in enumerate(selected, start=1):
        item = AttemptItem.objects.create(
            attempt=attempt,
            question=q,
            pos=i,
            q_text=q.text,
            q_options=q.options,
            correct_option=q.correct_option
        )
        q_snapshot.append({'pos': i, 'question_id': q.id})
    attempt.questions = q_snapshot
    attempt.save()
    return render(request, 'quizzes/quiz_detail.html', {'attempt': attempt, 'items': attempt.items.all()})

@login_required
def submit_quiz(request, attempt_id):
    attempt = get_object_or_404(QuizAttempt, pk=attempt_id, user=request.user)
    if request.method == 'POST':
        payload = request.POST
        correct = 0
        total = attempt.total_questions
        for item in attempt.items.all():
            sel = payload.get(f'answer_{item.pos}', '')
            item.selected_option = sel
            if sel == item.correct_option:
                item.is_correct = True
                correct += 1
            else:
                item.is_correct = False
            item.save()
        attempt.correct_count = correct
        attempt.incorrect_count = total - correct
        attempt.score = (correct / total) * 100 if total else 0
        attempt.status = 1
        attempt.completed_at = timezone.now()
        attempt.time_taken_seconds = int((attempt.completed_at - attempt.started_at).total_seconds()) if attempt.started_at else 0
        attempt.save()
        return redirect('quizzes:result', attempt_id=attempt.id)
    else:
        return redirect('quizzes:take', template_id=attempt.template.id)

@login_required
def result(request, attempt_id):
    attempt = get_object_or_404(QuizAttempt, pk=attempt_id, user=request.user)
    return render(request, 'quizzes/result.html', {'attempt': attempt})
