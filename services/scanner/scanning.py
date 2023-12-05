import datetime
import glob
import shutil
from collections import OrderedDict

from app import db
from models import Scanning, Plugin, File, Result
from services.scanner.check_sanitizer import *
from services.scanner.detect_file_upload import *
from ..php_parser import parsing
from ..utils import file_utils


# app = Flask(__name__)
# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///scanner.db'
# db = SQLAlchemy()
# db.init_app(app)

def delete_all_files_in_directory(directory_path):
    # 디렉터리 내의 모든 파일과 폴더에 대해
    for file_path in glob.glob(os.path.join(directory_path, '*')):
        # 파일이면 삭제
        if os.path.isfile(file_path):
            os.remove(file_path)
        # 폴더이면 삭제
        elif os.path.isdir(file_path):
            shutil.rmtree(file_path)


def check_duplicate_plugin_name(plugin_name: str) -> bool:
    existing_plugin = Plugin.query.filter_by(plugin_name=plugin_name).first()
    if existing_plugin:
        return True
    else:
        return False


def check_duplicate_file_path(file_path: str) -> bool:
    existing_file_path = File.query.filter_by(file_path=file_path).first()
    if existing_file_path:
        return True
    else:
        return False


def check_duplicate_function(function_name: str) -> bool:
    existing_function = Result.query.filter_by(function=function_name).first()
    if existing_function:
        return True
    else:
        return False


def detect_file_upload(path: str) -> list[str]:
    # PHP 코드에서 함수 추출
    function_paths: list[str] = parsing.extract_function(path)
    upload_function_paths: list[str] = []

    for function_path in function_paths:
        # 파일 업로드 함수 탐지
        if detect_file_upload_feature(function_path):
            upload_function_paths.append(function_path)

    return upload_function_paths


def save_result_to_db(file_path: str, function_path: str, output: json) -> None:
    # 취약점 스캔 결과를 DB에 저장하기 위한 함수
    try:  # 스캔 결과가 JSON 형식이 아니면 저장하지 않고 종료
        result: json = json.loads(output)
    except json.JSONDecodeError:
        return

    if result.get('vuln') is not None:  # 스캔 결과 JSON에서 vuln이라는 키가 있으면
        with open(function_path, 'r', encoding='utf-8') as file:
            code: str = file.read()  # 스캔 코드를 읽어 code에 저장
            code = code.replace("    ", "\t")
            #code = code.replace("\n", "\\n").replace("\t", "\\t").replace("    ", "\\t").replace("'", "\\'").replace('"', '\\"').replace("\\", "\\\\")

        _, function = os.path.split(function_path)
        function_name = function[:-4]
        is_vulnerable: bool = result.get('vuln')
        vulnerability: str = result.get('type')
        reason: str = result.get('reason')
        impact: int = result.get('impact')

        if check_duplicate_function(function_name):
            current_time: str = datetime.datetime.now().strftime("%Y-%m-%d-%H:%M:%S")
            function_name: str = f"{function_name}_{current_time}"

        # 스캔 결과를 DB에 저장
        new_result = Result(file_path=file_path, function=function_name, code=code, is_vulnerable=is_vulnerable,
                            vulnerability=vulnerability, reason=reason, impact=impact, further_learning=False, is_correct=True)
        db.session.add(new_result)
        db.session.commit()


def scan(file_path: str, function_path: str, is_deep: bool) -> json:
    # 취약점 스캔을 진행하는 함수
    function_paths: list[str] = [function_path]
    variables_path = parsing.extract_external_variables(file_path, function_paths)  # 변수 복원

    if is_deep:  # deep scan
        file_directory, filename = os.path.split(file_path)
        filename: str = filename[:-4] if filename.endswith('.php') else filename

        function_calls: list[str] = parsing.extract_function_calls(function_path)  # 함수 호출 추출
        function_paths += (parsing.extract_specific_function(filename, function_calls))  # 호출한 함수 경로 추출
        abs_function_paths: list[str] = [os.path.abspath(path) for path in function_paths]
        unique_function_paths: list[str] = list(OrderedDict.fromkeys(abs_function_paths))  # 함수 경로 중복 제거
        variables_path = parsing.extract_external_variables(file_path, unique_function_paths)  # 변수 복원

    result: json = check_sanitizer_in_file_upload(function_paths, variables_path)  # 취약점 스캐닝 진행

    return result


