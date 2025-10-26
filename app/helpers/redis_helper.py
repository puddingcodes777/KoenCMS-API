from redis import Redis, ConnectionPool
from app.helpers.encoders import JsonEncoder
from app.helpers.models import RedisDataTypes, Empty, RecordStatus
from app import configuration, logger
from app.db_models.slug import Slug
from app.db_models.language import Language
from app.db_models.menu import Menu, MenuLanguage
from app.db_models.content import ContentCategory, ContentCategoryLanguage, ContentCategoryImage
from app.db_models.content import Content, ContentLanguage, ContentCategories, ContentImage
from app.db_models.slider import Slider, SliderLanguage
from app.db_models.address import Country, States
from sqlalchemy import and_, asc, case
from sqlalchemy.orm import aliased
from app.db_models.settings import Settings


def redis_connection_pool():
    pool = ConnectionPool(host=configuration.REDIS_CACHE_HOST,
                          port=configuration.REDIS_CACHE_PORT,
                          db=configuration.REDIS_CACHE_DB_INDEX,
                          password=configuration.REDIS_CACHE_PASSWORD)
    return pool


def prefix(**kwargs):
    key = kwargs["key"]
    row_id = kwargs.get("row_id")
    return ''.join([configuration.REDIS_CACHE_PREFIX, "_", key, ":", str(row_id)])


class RedisWrapper(Redis):
    def __init__(self, *args, **kwargs):
        super(RedisWrapper, self).__init__(self, *args, **kwargs)
        pass

    def set(self, name, value, ex=None, px=None, nx=False, xx=False):
        return super(RedisWrapper, self).set(name, value, ex)

    def keys(self, pattern='*'):
        return super(RedisWrapper, self).keys(pattern)

    def delete(self, *args):
        return super(RedisWrapper, self).delete(*args)


class FlushRedis(RedisWrapper):
    def __init__(self):
        super(RedisWrapper, self).__init__(self, self, connection_pool=redis_connection_pool())

    def flush_db(self):
        self.flushdb()
        return True

    def flush_all(self):
        self.flushall()
        return True


