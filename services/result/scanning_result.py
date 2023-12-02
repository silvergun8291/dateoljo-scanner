from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
import json
from app import db

# app = Flask(__name__)
# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///scanner.db'
# db = SQLAlchemy(app)

from models import *


def get_scan_results(plugin_name: str, order_by: str = None) -> json:
    if order_by is not None and order_by == 'impact':
        results = db.session.query(Plugin, File, Result) \
            .join(File, File.plugin_name == Plugin.plugin_name) \
            .join(Result, Result.file_path == File.file_path) \
            .filter(Plugin.plugin_name == plugin_name) \
            .order_by(Result.impact) \
            .all()
    elif order_by is not None and order_by == 'vulnerability':
        results = db.session.query(Plugin, File, Result) \
            .join(File, File.plugin_name == Plugin.plugin_name) \
            .join(Result, Result.file_path == File.file_path) \
            .filter(Plugin.plugin_name == plugin_name) \
            .order_by(Result.vulnerability) \
            .all()

    results = db.session.query(Plugin, File, Result) \
        .join(File, File.plugin_name == Plugin.plugin_name) \
        .join(Result, Result.file_path == File.file_path) \
        .filter(Plugin.plugin_name == plugin_name) \
        .all()

    result_dicts = []
    for plugin, file, result in results:
        plugin_dict = plugin.to_dict()
        file_dict = file.to_dict()
        result_dict = result.to_dict()

        merged_dict = {**plugin_dict, **file_dict, **result_dict}
        result_dicts.append(merged_dict)

    return jsonify(result_dicts)


def search_with_vulnerability(plugin_name: str, vulnerability: str) -> json:
    results = Plugin.query.join(File, File.plugin_name == Plugin.plugin_name) \
        .join(Result, Result.file_path == File.file_path) \
        .filter(Plugin.plugin_name == plugin_name, Result.vulnerability == vulnerability) \
        .all()

    result_dicts = []
    for plugin, file, result in results:
        plugin_dict = plugin.to_dict()
        file_dict = file.to_dict()
        result_dict = result.to_dict()

        merged_dict = {**plugin_dict, **file_dict, **result_dict}
        result_dicts.append(merged_dict)

    return jsonify(result_dicts)


def get_scan_results_vulnerable(plugin_name: str) -> json:
    results = db.session.query(Plugin, File, Result) \
        .join(File, File.plugin_name == Plugin.plugin_name) \
        .join(Result, Result.file_path == File.file_path) \
        .filter(Plugin.plugin_name == plugin_name, Result.is_vulnerable == True) \
        .order_by(Result.vulnerability) \
        .all()

    result_dicts = []
    for plugin, file, result in results:
        plugin_dict = plugin.to_dict()
        file_dict = file.to_dict()
        result_dict = result.to_dict()

        # 각 딕셔너리를 하나로 병합
        merged_dict = {**plugin_dict, **file_dict, **result_dict}
        result_dicts.append(merged_dict)

    return jsonify(result_dicts)


def get_scan_results_specific_vulnerability(plugin_name: str, vulnerability: str) -> json:
    results = db.session.query(Plugin, File, Result) \
        .join(File, File.plugin_name == Plugin.plugin_name) \
        .join(Result, Result.file_path == File.file_path) \
        .filter(Plugin.plugin_name == plugin_name, Result.is_vulnerable == True, Result.vulnerability == vulnerability) \
        .order_by(Result.vulnerability) \
        .all()

    result_dicts = []
    for plugin, file, result in results:
        plugin_dict = plugin.to_dict()
        file_dict = file.to_dict()
        result_dict = result.to_dict()

        merged_dict = {**plugin_dict, **file_dict, **result_dict}
        result_dicts.append(merged_dict)

    return jsonify(result_dicts)


def update_is_correct(result_id: int, new_value: bool) -> json:
    result = db.session.query(Result).filter(Result.id == result_id).first()
    if result:
        result.is_correct = new_value
        db.session.commit()
        return jsonify({"message": "Update successful"})
    else:
        return jsonify({"message": "No result found with the provided id"})
