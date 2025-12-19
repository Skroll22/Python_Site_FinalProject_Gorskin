from django.core.management.base import BaseCommand
from rentals.models import Category

class Command(BaseCommand):
    help = 'Создает базовые категории одежды'

    def handle(self, *args, **options):
        categories = [
            {'name': 'Платья', 'slug': 'dresses', 'description': 'Вечерние, коктейльные, повседневные платья'},
            {'name': 'Костюмы', 'slug': 'suits', 'description': 'Деловые костюмы, смокинги, костюмы для мероприятий'},
            {'name': 'Верхняя одежда', 'slug': 'outerwear', 'description': 'Пальто, куртки, пуховики, плащи'},
            {'name': 'Блузки и рубашки', 'slug': 'blouses-shirts', 'description': 'Блузки, рубашки, топы'},
            {'name': 'Юбки', 'slug': 'skirts', 'description': 'Юбки различных фасонов и длин'},
            {'name': 'Брюки', 'slug': 'pants', 'description': 'Брюки, джинсы, штаны'},
            {'name': 'Аксессуары', 'slug': 'accessories', 'description': 'Сумки, украшения, ремни, шарфы'},
            {'name': 'Обувь', 'slug': 'shoes', 'description': 'Туфли, сапоги, кроссовки, босоножки'},
            {'name': 'Свадебные наряды', 'slug': 'wedding', 'description': 'Свадебные платья, костюмы жениха'},
            {'name': 'Карнавальные костюмы', 'slug': 'costumes', 'description': 'Костюмы для праздников и тематических вечеринок'},
        ]

        for cat_data in categories:
            category, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={
                    'name': cat_data['name'],
                    'description': cat_data['description'],
                    'status': 'approved'
                }
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Создана категория: {category.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'ℹ️ Категория уже существует: {category.name}')
                )

        self.stdout.write(
            self.style.SUCCESS('🎉 Все категории успешно созданы!')
        )