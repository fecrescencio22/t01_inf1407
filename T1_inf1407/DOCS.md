# Petit URL — Documentação

## Escopo

Petit URL é um encurtador de links desenvolvido em Python + Django, sem JavaScript.
Usuários autenticados criam links curtos, acompanham estatísticas de acesso e gerenciam seus links. Administradores têm visão global de todos os links do sistema.

---

## Integrantes

| Nome | Matrícula |
|------|-----------|
| Fernando Moraes Crescêncio | — |

---

## Stack

| Camada | Tecnologia |
|--------|------------|
| Backend | Python 3.12 / Django 5.x |
| Frontend | Django Templates + HTML + CSS puro |
| Banco de dados | SQLite |
| Servidor de produção | Gunicorn |
| Container | Docker |

---

## Instalação e execução local

### Pré-requisitos

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) (gerenciador de pacotes)

### Passos

```bash
# Clone o repositório
git clone <url-do-repositorio>
cd T1_inf1407

# Instale as dependências
uv sync

# Aplique as migrações
uv run python manage.py migrate

# (Opcional) Crie um superusuário
uv run python manage.py createsuperuser

# Inicie o servidor
uv run python manage.py runserver
```

Acesse em: `http://127.0.0.1:8000`

---

## Execução com Docker

```bash
docker-compose up --build
```

Acesse em: `http://localhost:8000`

---

## Testes

```bash
uv run python manage.py test
```

16 testes cobrindo: modelo, redirecionamento, permissões, CRUD, isolamento entre usuários e painel administrativo.

---

## Manual do usuário

### Visitante (não autenticado)

| Ação | Como fazer |
|------|------------|
| Ver a página inicial | Acesse `/` |
| Criar uma conta | Clique em **Cadastrar** na navbar, preencha usuário, e-mail e senha |
| Entrar | Clique em **Entrar** na navbar, informe usuário e senha |
| Usar um link curto | Acesse diretamente `/<código>/` no navegador — será redirecionado automaticamente |

---

### Usuário autenticado

#### Dashboard

Após o login, o usuário é direcionado para o **Dashboard** (`/dashboard/`), onde visualiza todos os seus links em uma tabela com código, URL original, número de acessos e data de criação.

#### Criar um link curto

1. Clique em **+ Novo Link** no Dashboard ou acesse `/url/create/`
2. Preencha a **URL Original** (obrigatório)
3. Opcionalmente, informe um **Código Personalizado** (apenas letras e números, deve ser único)
4. Se o código for deixado em branco, um código de 6 caracteres é gerado automaticamente
5. Clique em **Criar Link**

#### Editar um link

1. No Dashboard, clique em **Editar** ao lado do link desejado
2. Altere a **URL Original** (o código curto não pode ser alterado)
3. Clique em **Salvar alterações**

#### Excluir um link

1. No Dashboard, clique em **Excluir** ao lado do link
2. Confirme a exclusão na tela seguinte clicando em **Sim, excluir**

#### Ver estatísticas de um link

Clique em **Ver** no Dashboard para acessar a página de detalhes, que exibe:
- Link curto completo (clicável)
- URL original
- Total de acessos
- Data de criação e última edição
- Proprietário

---

### Administrador (`is_staff=True`)

Além de tudo que o usuário comum pode fazer, o administrador tem acesso ao **Painel Admin** (`/admin-panel/`) via link na navbar.

| Funcionalidade | Descrição |
|----------------|-----------|
| Ver todos os links | Tabela com links de todos os usuários, incluindo proprietário |
| Ver totais globais | Total de links e soma de todos os acessos no sistema |
| Excluir qualquer link | Botão **Excluir** disponível para qualquer link na tabela |

Para criar um administrador via terminal:

```bash
uv run python manage.py createsuperuser
```

Ou promover um usuário existente pelo Django Admin em `/admin/`.

---

## Estrutura de rotas

### Rotas públicas

| Rota | Descrição |
|------|-----------|
| `/` | Página inicial |
| `/accounts/login/` | Login |
| `/accounts/register/` | Cadastro |
| `/accounts/logout/` | Logout (POST) |
| `/<short_code>/` | Redirecionamento para URL original |

### Rotas autenticadas

| Rota | Descrição |
|------|-----------|
| `/dashboard/` | Lista de links do usuário logado |
| `/url/create/` | Criar novo link |
| `/url/<id>/edit/` | Editar URL de destino |
| `/url/<id>/delete/` | Excluir link (com confirmação) |
| `/url/<id>/` | Detalhes e estatísticas do link |
| `/accounts/profile/` | Perfil do usuário |

### Rotas de administrador

| Rota | Descrição |
|------|-----------|
| `/admin-panel/` | Painel com todos os links e stats globais |
| `/admin-panel/<id>/delete/` | Excluir qualquer link |

---

## Modelo de dados

### `ShortenedURL`

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `id` | AutoField (PK) | Chave primária |
| `original_url` | URLField (max 2048) | URL de destino |
| `short_code` | CharField (max 20, unique) | Código curto |
| `owner` | ForeignKey(User) | Usuário dono do link |
| `created_at` | DateTimeField (auto) | Data de criação |
| `updated_at` | DateTimeField (auto) | Data da última edição |
| `access_count` | PositiveIntegerField | Contador de acessos (atômico) |

O `short_code` é gerado com `secrets.token_urlsafe(4)[:6]` quando não informado pelo usuário.
O incremento de `access_count` usa `F('access_count') + 1` para garantir atomicidade.

---

## Perfis de acesso

| Perfil | Identificação | Permissões |
|--------|---------------|------------|
| Visitante | Não autenticado | Página inicial, login, cadastro, redirecionamento |
| Usuário comum | `is_staff=False` | CRUD dos próprios links, ver próprias estatísticas |
| Administrador | `is_staff=True` | Tudo do comum + ver/deletar links de qualquer usuário + stats globais |

---

## O que funciona

- Cadastro e login de usuários
- Criação de links curtos com código automático ou personalizado
- Validação de unicidade e formato do código personalizado
- Redirecionamento com contagem atômica de acessos
- Edição da URL de destino (código imutável)
- Exclusão de links com tela de confirmação
- Página de detalhes com estatísticas por link
- Painel administrativo com visão global e totais
- Proteção de rotas (`@login_required`) e verificação de ownership (403 em violações)
- Mensagens de feedback (sucesso/erro) em todas as ações
- Layout responsivo com CSS puro, sem JavaScript
- 16 testes automatizados passando

## O que não funciona / limitações

- Não há paginação no Dashboard nem no Painel Admin (todos os links são listados de uma vez)
- Não é possível ver o histórico de acessos por data (apenas o total acumulado)
- Não há recuperação de senha por e-mail
- O servidor de desenvolvimento Django não é adequado para produção — usar Gunicorn ou configurar `DEBUG=False` e variáveis de ambiente para deploy real
- A secret key está exposta no `settings.py` — para produção, mover para variável de ambiente
