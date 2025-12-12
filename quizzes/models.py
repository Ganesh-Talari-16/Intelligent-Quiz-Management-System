from django.db import models
from django.contrib.auth import get_user_model
import uuid
from django.utils import timezone
from django.db.models import JSONField


User = get_user_model()

class Category(models.Model):
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self): return self.name

class SubCategory(models.Model):
    category = models.ForeignKey(Category, related_name='subcategories', on_delete=models.CASCADE)
    name = models.CharField(max_length=150)
    level = models.IntegerField(default=1)
    parent_subcat = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL)
    is_leaf = models.BooleanField(default=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self): return self.name

class QuestionBank(models.Model):
    subcategory = models.ForeignKey(SubCategory, related_name='questions', on_delete=models.CASCADE)
    text = models.TextField()
    # options as list of dicts: [{"key":"A","text":"..."}]
    options = JSONField(default=list)
    correct_option = models.CharField(max_length=32)
    difficulty = models.CharField(max_length=1, choices=[('L','Low'),('M','Medium'),('H','High')], default='M')
    is_ai_generated = models.BooleanField(default=False)
    ai_meta = JSONField(null=True, blank=True)
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self): return f"Q#{self.pk} {self.text[:60]}"

class QuizTemplate(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    subcategory = models.ForeignKey(SubCategory, on_delete=models.SET_NULL, null=True, blank=True)
    total_questions = models.IntegerField(default=10)
    time_limit_seconds = models.IntegerField(default=600)
    ratio_easy = models.IntegerField(default=50)
    ratio_medium = models.IntegerField(default=30)
    ratio_hard = models.IntegerField(default=20)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self): return self.title

class QuizAttempt(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, null=True, blank=True, on_delete=models.SET_NULL)
    subcategory = models.ForeignKey(SubCategory, null=True, blank=True, on_delete=models.SET_NULL)
    template = models.ForeignKey(QuizTemplate, null=True, blank=True, on_delete=models.SET_NULL)
    difficulty = models.CharField(max_length=1, choices=[('L','Low'),('M','Medium'),('H','High')], default='M')
    time_limit_seconds = models.IntegerField(null=True, blank=True)
    questions = JSONField(default=list)  # snapshot of questions for the attempt
    ai_meta = JSONField(null=True, blank=True)
    status = models.SmallIntegerField(default=0)  # 0=started,1=completed
    total_questions = models.SmallIntegerField(default=0)
    correct_count = models.SmallIntegerField(default=0)
    incorrect_count = models.SmallIntegerField(default=0)
    score = models.FloatField(default=0.0)
    time_taken_seconds = models.IntegerField(default=0)
    retake_of = models.UUIDField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self): return f"Attempt {self.id} by {self.user}"

class AttemptItem(models.Model):
    attempt = models.ForeignKey(QuizAttempt, related_name='items', on_delete=models.CASCADE)
    question = models.ForeignKey(QuestionBank, null=True, on_delete=models.SET_NULL)
    pos = models.SmallIntegerField()
    q_text = models.TextField()
    q_options = JSONField(default=list)
    selected_option = models.CharField(max_length=32, blank=True, null=True)
    correct_option = models.CharField(max_length=32, blank=True, null=True)
    is_correct = models.BooleanField(null=True)
    marks = models.FloatField(default=0.0)
    time_spent_seconds = models.IntegerField(default=0)
    explanation = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class UserStats(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    total_quizzes = models.IntegerField(default=0)
    avg_score = models.FloatField(default=0.0)
    best_score = models.FloatField(default=0.0)
    last_quiz_at = models.DateTimeField(null=True, blank=True)
    current_streak = models.IntegerField(default=0)
    longest_streak = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class Recommendation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    attempt = models.ForeignKey(QuizAttempt, null=True, blank=True, on_delete=models.SET_NULL)
    rec_type = models.CharField(max_length=50)
    rec_payload = JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    delivered = models.BooleanField(default=False)

class AIGenerationLog(models.Model):
    attempt = models.ForeignKey(QuizAttempt, null=True, blank=True, on_delete=models.SET_NULL)
    prompt = models.TextField()
    prompt_hash = models.CharField(max_length=255, null=True, blank=True)
    model = models.CharField(max_length=100, default="gpt")
    tokens_used = models.IntegerField(default=0)
    response_summary = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=50, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
