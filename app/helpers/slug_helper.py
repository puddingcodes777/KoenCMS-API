from app import db
from sqlalchemy import and_
from app.helpers.models import SlugType
from app.helpers.extensions import slugify
from app.db_models.slug import Slug
from app.db_models.content import ContentCategoryLanguage, ContentLanguage


class SlugHelper(object):
    def __init__(self):
        super(SlugHelper, self).__init__()

    @staticmethod
    def content_category_slug(id):
        languages = ContentCategoryLanguage.query \
            .filter(and_(ContentCategoryLanguage.is_delete == False,
                         ContentCategoryLanguage.content_category_id == id)) \
            .all()

        for language in languages:
            if language.title:
                data_slug = slugify(text=language.title, id=language.id)
                language.slug = data_slug
                db.session.add(language)

                Slug.query.filter(and_(Slug.slug_type == SlugType.content_category, Slug.slug_type_id == language.id)).delete()
                new_slug = Slug(slug_key=data_slug, slug_view="content/category.html", slug_type=SlugType.content_category, slug_type_id=language.id)
                db.session.add(new_slug)

        db.session.commit()

    @staticmethod
    def content_content_slug(id):
        languages = ContentLanguage.query \
            .filter(and_(ContentLanguage.is_delete == False,
                         ContentLanguage.content_id == id)) \
            .all()

        for language in languages:
            if language.title:
                data_slug = slugify(text=language.title, id=language.id)
                language.slug = data_slug
                db.session.add(language)

                Slug.query.filter(and_(Slug.slug_type == SlugType.content_content, Slug.slug_type_id == language.id)).delete()
                new_slug = Slug(slug_key=data_slug, slug_view="content/index.html", slug_type=SlugType.content_content, slug_type_id=language.id)
                db.session.add(new_slug)

        db.session.commit()