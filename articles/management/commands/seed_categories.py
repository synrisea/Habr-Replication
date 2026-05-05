from django.core.management.base import BaseCommand
from articles.models import Category


class Command(BaseCommand):
    help = 'Seed initial categories'

    def handle(self, *args, **kwargs):
        categories = [
            {'name': 'Backend', 'slug': 'backend', 'icon': ''},
            {'name': 'Frontend', 'slug': 'frontend', 'icon': ''},
            {'name': 'AI', 'slug': 'ai', 'icon': ''},
            {'name': 'Cyber Security', 'slug': 'cyber-security', 'icon': ''},
            {'name': 'Cyber Sport', 'slug': 'cyber-sport', 'icon': ''},
            {'name': 'Game Development', 'slug': 'game-development', 'icon': ''},
        ]

        for cat_data in categories:
            cat, created = Category.objects.update_or_create(
                slug=cat_data['slug'],
                defaults={'name': cat_data['name'], 'icon': cat_data['icon']}
            )
            status = 'Created' if created else 'Updated'
            self.stdout.write(f'  {status}: {cat.name}')

        self.stdout.write(self.style.SUCCESS('Categories seeded successfully!'))
