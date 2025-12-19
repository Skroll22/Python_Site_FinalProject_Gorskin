from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from rentals.models import ClothingItem


class Command(BaseCommand):
    help = 'Создает группы и назначает права'

    def handle(self, *args, **options):
        # Создаем группу модераторов
        moderator_group, created = Group.objects.get_or_create(name='Moderators')

        if created:
            self.stdout.write(
                self.style.SUCCESS('Группа модераторов создана')
            )

        # Добавляем права для модераторов
        content_type = ContentType.objects.get_for_model(ClothingItem)
        permissions = Permission.objects.filter(
            content_type=content_type,
            codename__in=['change_clothingitem', 'view_clothingitem']
        )

        moderator_group.permissions.set(permissions)

        self.stdout.write(
            self.style.SUCCESS(f'Назначено {permissions.count()} прав группе модераторов')
        )