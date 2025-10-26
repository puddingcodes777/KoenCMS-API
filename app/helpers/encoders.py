import json
import datetime
import decimal
from werkzeug.datastructures import MultiDict
from sqlalchemy.ext.declarative import DeclarativeMeta
from sqlalchemy.orm.collections import InstrumentedList
from enum import Enum


def request_encoder(obj):
    if isinstance(obj, dict):
        data = MultiDict()
        for k, v in obj.items():
            data.add(k, v)
        return data
    else:
        return obj


def check_field(x):
    return not x.startswith('_') and x != 'metadata' and x != 'query' and x != 'query_class'


def is_serializable(data):
    try:
        json.dumps(data)
        return True
    except TypeError:
        return False


class JsonEncoder(json.JSONEncoder):
    def __init__(self, child=False, field_params=[]):
        super(JsonEncoder, self).__init__()
        self.child = child
        self.field_params = field_params

    def default(self, obj):
        if isinstance(obj, datetime.datetime):
            encoded_object = obj.replace(microsecond=0).isoformat()
        elif isinstance(obj, decimal.Decimal):
            encoded_object = float(obj)
        elif isinstance(obj, Enum):
            encoded_object = obj.name
        elif isinstance(obj.__class__, DeclarativeMeta):
            fields = {}
            for field in [x for x in dir(obj) if check_field(x)]:
                if field in self.field_params:
                    continue
                data = obj.__getattribute__(field)
                try:
                    if isinstance(data.__class__, DeclarativeMeta) and self.child:
                        child_field = {}
                        for fl in [x for x in dir(data) if check_field(x)]:
                            dt = data.__getattribute__(fl)
                            if isinstance(dt, datetime.datetime):
                                child_field[fl] = dt.replace(microsecond=0).isoformat()
                            elif isinstance(dt, decimal.Decimal):
                                child_field[fl] = float(dt)
                            elif isinstance(dt, Enum):
                                child_field[fl] = dt.name
                            elif not is_serializable(dt):
                                child_field[fl] = None
                            else:
                                child_field[fl] = dt
                        fields[field] = child_field
                    elif isinstance(data, InstrumentedList) and self.child:
                        child_list = []
                        for Ins in data:
                            child_field = {}
                            for fl in [x for x in dir(Ins) if check_field(x)]:
                                dt = Ins.__getattribute__(fl)
                                if isinstance(dt, datetime.datetime):
                                    child_field[fl] = dt.replace(microsecond=0).isoformat()
                                elif isinstance(dt, decimal.Decimal):
                                    child_field[fl] = float(dt)
                                elif isinstance(dt, Enum):
                                    child_field[fl] = dt.name
                                elif not is_serializable(dt):
                                    child_field[fl] = None
                                else:
                                    child_field[fl] = dt
                            child_list.append(child_field)
                        fields[field] = child_list
                    else:
                        if isinstance(data, datetime.datetime):
                            fields[field] = data.replace(microsecond=0).isoformat()
                        elif isinstance(data, datetime.time):
                            fields[field] = data.strftime("%H:%M")
                        elif isinstance(data, decimal.Decimal):
                            fields[field] = float(data)
                        elif isinstance(data, Enum):
                            fields[field] = data.name
                        elif not is_serializable(data):
                            fields[field] = None
                        else:
                            fields[field] = data
                except TypeError:
                    fields[field] = None
            encoded_object = fields
        else:
            encoded_object = json.JSONEncoder.default(self, obj)
        return encoded_object