class RedisSetter(object):
    def __init__(self):
        self.redis = RedisWrapper(connection_pool=redis_connection_pool())

    def delete_row(self, pref):
        for key in self.redis.keys("*" + ''.join([configuration.REDIS_CACHE_PREFIX, "_", pref, ":"]) + "*"):
            self.redis.delete(key)

    def set_address_country(self):
        try:
            self.delete_row(pref=RedisDataTypes.address_country.name)

            data_list = Country.query \
                .with_entities(Country.id,
                               Country.code,
                               Country.name,
                               Country.phone_code) \
                .filter(and_(Country.is_delete == False,
                             Country.status == RecordStatus.active)) \
                .all()

            result_data_list = []
            for row in data_list:
                result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

            for data in result_data_list:
                self.redis.set(prefix(key=RedisDataTypes.address_country.name, row_id=data["id"]),
                               JsonEncoder().encode(data))

            return True
        except Exception as e:
            logger.error("RedisSetter.set_address_country() error: " + str(e))
        return False

    def set_address_states(self):
        try:
            self.delete_row(pref=RedisDataTypes.address_states.name)

            data_list = States.query \
                .join(Country, Country.id == States.country_id) \
                .with_entities(States.id,
                               States.name,
                               Country.id.label("country_id"),
                               Country.name.label("country_name")) \
                .filter(and_(States.is_delete == False,
                             States.status == RecordStatus.active)) \
                .all()

            result_data_list = []
            for row in data_list:
                result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

            for data in result_data_list:
                self.redis.set(prefix(key=RedisDataTypes.address_states.name, row_id=data["id"]),
                               JsonEncoder().encode(data))

            return True
        except Exception as e:
            logger.error("RedisSetter.set_address_states() error: " + str(e))
        return False

    def set_slug(self):
        try:
            self.delete_row(pref=RedisDataTypes.slug.name)

            data_list = Slug.query \
                .with_entities(Slug.id,
                               Slug.slug_key,
                               Slug.slug_view,
                               Slug.slug_type,
                               Slug.slug_type_id) \
                .filter(and_(Slug.is_delete == False)) \
                .all()

            result_data_list = []
            for row in data_list:
                result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

            for data in result_data_list:
                self.redis.set(prefix(key=RedisDataTypes.slug.name, row_id=data["id"]), JsonEncoder().encode(data))

            return True
        except Exception as e:
            logger.error("RedisSetter.set_slug() error: " + str(e))
        return False

    def set_cms_menu(self):
        try:
            self.delete_row(pref=RedisDataTypes.cms_menu.name)

            content_category = ContentCategoryLanguage.query \
                .with_entities(ContentCategoryLanguage.content_category_id,
                               ContentCategoryLanguage.language_id,
                               ContentCategoryLanguage.slug).subquery()

            content = ContentLanguage.query \
                .with_entities(ContentLanguage.content_id,
                               ContentLanguage.language_id,
                               ContentLanguage.slug).subquery()

            data_list = Menu.query \
                .join(MenuLanguage, MenuLanguage.menu_id == Menu.id) \
                .join(Language, Language.id == MenuLanguage.language_id) \
                .outerjoin(content_category, and_(content_category.c.content_category_id == MenuLanguage.link, content_category.c.language_id == MenuLanguage.language_id)) \
                .outerjoin(content, and_(content.c.content_id == MenuLanguage.link, content.c.language_id == MenuLanguage.language_id)) \
                .with_entities(Menu.id.label("menu_id"),
                               MenuLanguage.id.label("menu_language_id"),
                               Menu.main_menu_id,
                               Menu.order_number,
                               Menu.menu_group,
                               MenuLanguage.title,
                               MenuLanguage.link_type,
                               Menu.link_target,
                               case(
                                   (MenuLanguage.link_type == '1', content_category.c.slug),
                                   (MenuLanguage.link_type == '2', content.c.slug),
                                   (MenuLanguage.link_type == '3', case((MenuLanguage.link == '1', 'contact'),
                                                                        (MenuLanguage.link == '2', 'blog'),
                                                                        else_='')),
                                   (MenuLanguage.link_type == '4', MenuLanguage.link), else_='').label("link"),
                               MenuLanguage.image_url,
                               MenuLanguage.mobile_image_url,
                               Language.id.label("language_id"),
                               Language.code.label("language_code"),
                               Language.name.label("language_name")) \
                .filter(and_(Menu.is_delete == False,
                             MenuLanguage.is_delete == False,
                             Menu.status == RecordStatus.active)) \
                .order_by(asc(Menu.order_number)) \
                .all()

            result_data_list = []
            for row in data_list:
                result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

            for data in result_data_list:
                self.redis.set(prefix(key=RedisDataTypes.cms_menu.name, row_id=data["menu_language_id"]), JsonEncoder().encode(data))

            return True
        except Exception as e:
            logger.error("RedisSetter.set_cms_menu() error: " + str(e))
            return False

    def set_cms_category(self):
        try:
            self.delete_row(pref=RedisDataTypes.cms_category.name)

            main_category = aliased(ContentCategory)
            main_category_language = aliased(ContentCategoryLanguage)

            data_list = ContentCategory.query \
                .join(ContentCategoryLanguage, ContentCategoryLanguage.content_category_id == ContentCategory.id) \
                .outerjoin(main_category, main_category.id == ContentCategory.main_category_id) \
                .outerjoin(main_category_language, main_category_language.content_category_id == main_category.id) \
                .join(Language, Language.id == ContentCategoryLanguage.language_id) \
                .with_entities(ContentCategory.id.label("category_id"),
                               main_category.id.label("main_category_id"),
                               main_category_language.title.label("main_category_name"),
                               main_category_language.description.label("main_category_description"),
                               main_category_language.slug.label("main_category_slug"),
                               ContentCategoryLanguage.id,
                               ContentCategoryLanguage.title,
                               ContentCategoryLanguage.description,
                               ContentCategoryLanguage.slug,
                               ContentCategoryLanguage.image_url,
                               ContentCategoryLanguage.mobile_image_url,
                               ContentCategoryLanguage.h2_title,
                               ContentCategoryLanguage.h3_title,
                               ContentCategoryLanguage.meta_title,
                               ContentCategoryLanguage.meta_description,
                               ContentCategoryLanguage.meta_keywords,
                               Language.id.label("language_id"),
                               Language.code.label("language_code"),
                               Language.name.label("language_name")) \
                .filter(and_(ContentCategory.is_delete == False,
                             ContentCategoryLanguage.is_delete == False,
                             ContentCategory.status == RecordStatus.active)) \
                .all()

            result_data_list = []
            for row in data_list:
                row_data = dict(zip([d for d in row._fields], [i for i in row]))
                row_data["images"] = ContentCategoryImage.query.filter(
                    and_(ContentCategoryImage.content_category_id == row_data["category_id"],
                         ContentCategoryImage.language_id == row_data["language_id"],
                         ContentCategoryImage.status == RecordStatus.active,
                         ContentCategoryImage.is_delete == False)).all()
                result_data_list.append(row_data)

            for data in result_data_list:
                self.redis.set(prefix(key=RedisDataTypes.cms_category.name, row_id=data["id"]),
                               JsonEncoder().encode(data))

            return True
        except Exception as e:
            logger.error("RedisSetter.set_cms_category() error: " + str(e))
        return False

    def set_cms_content(self):
        try:
            self.delete_row(pref=RedisDataTypes.cms_content.name)

            data_list = Content.query \
                .join(ContentLanguage, ContentLanguage.content_id == Content.id) \
                .join(ContentCategories, ContentCategories.content_id == Content.id) \
                .join(ContentCategoryLanguage, ContentCategoryLanguage.content_category_id == ContentCategories.content_category_id) \
                .join(Language, Language.id == ContentLanguage.language_id) \
                .with_entities(Content.id.label("content_id"),
                               Content.members_only,
                               Content.content_date,
                               ContentCategoryLanguage.content_category_id.label("category_id"),
                               ContentCategoryLanguage.title.label("category_name"),
                               ContentCategoryLanguage.description.label("category_description"),
                               ContentCategoryLanguage.slug.label("category_slug"),
                               ContentLanguage.id,
                               ContentLanguage.title,
                               ContentLanguage.sub_title,
                               ContentLanguage.short_description,
                               ContentLanguage.description,
                               ContentLanguage.image_url,
                               ContentLanguage.mobile_image_url,
                               ContentLanguage.h2_title,
                               ContentLanguage.h3_title,
                               ContentLanguage.meta_title,
                               ContentLanguage.meta_description,
                               ContentLanguage.meta_keywords,
                               ContentLanguage.slug,
                               Language.id.label("language_id"),
                               Language.code.label("language_code"),
                               Language.name.label("language_name")) \
                .filter(and_(Content.is_delete == False,
                             ContentLanguage.is_delete == False,
                             ContentCategoryLanguage.is_delete == False,
                             Content.status == RecordStatus.active)) \
                .all()

            result_data_list = []
            for row in data_list:
                row_data = dict(zip([d for d in row._fields], [i for i in row]))
                row_data["images"] = ContentImage.query.filter(and_(ContentImage.content_id == row_data["content_id"],
                                                                    ContentImage.language_id == row_data["language_id"],
                                                                    ContentImage.status == RecordStatus.active,
                                                                    ContentImage.is_delete == False)).all()
                result_data_list.append(row_data)

            for data in result_data_list:
                self.redis.set(prefix(key=RedisDataTypes.cms_content.name, row_id="".join([str(data["id"]), "_", str(data["category_id"])])), JsonEncoder().encode(data))

            return True
        except Exception as e:
            logger.error("RedisSetter.set_cms_content() error: " + str(e))
        return False

    def set_cms_slider(self):
        try:
            self.delete_row(pref=RedisDataTypes.cms_slider.name)

            content_category = ContentCategoryLanguage.query \
                .with_entities(ContentCategoryLanguage.content_category_id,
                               ContentCategoryLanguage.language_id,
                               ContentCategoryLanguage.slug).subquery()

            content = ContentLanguage.query \
                .with_entities(ContentLanguage.content_id,
                               ContentLanguage.language_id,
                               ContentLanguage.slug).subquery()

            data_list = Slider.query \
                .join(SliderLanguage, SliderLanguage.slider_id == Slider.id) \
                .join(Language, Language.id == SliderLanguage.language_id) \
                .outerjoin(content_category, and_(content_category.c.content_category_id == SliderLanguage.link, content_category.c.language_id == SliderLanguage.language_id)) \
                .outerjoin(content, and_(content.c.content_id == SliderLanguage.link, content.c.language_id == SliderLanguage.language_id)) \
                .with_entities(Slider.id.label("slider_id"),
                               SliderLanguage.id.label("slider_language_id"),
                               Slider.slider_group,
                               Slider.slider_type,
                               Slider.order_number,
                               Slider.start_date,
                               Slider.end_date,
                               SliderLanguage.title,
                               SliderLanguage.link_type,
                               Slider.link_target,
                               case(
                                   (SliderLanguage.link_type == '1', content_category.c.slug),
                                   (SliderLanguage.link_type == '2', content.c.slug),
                                   (SliderLanguage.link_type == '3', case((SliderLanguage.link == '1', 'contact'),
                                                                          (SliderLanguage.link == '2', 'blog'),
                                                                          else_='')),
                                   (SliderLanguage.link_type == '4', SliderLanguage.link), else_='').label("link"),
                               SliderLanguage.image_url,
                               SliderLanguage.mobile_image_url,
                               Language.id.label("language_id"),
                               Language.code.label("language_code"),
                               Language.name.label("language_name")) \
                .filter(and_(Slider.is_delete == False,
                             SliderLanguage.is_delete == False,
                             Slider.status == RecordStatus.active)) \
                .order_by(asc(Slider.order_number)) \
                .all()

            result_data_list = []
            for row in data_list:
                result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

            for data in result_data_list:
                self.redis.set(prefix(key=RedisDataTypes.cms_slider.name, row_id=data["slider_language_id"]),
                               JsonEncoder().encode(data))

            return True
        except Exception as e:
            logger.error("RedisSetter.set_cms_slider() error: " + str(e))
            return False

    def set_settings(self):
        try:
            self.delete_row(pref=RedisDataTypes.settings.name)

            data_list = Settings.query \
                .with_entities(Settings.id,
                               Settings.website_title,
                               Settings.head_codes,
                               Settings.body_codes,
                               Settings.head_content,
                               Settings.footer_content,
                               Settings.facebook_url,
                               Settings.twitter_url,
                               Settings.instagram_url) \
                .filter(and_(Settings.is_delete == False)) \
                .all()

            result_data_list = []
            for row in data_list:
                result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

            for data in result_data_list:
                self.redis.set(prefix(key=RedisDataTypes.settings.name, row_id=data["id"]), JsonEncoder().encode(data))

            return True
        except Exception as e:
            logger.error("RedisSetter.set_settings() error: " + str(e))
        return False


