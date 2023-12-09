from datetime import datetime

from app import db


class Setting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    api_key = db.Column(db.String)
    model = db.Column(db.String)
    report_storage_location = db.Column(db.String)
    further_learning = db.Column(db.Boolean)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

class Prompt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    upload_func_classifier = db.Column(db.Text)
    upload_vuln_detection = db.Column(db.Text)
    sql_func_classifier = db.Column(db.Text)
    sql_vuln_detection = db.Column(db.Text)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Scanning(db.Model):
    plugin_name = db.Column(db.String, primary_key=True)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Plugin(db.Model):
    plugin_name = db.Column(db.String, db.ForeignKey('scanning.plugin_name'), primary_key=True)
    plugin_path = db.Column(db.String)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class File(db.Model):
    plugin_name = db.Column(db.String, db.ForeignKey('plugin.plugin_name'))
    file_path = db.Column(db.String, primary_key=True)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    file_path = db.Column(db.String, db.ForeignKey('file.file_path'))
    function = db.Column(db.String)
    code = db.Column(db.String)
    is_vulnerable = db.Column(db.Boolean)
    vulnerability = db.Column(db.String)
    reason = db.Column(db.String)
    impact = db.Column(db.Integer)
    further_learning = db.Column(db.Boolean)
    is_correct = db.Column(db.Boolean)
    false_positive_reason = db.Column(db.String)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Dataset(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    plugin_name = db.Column(db.String, db.ForeignKey('plugin.plugin_name'))
    function_name = db.Column(db.String)
    code = db.Column(db.String)
    jsonl_data = db.Column(db.String)
    created_at = db.Column(db.DateTime, default=datetime.now)
    further_learning = db.Column(db.Boolean)
    vulnerability = db.Column(db.String)
    reason = db.Column(db.String)

class Alias(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    model_name = db.Column(db.String(50), unique=True, nullable=False)
    alias_name = db.Column(db.String(50), nullable=False)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

