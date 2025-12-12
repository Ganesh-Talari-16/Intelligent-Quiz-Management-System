from django.contrib import admin
from .models import Category, SubCategory, QuestionBank, QuizTemplate, QuizAttempt, AttemptItem, UserStats, AIGenerationLog, Recommendation

admin.site.register(Category)
admin.site.register(SubCategory)
admin.site.register(QuestionBank)
admin.site.register(QuizTemplate)
admin.site.register(QuizAttempt)
admin.site.register(AttemptItem)
admin.site.register(UserStats)
admin.site.register(AIGenerationLog)
admin.site.register(Recommendation)
