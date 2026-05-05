from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):


    class Role(models.TextChoices):
        SUPERADMIN = 'superadmin', 'Super Admin'
        ADMIN = 'admin', 'Admin'
        USER = 'user', 'User'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.USER,
        verbose_name='Role'
    )
    is_banned = models.BooleanField(default=False, verbose_name='Banned')
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        verbose_name='Avatar'
    )
    bio = models.TextField(blank=True, verbose_name='Bio')

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-date_joined']

    def __str__(self):
        return f'{self.username} ({self.get_role_display()})'

    @property
    def is_superadmin(self):
        return self.role == self.Role.SUPERADMIN

    @property
    def is_admin_user(self):
        return self.role in (self.Role.ADMIN, self.Role.SUPERADMIN)

    @property
    def is_regular_user(self):
        return self.role == self.Role.USER

    @property
    def articles_count(self):
        return self.article_set.filter(is_published=True).count()
