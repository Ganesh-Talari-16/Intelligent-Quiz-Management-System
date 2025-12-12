from django.contrib import admin
from django.urls import path, include
from quizzes import views as quiz_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', quiz_views.home, name='home'),
    path('accounts/', include('accounts.urls')),
    path('quizzes/', include(('quizzes.urls','quizzes'), namespace='quizzes')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
