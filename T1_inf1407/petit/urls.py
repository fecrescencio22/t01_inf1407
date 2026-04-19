from django.contrib import admin
from django.urls import path, include
from shortener import views as shortener_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('', shortener_views.home, name='home'),
    path('dashboard/', shortener_views.dashboard, name='dashboard'),
    path('url/create/', shortener_views.url_create, name='url_create'),
    path('url/<int:pk>/edit/', shortener_views.url_edit, name='url_edit'),
    path('url/<int:pk>/delete/', shortener_views.url_delete, name='url_delete'),
    path('url/<int:pk>/', shortener_views.url_detail, name='url_detail'),
    path('admin-panel/', shortener_views.admin_panel, name='admin_panel'),
    path('admin-panel/<int:pk>/delete/', shortener_views.admin_url_delete, name='admin_url_delete'),
    path('<str:short_code>/', shortener_views.redirect_url, name='redirect_url'),
]
