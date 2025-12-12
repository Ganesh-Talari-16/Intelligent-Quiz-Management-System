from django.core.management.base import BaseCommand
from quizzes.models import Category, SubCategory, QuestionBank, QuizTemplate
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = "Load sample categories, questions and templates"

    def handle(self, *args, **options):
        cat, _ = Category.objects.get_or_create(name="General Knowledge", description="GK")
        sub, _ = SubCategory.objects.get_or_create(category=cat, name="AI Basics", level=1)
        # sample questions
        q1, _ = QuestionBank.objects.get_or_create(
            subcategory=sub,
            text="What does AI stand for?",
            defaults={
                'options': [{"key":"A","text":"Automatic Interface"},{"key":"B","text":"Artificial Intelligence"},{"key":"C","text":"Augmented Input"},{"key":"D","text":"None of the above"}],
                'correct_option': "B",
                'difficulty': "L",
            }
        )
        q2, _ = QuestionBank.objects.get_or_create(
            subcategory=sub,
            text="Which algorithm is commonly used for classification?",
            defaults={
                'options': [{"key":"A","text":"K-means"},{"key":"B","text":"Decision Trees"},{"key":"C","text":"Apriori"},{"key":"D","text":"PageRank"}],
                'correct_option': "B",
                'difficulty': "M",
            }
        )
        t, _ = QuizTemplate.objects.get_or_create(title="AI Basics Quick Quiz", category=cat, subcategory=sub, total_questions=2, time_limit_seconds=120)
        print("Sample data loaded!")
