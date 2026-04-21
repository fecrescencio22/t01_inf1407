from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import ShortenedURL


class ModeloTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass123')

    def test_criar_shortened_url(self):
        url = ShortenedURL.objects.create(
            original_url='https://www.example.com',
            short_code='abc123',
            owner=self.user,
        )
        self.assertEqual(url.short_code, 'abc123')
        self.assertEqual(url.original_url, 'https://www.example.com')
        self.assertEqual(url.access_count, 0)
        self.assertEqual(url.owner, self.user)

    def test_short_code_unico(self):
        ShortenedURL.objects.create(
            original_url='https://www.example.com',
            short_code='abc123',
            owner=self.user,
        )
        with self.assertRaises(Exception):
            ShortenedURL.objects.create(
                original_url='https://www.other.com',
                short_code='abc123',
                owner=self.user,
            )


class RedirectTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.url = ShortenedURL.objects.create(
            original_url='https://www.example.com',
            short_code='test01',
            owner=self.user,
        )

    def test_redirecionamento(self):
        response = self.client.get(reverse('redirect_url', args=['test01']))
        self.assertRedirects(response, 'https://www.example.com', fetch_redirect_response=False)

    def test_incrementa_contador(self):
        self.client.get(reverse('redirect_url', args=['test01']))
        self.url.refresh_from_db()
        self.assertEqual(self.url.access_count, 1)

    def test_codigo_inexistente_retorna_404(self):
        response = self.client.get(reverse('redirect_url', args=['naoexiste']))
        self.assertEqual(response.status_code, 404)


class PermissoesTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')

    def test_dashboard_requer_login(self):
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, '/accounts/login/?next=/dashboard/')

    def test_criar_url_requer_login(self):
        response = self.client.get(reverse('url_create'))
        self.assertRedirects(response, '/accounts/login/?next=/url/create/')


class CRUDTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.login(username='testuser', password='testpass123')

    def test_criar_url_via_view(self):
        response = self.client.post(reverse('url_create'), {
            'original_url': 'https://www.django.com',
            'short_code': 'django',
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(ShortenedURL.objects.filter(short_code='django').exists())

    def test_criar_url_sem_codigo_gera_automatico(self):
        response = self.client.post(reverse('url_create'), {
            'original_url': 'https://www.python.org',
            'short_code': '',
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.assertEqual(ShortenedURL.objects.filter(owner=self.user).count(), 1)

    def test_editar_url(self):
        url = ShortenedURL.objects.create(
            original_url='https://old.com',
            short_code='oldcod',
            owner=self.user,
        )
        response = self.client.post(reverse('url_edit', args=[url.pk]), {
            'original_url': 'https://new.com',
        })
        self.assertRedirects(response, reverse('dashboard'))
        url.refresh_from_db()
        self.assertEqual(url.original_url, 'https://new.com')

    def test_deletar_url(self):
        url = ShortenedURL.objects.create(
            original_url='https://todelete.com',
            short_code='deltst',
            owner=self.user,
        )
        response = self.client.post(reverse('url_delete', args=[url.pk]))
        self.assertRedirects(response, reverse('dashboard'))
        self.assertFalse(ShortenedURL.objects.filter(pk=url.pk).exists())


class IsolamentoTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user_a = User.objects.create_user(username='userA', password='passA123')
        self.user_b = User.objects.create_user(username='userB', password='passB123')
        self.url_b = ShortenedURL.objects.create(
            original_url='https://userb.com',
            short_code='usebrr',
            owner=self.user_b,
        )

    def test_usuario_a_nao_edita_url_de_b(self):
        self.client.login(username='userA', password='passA123')
        response = self.client.post(reverse('url_edit', args=[self.url_b.pk]), {
            'original_url': 'https://hacked.com',
        })
        self.assertEqual(response.status_code, 403)
        self.url_b.refresh_from_db()
        self.assertEqual(self.url_b.original_url, 'https://userb.com')

    def test_usuario_a_nao_deleta_url_de_b(self):
        self.client.login(username='userA', password='passA123')
        response = self.client.post(reverse('url_delete', args=[self.url_b.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(ShortenedURL.objects.filter(pk=self.url_b.pk).exists())


class AdminTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(username='admin', password='adminpass', is_staff=True)
        self.user = User.objects.create_user(username='comum', password='comumpass')
        self.url = ShortenedURL.objects.create(
            original_url='https://qualquer.com',
            short_code='qualqr',
            owner=self.user,
        )

    def test_admin_ve_painel(self):
        self.client.login(username='admin', password='adminpass')
        response = self.client.get(reverse('admin_panel'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'qualqr')

    def test_admin_deleta_qualquer_url(self):
        self.client.login(username='admin', password='adminpass')
        response = self.client.post(reverse('admin_url_delete', args=[self.url.pk]))
        self.assertRedirects(response, reverse('admin_panel'))
        self.assertFalse(ShortenedURL.objects.filter(pk=self.url.pk).exists())

    def test_usuario_comum_nao_acessa_painel_admin(self):
        self.client.login(username='comum', password='comumpass')
        response = self.client.get(reverse('admin_panel'))
        self.assertEqual(response.status_code, 403)
