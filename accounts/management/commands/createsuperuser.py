import django.contrib.auth.management.commands.createsuperuser as _module
from django.contrib.auth.management.commands import createsuperuser


class Command(createsuperuser.Command):
    def handle(self, *args, **options):
        original = _module.get_default_username
        _module.get_default_username = lambda **kw: "admin"
        try:
            super().handle(*args, **options)
        finally:
            _module.get_default_username = original
