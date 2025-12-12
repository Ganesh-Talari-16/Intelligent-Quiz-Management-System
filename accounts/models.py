from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import JSONField


class CustomUser(AbstractUser):
    avatar_path = models.CharField(max_length=1024, blank=True, null=True)
    preferred_categories = JSONField(default=list, blank=True)
    preferred_difficulty = models.CharField(max_length=1, blank=True, null=True)
    current_streak = models.IntegerField(default=0)
    last_quiz_date = models.DateField(null=True, blank=True)