def deep_scan_wordpress(plugin_path: str, plugin_name: str) -> None:
    # Deep Scan을 수행하는 함수

    # PHP 파일 경로 추출
    php_file_paths: list[str] = file_utils.extract_php_file_paths(plugin_path)

    for path in php_file_paths:
        is_duplicate: bool = check_duplicate_file_path(path)
        file_path: str = ""

        if is_duplicate:
            current_time: str = datetime.datetime.now().strftime("%Y-%m-%d-%H:%M:%S")
            file_path: str = f"{path}_{current_time}"

        if file_path != "":
            new_file = File(plugin_name=plugin_name, file_path=file_path)
            db.session.add(new_file)
        else:
            new_file = File(plugin_name=plugin_name, file_path=path)
            db.session.add(new_file)

        upload_function_paths: list[str] = detect_file_upload(path)  # 파일 업로드 함수 추출

        for function_path in upload_function_paths:  # 취약점 스캐닝 진행
            result: json = scan(path, function_path, True)

            if file_path != "":
                save_result_to_db(file_path, function_path, result)  # 스캐닝 결과를 DB에 저장
            else:
                save_result_to_db(path, function_path, result)  # 스캐닝 결과를 DB에 저장

    delete_all_files_in_directory("services/php/")  # 스캔 과정 중에 사용하는 디렉터리 비우기


def scan_wordpress(plugin_path: str, plugin_name: str) -> None:
    # 일반 스캐닝을 진행하는 함수

    php_file_paths: list[str] = file_utils.extract_php_file_paths(plugin_path)

    for path in php_file_paths:
        is_duplicate: bool = check_duplicate_file_path(path)
        file_path: str = ""

        if is_duplicate:
            current_time: str = datetime.datetime.now().strftime("%Y-%m-%d-%H:%M:%S")
            file_path: str = f"{path}_{current_time}"

        if file_path != "":
            new_file = File(plugin_name=plugin_name, file_path=file_path)
            db.session.add(new_file)
        else:
            new_file = File(plugin_name=plugin_name, file_path=path)
            db.session.add(new_file)

        upload_function_paths: list[str] = detect_file_upload(path)  # 파일 업로드 함수 추출

        for function_path in upload_function_paths:
            result: json = scan(path, function_path, False)  # 취약점 스캐닝 진행

            if file_path != "":
                save_result_to_db(file_path, function_path, result)
            else:
                save_result_to_db(path, function_path, result)  # 스캐닝 결과를 DB에 저장

    delete_all_files_in_directory("services/php/")  # 스캔 과정 중에 사용하는 디렉터리 비우기


def main(plugin_path: str, deep_scan: bool) -> None:
    php_directory = os.path.join(os.path.dirname(__file__), '..', 'php')

    if not os.path.exists(php_directory):
        os.makedirs(php_directory)

    _, plugin_name = os.path.split(plugin_path)
    is_duplicate: bool = check_duplicate_plugin_name(plugin_name)  # 중복 체크 함수 호출

    if is_duplicate:
        # 현재 시간을 'YYYY-MM-DD-HH:MM' 형식으로 가져옴
        current_time: str = datetime.datetime.now().strftime("%Y-%m-%d-%H:%M:%S")
        plugin_name: str = f"{plugin_name}_{current_time}"

    new_scanning = Scanning(plugin_name=plugin_name)
    db.session.add(new_scanning)

    new_plugin = Plugin(plugin_name=plugin_name, plugin_path=plugin_path)
    db.session.add(new_plugin)

    if deep_scan:
        deep_scan_wordpress(plugin_path, plugin_name)
    else:
        scan_wordpress(plugin_path, plugin_name)

    db.session.commit()


def test_parsing(plugin_path: str):
    php_file_paths: list[str] = file_utils.extract_php_file_paths(plugin_path)

    for path in php_file_paths:
        function_paths: list[str] = parsing.extract_function(path)


def test_scan(file_path: str, function_path: str):
    function_paths: list[str] = [function_path]
    filename: str = os.path.basename(file_path.replace("\\", "/"))[:-4]
    function_calls: list[str] = parsing.extract_function_calls(function_path)
    function_paths += (parsing.extract_specific_function(filename, function_calls))
    abs_function_paths: list[str] = [os.path.abspath(path) for path in function_paths]
    unique_function_paths: list[str] = list(OrderedDict.fromkeys(abs_function_paths))
    variables_path = parsing.extract_external_variables(file_path, unique_function_paths)

    print(f'function_paths: {function_paths}')
    print(f'variable_path: {variables_path}')

    result = test(function_paths, variables_path)

    return result
