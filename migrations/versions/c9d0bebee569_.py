"""empty message

Revision ID: c9d0bebee569
Revises: None
Create Date: 2023-05-18 11:19:54.248739

"""

# revision identifiers, used by Alembic.
revision = 'c9d0bebee569'
down_revision = None

import json
from app import db
from datetime import datetime
from app.helpers.models import UserPermission, RecordStatus, MediaType
from app.db_models.user import UserPermissionType, User, UserAccessToken, UserRole, UserRolePermission
from app.db_models.address import Country, States
from app.db_models.language import Language
from app.db_models.media import Media


def upgrade():
    # use_role
    user_role = UserRole()
    user_role.name = "Admin"
    user_role.created_date = datetime.now()
    user_role.created_by_id = 1

    db.session.add(user_role)
    db.session.flush()

    # user
    user = User()
    user.created_date = datetime.now()
    user.created_by_id = 1
    user.email = "admin@koen.com"
    user.password = "123456aA!"
    user.name = "System"
    user.lastname = "Admin"
    user.title = "System Admin"
    user.user_role_id = user_role.id

    db.session.add(user)
    db.session.flush()

    # user_permission
    for item in UserPermission.__dict__.items():
        if not str(item[0]).startswith('_') and item[1][0] != 0:
            permission = UserPermissionType(permission_type=item[1][0], group=item[1][1], name=item[1][2])
            permission.created_by_id = 1
            permission.created_date = datetime.now()
            db.session.add(permission)

    # user_role_permission
    permission_list = UserPermissionType.query.all()
    for permission in permission_list:
        roles = UserRole.query.filter(UserRole.is_delete == False).all()
        for role in roles:
            role_permission = UserRolePermission()
            role_permission.created_by_id = 1
            role_permission.created_date = datetime.now()
            role_permission.user_role_id = role.id
            role_permission.permission_type = permission.permission_type
            role_permission.permission_value = True
            role_permission.status = True
            db.session.add(role_permission)

    # country
    country = Country()
    country.created_date = datetime.now()
    country.created_by_id = 1

    country.code = "USA"
    country.name = "UNITED STATES"
    country.phone_code = "1"
    db.session.add(country)
    db.session.flush()

    # states
    with open('files/states.json') as json_file:
        data = json.load(json_file)
        for state in data:
            new_state = States()
            new_state.created_date = datetime.now()
            new_state.created_by_id = 1
            new_state.country_id = country.id
            new_state.code = state["code"]
            new_state.name = state["name"]
            db.session.add(new_state)

    language_en = Language()
    language_en.created_date = datetime.now()
    language_en.created_by_id = 1
    language_en.order_number = 1
    language_en.code = "EN"
    language_en.name = "English"
    language_en.main_language = True
    language_en.panel_status = RecordStatus.active
    language_en.website_status = RecordStatus.active
    db.session.add(language_en)

    # media_menu
    media_menu = Media()
    media_menu.created_date = datetime.now()
    media_menu.created_by_id = 1
    media_menu.parent_id = None
    media_menu.media_type = MediaType.folder
    media_menu.media_name = "menu"
    media_menu.media_path = "/menu"
    media_menu.status = RecordStatus.passive
    db.session.add(media_menu)
    db.session.flush()

    # media_menu_mobile
    media_menu_mobile = Media()
    media_menu_mobile.created_date = datetime.now()
    media_menu_mobile.created_by_id = 1
    media_menu_mobile.parent_id = media_menu.id
    media_menu_mobile.media_type = MediaType.folder
    media_menu_mobile.media_name = "mobile"
    media_menu_mobile.media_path = "/menu/mobile"
    media_menu_mobile.status = RecordStatus.passive
    db.session.add(media_menu_mobile)

    # media_content
    media_content = Media()
    media_content.created_date = datetime.now()
    media_content.created_by_id = 1
    media_content.parent_id = None
    media_content.media_type = MediaType.folder
    media_content.media_name = "content"
    media_content.media_path = "/content"
    media_content.status = RecordStatus.passive
    db.session.add(media_content)
    db.session.flush()

    # media_content_mobile
    media_content_mobile = Media()
    media_content_mobile.created_date = datetime.now()
    media_content_mobile.created_by_id = 1
    media_content_mobile.parent_id = media_content.id
    media_content_mobile.media_type = MediaType.folder
    media_content_mobile.media_name = "mobile"
    media_content_mobile.media_path = "/content/mobile"
    media_content_mobile.status = RecordStatus.passive
    db.session.add(media_content_mobile)

    # media_content_images
    media_content_images = Media()
    media_content_images.created_date = datetime.now()
    media_content_images.created_by_id = 1
    media_content_images.parent_id = media_content.id
    media_content_images.media_type = MediaType.folder
    media_content_images.media_name = "images"
    media_content_images.media_path = "/content/images"
    media_content_images.status = RecordStatus.passive
    db.session.add(media_content_images)
    db.session.flush()

    # media_content_images_mobile
    media_content_images_mobile = Media()
    media_content_images_mobile.created_date = datetime.now()
    media_content_images_mobile.created_by_id = 1
    media_content_images_mobile.parent_id = media_content_images.id
    media_content_images_mobile.media_type = MediaType.folder
    media_content_images_mobile.media_name = "mobile"
    media_content_images_mobile.media_path = "/content/images/mobile"
    media_content_images_mobile.status = RecordStatus.passive
    db.session.add(media_content_images_mobile)

    # media_content_category
    media_content_category = Media()
    media_content_category.created_date = datetime.now()
    media_content_category.created_by_id = 1
    media_content_category.parent_id = media_content.id
    media_content_category.media_type = MediaType.folder
    media_content_category.media_name = "category"
    media_content_category.media_path = "/content/category"
    media_content_category.status = RecordStatus.passive
    db.session.add(media_content_category)
    db.session.flush()

    # media_content_category_mobile
    media_content_category_mobile = Media()
    media_content_category_mobile.created_date = datetime.now()
    media_content_category_mobile.created_by_id = 1
    media_content_category_mobile.parent_id = media_content_category.id
    media_content_category_mobile.media_type = MediaType.folder
    media_content_category_mobile.media_name = "mobile"
    media_content_category_mobile.media_path = "/content/category/mobile"
    media_content_category_mobile.status = RecordStatus.passive
    db.session.add(media_content_category_mobile)

    # media_content_category_images
    media_content_category_images = Media()
    media_content_category_images.created_date = datetime.now()
    media_content_category_images.created_by_id = 1
    media_content_category_images.parent_id = media_content_category.id
    media_content_category_images.media_type = MediaType.folder
    media_content_category_images.media_name = "images"
    media_content_category_images.media_path = "/content/category/images"
    media_content_category_images.status = RecordStatus.passive
    db.session.add(media_content_category_images)
    db.session.flush()

    # media_content_category_images_mobile
    media_content_category_images_mobile = Media()
    media_content_category_images_mobile.created_date = datetime.now()
    media_content_category_images_mobile.created_by_id = 1
    media_content_category_images_mobile.parent_id = media_content_category_images.id
    media_content_category_images_mobile.media_type = MediaType.folder
    media_content_category_images_mobile.media_name = "mobile"
    media_content_category_images_mobile.media_path = "/content/category/images/mobile"
    media_content_category_images_mobile.status = RecordStatus.passive
    db.session.add(media_content_category_images_mobile)

    # media_slider
    media_slider = Media()
    media_slider.created_date = datetime.now()
    media_slider.created_by_id = 1
    media_slider.parent_id = None
    media_slider.media_type = MediaType.folder
    media_slider.media_name = "slider"
    media_slider.media_path = "/slider"
    media_slider.status = RecordStatus.passive
    db.session.add(media_slider)
    db.session.flush()

    # media_slider_mobile
    media_slider_mobile = Media()
    media_slider_mobile.created_date = datetime.now()
    media_slider_mobile.created_by_id = 1
    media_slider_mobile.parent_id = media_slider.id
    media_slider_mobile.media_type = MediaType.folder
    media_slider_mobile.media_name = "mobile"
    media_slider_mobile.media_path = "/slider/mobile"
    media_slider_mobile.status = RecordStatus.passive
    db.session.add(media_slider_mobile)

    # media_language
    media_language = Media()
    media_language.created_date = datetime.now()
    media_language.created_by_id = 1
    media_language.parent_id = None
    media_language.media_type = MediaType.folder
    media_language.media_name = "language"
    media_language.media_path = "/language"
    media_language.status = RecordStatus.passive
    db.session.add(media_language)

    # media_user
    media_user = Media()
    media_user.created_date = datetime.now()
    media_user.created_by_id = 1
    media_user.parent_id = None
    media_user.media_type = MediaType.folder
    media_user.media_name = "user"
    media_user.media_path = "/user"
    media_user.status = RecordStatus.passive
    db.session.add(media_user)

    # custom media list

    # media_client
    media_client = Media()
    media_client.created_date = datetime.now()
    media_client.created_by_id = 1
    media_client.parent_id = None
    media_client.media_type = MediaType.folder
    media_client.media_name = "client"
    media_client.media_path = "/client"
    media_client.status = RecordStatus.passive
    db.session.add(media_client)
    db.session.flush()

    # media_content_category_images_mobile
    media_client_user = Media()
    media_client_user.created_date = datetime.now()
    media_client_user.created_by_id = 1
    media_client_user.parent_id = media_client.id
    media_client_user.media_type = MediaType.folder
    media_client_user.media_name = "user"
    media_client_user.media_path = "/client/user"
    media_client_user.status = RecordStatus.passive
    db.session.add(media_client_user)

    db.session.commit()


def downgrade():
    UserAccessToken.query.filter(UserAccessToken.is_delete == False).delete()
    UserRolePermission.query.filter(UserRolePermission.is_delete == False).delete()
    UserPermissionType.query.filter(UserPermissionType.is_delete == False).delete()
    User.query.filter(User.is_delete == False).delete()
    UserRole.query.filter(UserRole.is_delete == False).delete()

    db.session.commit()
