from django.db import models

class Article(models.Model):
    title = models.CharField(max_length=256, verbose_name='Название')
    text = models.TextField(verbose_name='Текст')
    published_at = models.DateTimeField(verbose_name='Дата публикации')
    image = models.ImageField(null=True, blank=True, verbose_name='Изображение')

    class Meta:
        verbose_name = 'Статья'
        verbose_name_plural = 'Статьи'

    def __str__(self):
        return self.title

    @property
    def ordered_sections(self):
        """
        Возвращает список разделов, где основной раздел — первым,
        остальные отсортированы по алфавиту.
        """
        scopes = self.scopes.select_related('section').all()
        main_scope = [s for s in scopes if s.is_main]
        other_scopes = [s for s in scopes if not s.is_main]
        other_scopes.sort(key=lambda s: s.section.name)
        ordered_scopes = main_scope + other_scopes
        return [s.section for s in ordered_scopes]
    
    @property
    def main_section(self):
        """Возвращает основной раздел, если есть."""
        try:
            return self.scopes.get(is_main=True).section
        except Scope.DoesNotExist:
            return None

class Section(models.Model):
    name = models.CharField(max_length=100, verbose_name='Раздел')

    class Meta:
        verbose_name = 'Раздел'
        verbose_name_plural = 'Разделы'

    def __str__(self):
        return self.name

class Scope(models.Model):
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name='scopes'
    )
    section = models.ForeignKey(
        Section,
        on_delete=models.CASCADE,
        related_name='scopes'
    )
    is_main = models.BooleanField(default=False, verbose_name='Основной')

    class Meta:
        verbose_name = 'Связь статья-раздел'
        verbose_name_plural = 'Связи статья-разделы'

    def save(self, *args, **kwargs):
        """
        Перед сохранением, если is_main=True, обнулять у других связей is_main
        для этой статьи.
        """
        if self.is_main:
            Scope.objects.filter(article=self.article, is_main=True).update(is_main=False)
        super().save(*args, **kwargs)