def set_redis(data_type=RedisDataTypes.all):
    dt = Empty()
    if data_type == RedisDataTypes.flush_all:
        dt.flush_all = FlushRedis().flush_all()
    elif data_type == RedisDataTypes.flush_db:
        dt.flush_db = FlushRedis().flush_db()
    elif data_type == RedisDataTypes.all:
        dt.address_country = RedisSetter().set_address_country()
        dt.address_states = RedisSetter().set_address_states()
        dt.slug = RedisSetter().set_slug()
        dt.cms_menu = RedisSetter().set_cms_menu()
        dt.cms_category = RedisSetter().set_cms_category()
        dt.cms_content = RedisSetter().set_cms_content()
        dt.cms_slider = RedisSetter().set_cms_slider()
        dt.settings = RedisSetter().set_settings()
    elif data_type == RedisDataTypes.address:
        dt.address_country = RedisSetter().set_address_country()
        dt.address_states = RedisSetter().set_address_states()
    elif data_type == RedisDataTypes.cms:
        dt.slug = RedisSetter().set_slug()
        dt.cms_menu = RedisSetter().set_cms_menu()
        dt.cms_category = RedisSetter().set_cms_category()
        dt.cms_content = RedisSetter().set_cms_content()
        dt.cms_slider = RedisSetter().set_cms_slider()
        dt.settings = RedisSetter().set_settings()
    elif data_type == RedisDataTypes.address_country:
        dt.address_country = RedisSetter().set_address_country()
    elif data_type == RedisDataTypes.address_states:
        dt.address_states = RedisSetter().set_address_states()
    elif data_type == RedisDataTypes.slug:
        dt.slug = RedisSetter().set_slug()
    elif data_type == RedisDataTypes.cms_menu:
        dt.menu = RedisSetter().set_cms_menu()
    elif data_type == RedisDataTypes.cms_category:
        dt.menu = RedisSetter().set_cms_category()
    elif data_type == RedisDataTypes.cms_content:
        dt.menu = RedisSetter().set_cms_content()
    elif data_type == RedisDataTypes.cms_slider:
        dt.slider = RedisSetter().set_cms_slider()
    elif data_type == RedisDataTypes.settings:
        dt.settings = RedisSetter().set_settings()
    return dt
