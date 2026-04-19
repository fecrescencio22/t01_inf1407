from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseRedirect, HttpResponseForbidden
from django.db.models import F, Sum
from .models import ShortenedURL, gerar_short_code
from .forms import ShortenedURLForm, EditURLForm


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'home.html')


def redirect_url(request, short_code):
    url = get_object_or_404(ShortenedURL, short_code=short_code)
    ShortenedURL.objects.filter(pk=url.pk).update(access_count=F('access_count') + 1)
    return HttpResponseRedirect(url.original_url)


@login_required
def dashboard(request):
    urls = ShortenedURL.objects.filter(owner=request.user)
    return render(request, 'shortener/dashboard.html', {'urls': urls})


@login_required
def url_create(request):
    if request.method == 'POST':
        form = ShortenedURLForm(request.POST)
        if form.is_valid():
            url = form.save(commit=False)
            url.owner = request.user
            if not url.short_code:
                # Gera código único
                while True:
                    code = gerar_short_code()
                    if not ShortenedURL.objects.filter(short_code=code).exists():
                        url.short_code = code
                        break
            url.save()
            messages.success(request, f'Link criado com sucesso! Código: {url.short_code}')
            return redirect('dashboard')
    else:
        form = ShortenedURLForm()
    return render(request, 'shortener/url_create.html', {'form': form})


@login_required
def url_edit(request, pk):
    url = get_object_or_404(ShortenedURL, pk=pk)
    if url.owner != request.user and not request.user.is_staff:
        return HttpResponseForbidden()
    if request.method == 'POST':
        form = EditURLForm(request.POST, instance=url)
        if form.is_valid():
            form.save()
            messages.success(request, 'Link atualizado com sucesso!')
            return redirect('dashboard')
    else:
        form = EditURLForm(instance=url)
    return render(request, 'shortener/url_edit.html', {'form': form, 'url': url})


@login_required
def url_delete(request, pk):
    url = get_object_or_404(ShortenedURL, pk=pk)
    if url.owner != request.user and not request.user.is_staff:
        return HttpResponseForbidden()
    if request.method == 'POST':
        url.delete()
        messages.success(request, 'Link excluído com sucesso!')
        return redirect('dashboard')
    return render(request, 'shortener/url_confirm_delete.html', {'url': url})


@login_required
def url_detail(request, pk):
    url = get_object_or_404(ShortenedURL, pk=pk)
    if url.owner != request.user and not request.user.is_staff:
        return HttpResponseForbidden()
    return render(request, 'shortener/url_detail.html', {'url': url})


@login_required
def admin_panel(request):
    if not request.user.is_staff:
        return HttpResponseForbidden()
    urls = ShortenedURL.objects.all().select_related('owner')
    total_acessos = urls.aggregate(total=Sum('access_count'))['total'] or 0
    return render(request, 'shortener/admin_panel.html', {
        'urls': urls,
        'total_acessos': total_acessos,
    })


@login_required
def admin_url_delete(request, pk):
    if not request.user.is_staff:
        return HttpResponseForbidden()
    url = get_object_or_404(ShortenedURL, pk=pk)
    if request.method == 'POST':
        url.delete()
        messages.success(request, f'Link "{url.short_code}" excluído pelo administrador.')
        return redirect('admin_panel')
    return render(request, 'shortener/url_confirm_delete.html', {'url': url, 'admin_delete': True})
