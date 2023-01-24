from django.urls import include, path, reverse_lazy
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static

from . import views, sitemaps
sitemaps = {
    'static': sitemaps.StaticViewSitemap,
}

urlpatterns = [
    # Remove Django admin login for security reason
    path('admin/', admin.site.urls),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps},
         name='django.contrib.sitemaps.views.sitemap'),

    path('', views.HomePage.as_view(), name='home'),
    path('programs/', views.ProgramsPage.as_view(), name='programs'),
    path('resources/', views.ResourcesPage.as_view(), name='resources'),
    path('registration/', views.RegistrationPage.as_view(), name='registration'),
    path('loghours/', views.LogHoursPage.as_view(), name='loghours'),
    path('about/', views.AboutPage.as_view(), name='about'),
    path('pairing/', views.PairingPage.as_view(), name='pairing'),
    path('report/', views.ReportPage.as_view(), name='report'),


    path('accounts/', include('allauth.urls')),
    path('accounts/profile/', include('profiles.urls', namespace='profiles')),
]

# User-uploaded files like profile pics need to be served in development
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Include django debug toolbar if DEBUG is on
if settings.DEBUG:
    import debug_toolbar
    urlpatterns += [
        path('__debug__/', include(debug_toolbar.urls)),
    ]
