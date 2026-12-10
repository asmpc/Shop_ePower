from django.db import models
from django.utils.text import slugify
from django.utils.translation import gettext_lazy


class Supplier(models.Model):
    name = models.CharField(
        max_length=255,
        unique=True,
        verbose_name=gettext_lazy('Name'),
    )

    slug = models.SlugField(
        max_length=255,
        unique=True,
        blank=True,
        verbose_name=gettext_lazy('Slug'),
    )

    email = models.EmailField(
        blank=True,
        verbose_name=gettext_lazy('Email'),
    )

    phone = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=gettext_lazy('Phone'),
    )

    website = models.URLField(
        blank=True,
        verbose_name=gettext_lazy('Website'),
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name=gettext_lazy('Is active'),
    )

    # Новое поле
    is_own = models.BooleanField(default=False, verbose_name=gettext_lazy('Own warehouse'))  # отмечает наш склад

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=gettext_lazy('Created at'),
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=gettext_lazy('Updated at'),
    )

    class Meta:
        ordering = ["name"]
        verbose_name = gettext_lazy("Supplier")
        verbose_name_plural = gettext_lazy("Suppliers")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name