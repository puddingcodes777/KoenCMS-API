import os
from app import db
from flask import g
from sqlalchemy import and_
from config import configuration
from app.db_models.media import Media
from datetime import datetime
from app.helpers.extensions import file_create_and_control, get_file_size
from app.helpers.models import MediaType


class MediaHelper(object):
    def __init__(self):
        super(MediaHelper, self).__init__()

    @staticmethod
    def save(media_path, media_type, media_name, media_file):
        record = Media()
        record.created_date = datetime.now()
        record.created_by_id = g.user.id

        parent_media = None
        if media_path:
            parent_record = Media.query.filter(and_(Media.media_path == media_path, Media.is_delete == False)).first()
            if parent_record:
                parent_media = parent_record.id

        if int(media_type) == MediaType.file:
            media_path = file_create_and_control(url=None, file=media_file, path=media_path)
            record.media_name = media_file.filename
            record.media_size = get_file_size(media_path)
        else:
            folder_path = "/" + media_name if media_path == "/" else media_path + "/" + media_name
            if not os.path.exists(configuration.UPLOAD_FOLDER + folder_path):
                os.makedirs(configuration.UPLOAD_FOLDER + folder_path)

            record.media_name = media_name
            media_path = folder_path

        record.parent_id = parent_media
        record.media_type = media_type
        record.media_path = media_path

        db.session.add(record)
        db.session.commit()

        # duplicate file control
        media_list = Media.query.filter(and_(Media.is_delete == False,
                                             Media.parent_id == record.parent_id,
                                             Media.media_type == record.media_type,
                                             Media.media_name == record.media_name,
                                             Media.media_path == record.media_path,
                                             Media.id != record.id)).all()
        for media in media_list:
            media.is_delete = True
            media.deleted_date = datetime.now()
            media.deleted_by_id = g.user.id
            db.session.add(media)
            db.session.commit()

        return media_path
