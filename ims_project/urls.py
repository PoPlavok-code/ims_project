from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static   # ← для картинок

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('course.urls')),
]

# Раздача загруженных картинок в dev-режиме
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)