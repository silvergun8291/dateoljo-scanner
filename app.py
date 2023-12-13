import json
import subprocess
from collections import defaultdict

from celery import Celery
from flask import Flask, jsonify, request, make_response, render_template
from flask_cors import CORS
from flask_restx import Api, Resource, fields, reqparse, marshal
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError

db = SQLAlchemy()
from models import *

from dotenv import load_dotenv
import os
load_dotenv()


def check_php_installation():
    try:
        # 실행할 명령어
        command = ["php", "--version"]

        # subprocess를 사용하여 명령어 실행
        result = subprocess.run(command, capture_output=True, text=True)

        # 반환된 결과에서 PHP 버전 정보를 확인
        php_version_info = result.stdout.lower()

        # PHP 버전 정보에 "php"가 포함되어 있으면 PHP가 설치된 것으로 간주
        if "php" in php_version_info:
            print("PHP is installed.")
        else:
            print("PHP is not installed. Exiting.")
            exit(1)
    except:
        print("PHP is not installed. Exiting.")
        exit(1)



if os.environ.get("REDIS_URI") is None:
    REDIS_URI = 'redis://127.0.0.1:6379/0'
else:
    REDIS_URI = os.environ.get("REDIS_URI")

celery = Celery(
    __name__,
    broker=REDIS_URI,
    backend=REDIS_URI
    )

def create_app():
    import openai
    from sqlalchemy import func
    from flask_migrate import Migrate
    from dateutil.relativedelta import relativedelta
    import prompts
    from tasks import async_scan
    from celery.result import AsyncResult
    app = Flask(__name__)
    celery.conf.update(app.config)
    CORS(app)
    
    if os.environ.get("SQLALCHEMY_DATABASE_URI") is None:
        SQL_URI = 'postgresql://postgres:postgres@localhost:5432/scandb'
        app.config['SQLALCHEMY_DATABASE_URI'] = SQL_URI
    else:
        SQL_URI = os.environ.get("SQLALCHEMY_DATABASE_URI")
        app.config['SQLALCHEMY_DATABASE_URI'] = SQL_URI
    print(SQL_URI)

    # Your app configuration goes here
     

    # Initialize SQLAlchemy with your Flask app
    db.init_app(app)
    migrate = Migrate(app, db)

    # The rest of your app setup goes here
    with app.app_context():
        db.create_all()
        if not Prompt.query.first():
            default_prompt = Prompt(
                upload_func_classifier=prompts.upload_func_classifier,
                upload_vuln_detection=prompts.upload_vuln_detection,
                sql_func_classifier=prompts.sql_func_classifier,
                sql_vuln_detection=prompts.sql_vuln_detection
            )
            db.session.add(default_prompt)
            db.session.commit()

    api = Api(app, version='1.0', title='Dateoljo Scanner API', description='php Vulnerability Scanner API', doc="/")
    settings_ns = api.namespace('api/settings', description='Settings operations')
    apiModel_settings = api.model('설정 저장 API 모델', {
        'api_key': fields.String(description='API 키'),
        'model': fields.String(description='LLM 이름'),
        'report_storage_location': fields.String(description='보고서 저장 위치'),
        'further_learning': fields.Boolean(description='추가 학습 기능 켜기/끄기')
    })

    apiModel_scanning = api.model('스캐닝 요청 API 모델', {
        'plugin_path': fields.String(required=True, description='Scanning path'),
        'deep_scan': fields.Boolean(required=True, description='Deep Scanning, True or False')
    })

    apiModel_prompt = api.model('Prompt', {
            'upload_func_classifier': fields.String,
            'upload_vuln_detection': fields.String,
            'sql_func_classifier': fields.String,
            'sql_vuln_detection': fields.String,
        })
    
    alias_model = api.model('Alias', {
    'model_name': fields.String(required=True, description='The LLM model name'),
    'alias_name': fields.String(required=True, description='The alias for the LLM model'),
    })

    @app.route('/dashboard')
    def web_dashboard():
        return render_template('dashboard.html')

    @app.route('/learning')
    def web_learning():
        return render_template('learning.html')

    @app.route('/result')
    def web_results():
        return render_template('result.html')

    @app.route('/code')
    def web_code():
        return render_template('code.html')

    @app.route('/scanning')
    def web_scanning():
        return render_template('scanning.html')

    @app.route('/settings')
    def web_settings():
        return render_template('settings.html')

    @app.route('/storage')
    def web_storage():
        return render_template('storage.html')

    @app.route('/dataset')
    def web_dataset():
        return render_template('dataset.html')

    @app.route('/prompt')
    def web_prompt():
        return render_template('prompt.html')

    @app.route('/model')
    def web_model():
        return render_template('model.html')
    
    # @api.route('/api/vul-scan')
    # class api_scanning(Resource):
    #     @api.expect(apiModel_scanning)
    #     def post(self):
    #         from services.scanner import scanning

    #         '''
    #         스캐닝 실행
    #         '''
    #         data = request.get_json()
    #         plugin_path: str = data.get('plugin_path')
    #         deep_scan: bool = data.get('deep_scan')
    #         result = scanning.main(plugin_path, deep_scan)
    #         # print(result)
    #         return make_response(jsonify(result))

    @api.route('/api/scan')
    class api_scanning(Resource):
        @api.expect(apiModel_scanning)
        def post(self):
            data = request.get_json()
            plugin_path = data.get('plugin_path')
            deep_scan = data.get('deep_scan')

            # 비동기로 Celery 작업 실행
            result = async_scan.delay(plugin_path, deep_scan)

            # 작업 ID 또는 결과를 클라이언트에 반환
            return make_response(jsonify({"task_id": result.id}), 202)
    
    @api.route('/api/task/<task_id>')
    class TaskStatus(Resource):
        def get(self, task_id):
            result = AsyncResult(task_id, app=celery)
            print(result)

            if result.ready():
                # 작업이 완료되었을 때
                response = {
                    'status': 'COMPLETED',
                    'result': result.result
                }
            elif result.failed():
                # 작업이 실패했을 때
                response = {
                    'status': 'FAILED',
                    'traceback': result.traceback
                }
            else:
                # 작업이 진행 중일 때
                response = {
                    'status': 'PENDING',
                    'info': 'In progress...'
                }

            return response

    @settings_ns.route('')
    class api_settings(Resource):
        def get(self):
            '''
            설정값 로드
            '''
            # 확인하려는 ID
            id_to_check = 1

            existing_setting = Setting.query.filter_by(id=id_to_check).first()

            if not existing_setting:
                return jsonify({'error': 'Settings not found'}), 404

            # 설정 정보를 JSON 형식으로 반환
            settings_data = {
                'api_key': existing_setting.api_key,
                'model': existing_setting.model,
                'report_storage_location': existing_setting.report_storage_location,
                'further_learning': existing_setting.further_learning
            }
            return make_response(jsonify(settings_data), 200)

        @api.expect(apiModel_settings)
        def post(self):
            '''
            설정값 저장
            '''

            data = request.get_json()

            # 확인하려는 ID
            id_to_check = 1

            existing_setting = Setting.query.filter_by(id=id_to_check).first()

            if not existing_setting:
                # 존재하지 않으면 새로 생성
                new_setting = Setting(id=id_to_check)
                db.session.add(new_setting)
                existing_setting = new_setting  # 새로 생성된 레코드를 existing_setting에 할당

            # API Key이 전달되면 업데이트
            if 'api_key' in data and data['api_key']:
                existing_setting.api_key = data['api_key']

            # 모델명이 전달되면 업데이트
            if 'model' in data and data['model']:
                existing_setting.model = data['model']

            # 보고서 저장 위치가 전달되면 업데이트
            if 'report_storage_location' in data and data['report_storage_location']:
                existing_setting.report_storage_location = data['report_storage_location']

            # 추가 학습 기능이 전달되면 업데이트
            if 'further_learning' in data:
                existing_setting.further_learning = data['further_learning']
            
            # Prompt 전달 시 업데이트
            if 'file_upload_prompt' in data and data['file_upload_prompt']:
                existing_setting.file_upload_prompt = data['file_upload_prompt']
            if 'sql_injection_prompt' in data and data['sql_injection_prompt']:
                existing_setting.sql_injection_prompt = data['sql_injection_prompt']

            try:
                db.session.commit()
                return make_response(jsonify({'message': 'Settings stored or updated successfully'}), 200)
            except IntegrityError:
                db.session.rollback()
                return make_response(jsonify({'error': 'IntegrityError - Duplicate entry'}), 400)

    # @api.route('/api/save_settings', methods=['POST'])
    # class apiSettings(Resource):
    #     @api.marshal_with(settings_model, envelope='resource')

    # @api.route('/php_check')
    # class api_php_check(Resource):
    #     def get(self):
    #         '''
    #         php 설치 여부 확인 API
    #         '''
    #         try:
    #             # PHP 스크립트 실행
    #             subprocess.run(['php', '-r', 'echo "PHP is installed and running";'], check=True)

    #             # PHP가 정상적으로 실행되었다면 해당 메시지를 JSON 형태로 반환
    #             return make_response(jsonify({'php_installed': True, 'message': 'PHP is installed and running'}), 200)

    #         except:
    #             # PHP 스크립트 실행 중 에러가 발생하면 PHP가 설치되지 않았다고 판단
    #             return make_response(jsonify({'php_installed': False, 'message': 'PHP is not installed'}), 200)

    # @api.route('/results')
    # class api_results(Resource):
    #     def get(self):
    #         '''
    #         results 로드
    #         '''
    #         results = Result.query.all()
    #         result_list = []

    #         for result in results:
    #             result_data = {
    #                 'id': result.id,
    #                 'file_path': result.file_path,
    #                 'function': result.function,
    #                 'code': result.code,
    #                 'is_vulnerable': result.is_vulnerable,
    #                 'vulnerability': result.vulnerability,
    #                 'reason': result.reason,
    #                 'impact': result.impact,
    #                 'further_learning': result.further_learning,
    #                 'is_correct': result.is_correct,
    #                 'created_at': result.created_at.isoformat()  # ISO 포맷으로 변환
    #             }
    #             result_list.append(result_data)

    #         return make_response(jsonify(result_list), 200)

    # @api.route('/api/test/dummy/results')
    # class DummyApiPostResults(Resource):
    #     def post(self):
    #         '''
    #         테스트용 Result 더미 생성 API
    #         '''
    #         try:
    #             # 더미 데이터 생성
    #             dummy_data = {
    #                 'file_path': 'dummy_file_path',
    #                 'function': 'dummy_function',
    #                 'code': 'dummy_code',
    #                 'is_vulnerable': True,
    #                 'vulnerability': 'dummy_vulnerability',
    #                 'reason': 'dummy_reason',
    #                 'impact': 1,
    #                 'further_learning': False,
    #                 'is_correct': True,
    #                 "created_at": datetime(2023, 6, 1, 12, 33, 45)
    #                 # 'created_at'은 기본값인 현재 날짜 및 시간 사용
    #             }

    #             # 더미 데이터를 이용하여 Result 객체 생성 및 추가
    #             result = Result(**dummy_data)
    #             db.session.add(result)

    #             # 변경사항을 데이터베이스에 반영
    #             db.session.commit()

    #             return {'message': 'Dummy data added successfully.'}, 201
    #         except Exception as e:
    #             # 예외가 발생하면 롤백하고 오류 응답을 반환
    #             db.session.rollback()
    #             return {'error': str(e)}, 500

    # @api.route('/old/results2')
    # class api_results2(Resource):
    #     @api.doc(params={'plugin_name': 'Name of the plugin', 'order_by': 'Order results by "impact" or "vulnerability" or "None"'})
    #     def get(self):
    #         """
    #         스캔 결과 로드 2
    #         """
    #         abc = scanning_result.get_scan_results(request.args.get('plugin_name'), request.args.get('order_by'))
    #         print(abc)
    #         return make_response(abc)

    # @api.route('/old/results3')
    # class api_results3(Resource):
    #     @api.doc(params={'plugin_name': 'Name of the plugin',})
    #     def get(self):
    #         """
    #         스캔 결과 로드 3 (취약한 경우만)
    #         """
    #         return make_response(scanning_result.get_scan_results_vulnerable(request.args.get('plugin_name')))

    @api.route('/api/results')
    class ResultResource(Resource):
        @api.doc(params={
            'function': 'Filter(ilike) results by function',
            'file_path': 'Filter(ilike) results by file_path',
            # 'sort_by_function': 'Sort results by function (asc or desc)',
            # 'sort_by_file_path': 'Sort results by file_path (asc or desc)',
            'sort_by_created_at': 'Sort results by created_at (asc or desc)',
            'sort_by_impact': 'Sort results by impact (asc or desc)',
            'sort_by_vulnerability': 'Sort results by vulnerability (asc or desc)',
            'filter_by_vulnerability': 'Filter(==) results by vulnerability',
            'filter_by_function': 'Filter(==) results by function',
            'is_vulnerable': 'Filter results by vulnerability status (true or false)',
            'recent': 'Whether to load only recent scanning data (true or false)',
            'plugin_name': 'Filter(==) results by plugin_name',
            'further_learning': 'Filter results by further_learning (true or false)'
            
        })
        def get(self):
            # 파라미터 설정
            parser = reqparse.RequestParser()
            parser.add_argument('function', type=str, help='Filter results by function')
            parser.add_argument('file_path', type=str, help='Filter results by file_path')
            # parser.add_argument('sort_by_function', type=str, help='Sort results by function (asc or desc)')
            # parser.add_argument('sort_by_file_path', type=str, help='Sort results by file_path (asc or desc)')
            parser.add_argument('sort_by_created_at', type=str, help='Sort results by created_at (asc or desc)')
            parser.add_argument('sort_by_vulnerability', type=str, help='Sort results by vulnerability (asc or desc)')
            parser.add_argument('is_vulnerable', type=str, help='Filter results by vulnerability status (true or false)')
            parser.add_argument('filter_by_vulnerability', type=str, help='Filter results by vulnerability')
            parser.add_argument('filter_by_function', type=str, help='Filter results by vulnerability')
            parser.add_argument('sort_by_impact', type=str, help='Sort results by impact (asc or desc)')
            parser.add_argument('recent', type=str, help='Whether to load only recent scanning data (true or false)')
            parser.add_argument('plugin_name', type=str, help='Filter results by plugin_name')
            parser.add_argument('further_learning', type=str, help='Filter results by further_learning (true or false)')
            args = parser.parse_args()

            query = Result.query
            # 기본 정렬 (최근 순서로)
            query = query.order_by(Result.created_at.desc())

            if args.get('recent') and args.get('recent').lower() == 'true':
                # 가장 마지막 plugin 테이블의 created_at 조회
                latest_plugin_created_at = db.session.query(func.max(Plugin.created_at)).scalar()

                if latest_plugin_created_at:
                    # plugin 테이블의 가장 마지막 created_at 이후의 결과만 반환
                    query = query.filter(Result.created_at > latest_plugin_created_at)

            if args['plugin_name']:
                # Result와 File 테이블을 file_path로 조인
                query = query.join(File, Result.file_path == File.file_path)
                # 플러그인 이름 필터링
                query = query.filter(File.plugin_name.ilike(f"%{args['plugin_name']}%"))

            if args['function']:
                query = query.filter(Result.function.ilike(f"%{args['function']}%"))
            if args['file_path']:
                query = query.filter(Result.file_path.ilike(f"%{args['file_path']}%"))
            if args.get('is_vulnerable'):
                if args.get('is_vulnerable', '').lower() == 'true':
                    query = query.filter(Result.is_vulnerable.is_(True))
                elif args.get('is_vulnerable', '').lower() == 'false':
                    query = query.filter(Result.is_vulnerable.is_(False))
            # if args['vulnerability']:
            #     query = query.filter(Result.vulnerability.ilike(f"%{args['vulnerability']}%"))
            if args['filter_by_vulnerability']:
                query = query.filter(Result.vulnerability == args['filter_by_vulnerability']) # 특정 취약점만 보기 (완전히 같아야 함)
            if args['filter_by_function']:
                query = query.filter(Result.function == args['filter_by_function']) # 특정 함수만 보기 (완전히 같아야 함)
            if args.get('further_learning'):
                if args.get('further_learning', '').lower() == 'true':
                    query = query.filter(Result.further_learning.is_(True))
                elif args.get('further_learning', '').lower() == 'false':
                    query = query.filter(Result.further_learning.is_(False))



            # 정렬 조건 설정
            # if args['sort_by_function'] == 'asc':
            #     query = query.order_by(Result.function.asc())
            # elif args['sort_by_function'] == 'desc':
            #     query = query.order_by(Result.function.desc())
            # if args['sort_by_file_path'] == 'asc':
            #     query = query.order_by(Result.file_path.asc())
            # elif args['sort_by_file_path'] == 'desc':
            #     query = query.order_by(Result.file_path.desc())

            if args['sort_by_created_at'] == 'asc':
                query = query.order_by(Result.created_at.asc())
            elif args['sort_by_created_at'] == 'desc':
                query = query.order_by(Result.created_at.desc())

            if args['sort_by_vulnerability'] == 'asc':
                query = query.order_by(Result.vulnerability.asc())
            elif args['sort_by_vulnerability'] == 'desc':
                query = query.order_by(Result.vulnerability.desc())

            if args['sort_by_impact'] == 'asc':
                query = query.order_by(Result.impact.asc())
            elif args['sort_by_impact'] == 'desc':
                query = query.order_by(Result.impact.desc())

            # 결과를 JSON 형태로 반환 (plugin_name 기준으로 그룹화)
            result_dict_by_plugin = defaultdict(list)

            for result in query.all():
                file = File.query.filter_by(file_path=result.file_path).first()
                plugin_name = file.plugin_name if file else None
                result_dict = {
                    'id': result.id,
                    'file_path': result.file_path,
                    'function': result.function,
                    'code': result.code,
                    'is_vulnerable': result.is_vulnerable,
                    'vulnerability': result.vulnerability,
                    'reason': result.reason,
                    'impact': result.impact,
                    'further_learning': result.further_learning,
                    'is_correct': result.is_correct,
                    'false_positive_reason': result.false_positive_reason,
                    'created_at': result.created_at.strftime('%Y-%m-%dT%H:%M:%S'),
                }

                result_dict_by_plugin[plugin_name].append(result_dict)

            # Convert defaultdict to a regular dictionary before sending the response
            result_by_plugin_list = [{k: v} for k, v in result_dict_by_plugin.items()]

            return make_response(jsonify({'results_by_plugin': result_by_plugin_list}), 200)


        @api.doc(description='Delete results by IDs')
        @api.expect(api.model('ResultDeleteInput', {
            'ids': fields.List(fields.Integer, required=True, description='Delete results by IDs')
        }))
        def delete(self):
            '''
            Delete results by IDs
            '''
            parser = reqparse.RequestParser()
            parser.add_argument('ids', type=list, location='json', required=True, help='Delete results by IDs')
            try:
                # 클라이언트로부터 받은 ID 리스트
                ids = request.json.get('ids', [])

                if not ids:
                    return make_response(jsonify({'message': 'No IDs provided for deletion.'}), 400)

                # 주어진 ID들에 해당하는 결과 삭제
                results = Result.query.filter(Result.id.in_(ids)).all()

                if not results:
                    return make_response(jsonify({'message': 'No data found with the provided IDs.'}), 404)

                for result in results:
                    db.session.delete(result)

                # 변경사항을 데이터베이스에 반영
                db.session.commit()

                return make_response(jsonify({'message': f'Results with IDs {", ".join(map(str, ids))} deleted successfully.'}), 200)
            except Exception as e:
                # 예외가 발생하면 롤백하고 오류 응답을 반환
                db.session.rollback()
                return make_response(jsonify({'error': str(e)}), 500)

    @api.route('/api/results/<int:result_id>')
    class UpdateResultResource(Resource):
        @api.doc(description='Update is_correct and false_positive_reason for a result by ID')
        @api.expect(api.model('UpdateResultInput', {
            'is_correct': fields.Boolean(description='Updated correct status'),
            'false_positive_reason': fields.String(description='Reason for false positive (if is_correct is false)')
        }))
        def put(self, result_id):
            # 파라미터 설정
            args = api.payload

            # 해당 ID의 결과 찾기
            result = Result.query.get(result_id)

            if result:
                # is_correct 갱신
                result.is_correct = args.get('is_correct')

                if not result.is_correct:
                    # is_correct가 false일 때만 false_positive_reason 갱신
                    result.false_positive_reason = args.get('false_positive_reason')

                # 데이터베이스에 반영
                db.session.commit()

                # 결과를 JSON 형태로 반환
                result_dict = {
                    'id': result.id,
                    'file_path': result.file_path,
                    'function': result.function,
                    'code': result.code,
                    'is_vulnerable': result.is_vulnerable,
                    'vulnerability': result.vulnerability,
                    'reason': result.reason,
                    'impact': result.impact,
                    'further_learning': result.further_learning,
                    'is_correct': result.is_correct,
                    'false_positive_reason': result.false_positive_reason,
                    'created_at': result.created_at.strftime('%Y-%m-%dT%H:%M:%S')  # Format datetime as string
                }

                return make_response(jsonify({'result': result_dict}), 200)
            else:
                return make_response(jsonify({'error': f'Result with ID {result_id} not found'}), 404)

    # @api.route('/datasets')
    # class api_datasets_search(Resource):
    #     @api.doc(params={'function_name': '검색할 함수명'})
    #     def get(self):
    #         '''
    #         Dataset 로드
    #         '''
    #         return make_response(manage_dataset.search_with_function_name(request.args.get('function_name')))

    # 데이터셋 목록 및 생성을 다루는 리소스
    @api.route('/api/datasets')
    class DatasetResource(Resource):
        dataset_input = api.model('DatasetInput', {
            'plugin_name': fields.String(required=True, description='Plugin name'),
            'function_name': fields.String(required=True, description='Function name'),
            'code': fields.String(required=True, description='JSON data'),
            'jsonl_data': fields.String(required=True, description='JSONL data')
        })

        @api.doc(params={'sort_by_created_at': 'Sort datasets by created_at (asc or desc)'})
        def get(self):
            # 파라미터 설정
            parser = reqparse.RequestParser()
            parser.add_argument('sort_by_created_at', type=str, help='Sort datasets by created_at (asc or desc)')
            args = parser.parse_args()

            # 정렬 조건 설정
            if args['sort_by_created_at'] == 'asc':
                datasets = Dataset.query.order_by(Dataset.created_at.asc()).all()
            elif args['sort_by_created_at'] == 'desc':
                datasets = Dataset.query.order_by(Dataset.created_at.desc()).all()
            else:
                datasets = Dataset.query.all()

            # 결과를 JSON 형태로 반환
            dataset_list = []
            for dataset in datasets:
                dataset_dict = {
                    'id': dataset.id,
                    'plugin_name': dataset.plugin_name,
                    'function_name': dataset.function_name,
                    'code': dataset.code,
                    'jsonl_data': dataset.jsonl_data,
                    'reason': dataset.reason,
                    'created_at': dataset.created_at.strftime('%Y-%m-%dT%H:%M:%S')  # Format datetime as string
                }
                dataset_list.append(dataset_dict)

            return make_response(jsonify(dataset_list))

        @api.doc(description='Create a new dataset')
        @api.expect(dataset_input)
        def post(self):
            # 파라미터 설정
            args = api.payload

            # 새로운 데이터셋 생성
            new_dataset = Dataset(
                plugin_name=args['plugin_name'],
                function_name=args['function_name'],
                code=args['code'],
                jsonl_data=args['jsonl_data'],
                reason=args['reason']
            )

            # 데이터베이스에 추가 및 저장
            db.session.add(new_dataset)
            db.session.commit()

            # 결과를 JSON 형태로 반환
            dataset_dict = {
                'id': new_dataset.id,
                'plugin_name': new_dataset.plugin_name,
                'function_name': new_dataset.function_name,
                'code': new_dataset.code,
                'jsonl_data': new_dataset.jsonl_data,
                'reason': new_dataset.reason,
                'created_at': new_dataset.created_at.strftime('%Y-%m-%dT%H:%M:%S')  # Format datetime as string
            }

            return make_response(jsonify({'dataset': dataset_dict}), 201)  # 201 Created 상태 코드
        
        @api.doc(description='Delete datasets by IDs')
        @api.expect(api.model('DatasetDeleteInput', {
            'ids': fields.List(fields.Integer, required=True, description='List of dataset IDs to delete')
        }))
        def delete(self):
            '''
            Delete datasets by IDs
            '''
            parser = reqparse.RequestParser()
            parser.add_argument('ids', type=list, location='json', required=True, help='List of IDs to delete')
            try:
                # 클라이언트로부터 받은 ID 리스트
                ids = request.json.get('ids', [])

                if not ids:
                    return make_response(jsonify({'message': 'No IDs provided for deletion.'}), 400)

                # 주어진 ID들에 해당하는 결과 삭제
                datasets = Dataset.query.filter(Dataset.id.in_(ids)).all()

                if not datasets:
                    return make_response(jsonify({'message': 'No data found with the provided IDs.'}), 404)

                for dataset in datasets:
                    db.session.delete(dataset)

                # 변경사항을 데이터베이스에 반영
                db.session.commit()

                return make_response(jsonify({'message': f'Data with IDs {", ".join(map(str, ids))} deleted successfully.'}), 200)
            except Exception as e:
                # 예외가 발생하면 롤백하고 오류 응답을 반환
                db.session.rollback()
                return make_response(jsonify({'error': str(e)}), 500)


    @api.route('/api/openai/models')
    class api_model_list(Resource):
        def get(self):
            '''
            사용 가능한 OpenAI 모델 리스트 로드
            '''
            settings = Setting.query.first()
            api_key = settings.api_key
            openai.api_key = api_key
            model_list = openai.Model.list()
            # print(model_list)
            ids = [item["id"] for item in model_list["data"]]
            # print(ids)
            filtered_ids = [model_id for model_id in ids if model_id.startswith("gpt") or model_id.startswith("ft")]
            print(filtered_ids)
            return make_response(jsonify(filtered_ids), 200)


    @api.route('/api/openai/finetune')
    class FinetuneResource(Resource):
        apiModel_finetune = api.model('FinetuneInput', {
            'model': fields.String(required=True, description='파인튜닝 베이스 모델'),
            'results_ids': fields.List(fields.Integer, required=True, description='Results의 id 리스트')
        })

        @api.doc(params={'sort_by_created_at': 'Sort datasets by created_at (asc or desc)'})
        def get(self):
            '''
            Finetune 진행 상황 / 결과 확인
            '''
            settings = Setting.query.first()
            api_key = settings.api_key
            openai.api_key = api_key
            return make_response(openai.FineTuningJob.list(limit=10))

        @api.expect(apiModel_finetune)
        def post(self):
            '''
            results_ids에 대한 Finetune 실행 / Dataset DB 삽입
            '''

            data = request.get_json()
            llm_model = data.get('model')
            results_ids = data.get('results_ids')

            if results_ids is None:
                return make_response(jsonify({'error': 'results_ids is missing or None'}), 400)

            # 현재 시간을 기반으로한 타임스탬프 생성
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")

            # 결과 데이터 생성
            result_data_list = []

            for results_id in results_ids:
                result_data = Result.query.get(results_id)
                file_data = db.session.query(File.plugin_name).filter_by(file_path=result_data.file_path).first()

                dataset = Dataset(
                    plugin_name=file_data.plugin_name,
                    code=result_data.code,
                    function_name=result_data.function,
                    created_at=result_data.created_at,
                    further_learning=True,
                    vulnerability=result_data.vulnerability,
                    reason=result_data.false_positive_reason
                )
                db.session.add(dataset)

                # 결과 데이터 생성
                if result_data.is_correct is None:
                    return make_response("Invalid Dataset", 400)
                else:
                    if result_data.is_correct:
                        result_content = f"{{\"vuln\": {str(result_data.is_vulnerable and result_data.is_correct).lower()}, \"type\": \"{result_data.vulnerability}\"}}"
                    else:
                        result_content = f"{{\"vuln\": {str(result_data.is_vulnerable and result_data.is_correct).lower()}, \"type\": \"{result_data.vulnerability}\", \"reason\": \"{result_data.false_positive_reason}\"}}"

                result_data_json = {
                    "messages": [
                        {"role": "system", "content": "You're a senior information security professional doing code reviews. Always answer in JSON only."},
                        {"role": "user", "content": result_data.code},
                        {"role": "assistant", "content": result_content}
                    ]
                }
                json_data = json.dumps(result_data_json)
                result_data_list.append(json_data)

                # Dataset 모델의 jsonl_data에도 데이터 저장
                dataset.jsonl_data = json_data

                # Result 데이터의 further_learning을 True로 기록
                result_data.further_learning = True

            db.session.commit()

            # 결과 데이터를 JSONL 파일에 저장
            file_path = f"./datasets/dataset_{timestamp}.jsonl"
            with open(file_path, 'w', encoding='utf-8') as file:
                for result_data_json in result_data_list:
                    file.write(result_data_json + '\n')

            



            settings = Setting.query.first()
            api_key = settings.api_key
            openai.api_key = api_key

            print(llm_model)
            file_create = openai.File.create(
                file=open(f"./datasets/dataset_{timestamp}.jsonl", "rb"),
                purpose="fine-tune"
            )
            print(file_create)
            finetune_job = openai.FineTuningJob.create(
                training_file=file_create.get("id"),
                model=llm_model,
                suffix=timestamp
            )
            print(finetune_job)


            return make_response(jsonify(finetune_job), 200)

    @api.route('/api/stat/usage/<int:year>')
    class ScannerUsageByMonth(Resource):
        def get(self, year):
            # 'year'에 해당하는 년도의 각 달별로 스캐너 사용 횟수 제공
            result = db.session.query(func.extract('month', Scanning.created_at).label('month'),
                                    func.count(Scanning.plugin_name).label('usage_count')) \
                .filter(func.extract('year', Scanning.created_at) == year) \
                .group_by(func.extract('month', Scanning.created_at)).all()

            return make_response(jsonify([{'month': row[0], 'usage_count': row[1]} for row in result]), 200)

    @api.route('/api/stat/vuln')
    class VulnerabilitiesByMonth(Resource):
        def get(self):
            end_date = datetime.now()
            start_date = end_date - relativedelta(months=6)
            start_date = start_date.replace(day=1)

            query = db.session.query(
                    func.extract('year', Result.created_at).label('year'),
                    func.extract('month', Result.created_at).label('month'),
                    func.coalesce(func.count(Result.id), 0).label('vulnerability_count')
                ) \
                .filter(Result.created_at >= start_date, Result.created_at <= end_date) \
                .group_by(func.extract('year', Result.created_at), func.extract('month', Result.created_at)).all()

            response_data = []
            for year in range(start_date.year, end_date.year + 1):
                for month in range(1, 13):
                    result_entry = next((row for row in query if row[0] == year and row[1] == month), None)
                    if result_entry is not None:
                        response_data.append({'year': year, 'month': month, 'vulnerability_count': result_entry[2]})
                    else:
                        response_data.append({'year': year, 'month': month, 'vulnerability_count': 0})

            # 최근 6개월 이내의 데이터만 필터링
            response_data = [data for data in response_data if datetime(data['year'], data['month'], 1) >= start_date]

            return make_response(jsonify(response_data), 200)
    
    # @api.route('/accuracy')
    # class AccuracyResource(Resource):
    #     def get(self):
    #         # Calculate the date 7 months ago from today
    #         current_date = datetime.now().replace(day=1)  # Set the day to 1 to get the first day of the current month
    #         seven_months_ago = current_date - timedelta(days=7 * 30)

    #         # Query correct counts for each month in the last 7 months
    #         monthly_accuracy = []
    #         for i in range(7):
    #             # Calculate the first and last day of the current month
    #             first_day = seven_months_ago.replace(day=1)
    #             last_day = date(seven_months_ago.year, seven_months_ago.month, calendar.monthrange(seven_months_ago.year, seven_months_ago.month)[1])

    #             correct_count = Result.query.filter(
    #                 Result.is_correct == True,
    #                 Result.created_at >= first_day,
    #                 Result.created_at <= last_day
    #             ).count()

    #             total_count = Result.query.filter(
    #                 Result.is_correct.isnot(None),
    #                 Result.created_at >= first_day,
    #                 Result.created_at <= last_day
    #             ).count()

    #             accuracy = correct_count / total_count if total_count > 0 else 0.0

    #             monthly_accuracy.append({'start_date': first_day.strftime('%Y-%m-%d'), 'end_date': last_day.strftime('%Y-%m-%d'), 'accuracy': accuracy})

    #             # Move to the previous month
    #             seven_months_ago = first_day - timedelta(days=1)

    #         # Reverse the list to have the results in chronological order
    #         monthly_accuracy.reverse()

    #         # Use jsonify to handle datetime serialization
    #         return jsonify({'monthly_accuracy': monthly_accuracy})
        
    # @api.route('/api/stat/acc')
    # class AccuracyByMonth(Resource):
    #     def get(self):
    #         end_date = datetime.now()
    #         start_date = end_date - relativedelta(months=6)
    #         start_date = start_date.replace(day=1)

    #         query = db.session.query(
    #                 func.extract('year', Result.created_at).label('year'),
    #                 func.extract('month', Result.created_at).label('month'),
    #                 func.coalesce(func.count(Result.id), 0).label('vulnerability_count')
    #             ) \
    #             .filter(Result.created_at >= start_date, Result.created_at <= end_date) \
    #             .group_by(func.extract('year', Result.created_at), func.extract('month', Result.created_at)).all()

    #         response_data = []
    #         for year in range(start_date.year, end_date.year + 1):
    #             for month in range(1, 13):
    #                 result_entry = next((row for row in query if row[0] == year and row[1] == month), None)
    #                 if result_entry is not None:
    #                     response_data.append({'year': year, 'month': month, 'vulnerability_count': result_entry[2]})
    #                 else:
    #                     response_data.append({'year': year, 'month': month, 'vulnerability_count': 0})

    #         # 최근 6개월 이내의 데이터만 필터링
    #         response_data = [data for data in response_data if datetime(data['year'], data['month'], 1) >= start_date]

    #         return make_response(jsonify(response_data), 200)
    




    @settings_ns.route('/prompts')
    class PromptsResource(Resource):
        def get(self):
            '''
            프롬프트 불러오기
            '''
            id_to_check = 1

            prompt_data = Prompt.query.filter_by(id=id_to_check).first()

            print(prompt_data)

            if prompt_data:
                prompt_dict = {
                    'upload_func_classifier': prompt_data.upload_func_classifier,
                    'upload_vuln_detection': prompt_data.upload_vuln_detection,
                    'sql_func_classifier': prompt_data.sql_func_classifier,
                    'sql_vuln_detection': prompt_data.sql_vuln_detection,
                }
                return jsonify(prompt_dict)
            else:
                return {'message': 'Prompt not found'}, 404


        @api.expect(apiModel_prompt)
        def put(self):
            '''
            프롬프트 업데이트
            '''
            # 프롬프트 업데이트
            prompt = Prompt.query.first()

            # 제공된 키에 대해서만 업데이트
            if 'upload_func_classifier' in api.payload:
                prompt.upload_func_classifier = api.payload['upload_func_classifier']
            if 'upload_vuln_detection' in api.payload:
                prompt.upload_vuln_detection = api.payload['upload_vuln_detection']
            if 'sql_func_classifier' in api.payload:
                prompt.sql_func_classifier = api.payload['sql_func_classifier']
            if 'sql_vuln_detection' in api.payload:
                prompt.sql_vuln_detection = api.payload['sql_vuln_detection']

            db.session.commit()

            serialized_prompt = marshal(prompt, apiModel_prompt)

            return jsonify(serialized_prompt)

        def post(self):
            '''
            프롬프트 기본값으로 복원
            '''
            id_to_restore = 1
            default_prompt = Prompt(
                upload_func_classifier=prompts.upload_func_classifier,
                upload_vuln_detection=prompts.upload_vuln_detection,
                sql_func_classifier=prompts.sql_func_classifier,
                sql_vuln_detection=prompts.sql_vuln_detection
            )
            prompt_to_restore = Prompt.query.filter_by(id=id_to_restore).first()

            if prompt_to_restore:
                # 기본값으로 복원
                prompt_to_restore.upload_func_classifier = default_prompt.upload_func_classifier
                prompt_to_restore.upload_vuln_detection = default_prompt.upload_vuln_detection
                prompt_to_restore.sql_func_classifier = default_prompt.sql_func_classifier
                prompt_to_restore.sql_vuln_detection = default_prompt.sql_vuln_detection
                db.session.commit()
                return {'message': 'The prompt has been restored to its default settings.'}
            else:
                # If the prompt with the specified ID is not found
                return {'message': 'DB Error'}, 404
            
    @api.route('/api/stat/accuracy')
    class AccuracyResource(Resource):
        def get(self):
            '''
            월별 정확도 데이터 반환
            '''
            # is_correct가 있는 것만 필터링
            filtered_results = Result.query.filter(Result.is_correct.isnot(None))

            # 달별로 나누어 정확도 계산
            monthly_accuracy = (
                filtered_results
                .group_by(func.to_char(Result.created_at, 'YYYY'), func.to_char(Result.created_at, 'MM'))
                .with_entities(
                    func.to_char(Result.created_at, 'YYYY').label('year'),
                    func.to_char(Result.created_at, 'MM').label('month'),
                    (func.sum(db.case({Result.is_correct: 1}, else_=0).cast(db.Float())) / func.count()).label('accuracy')
                )
            )

            # 반환 데이터
            results = []
            for accuracy in monthly_accuracy:
                results.append({
                    'year': accuracy.year,
                    'month': accuracy.month,
                    'accuracy': accuracy.accuracy
                })

            return make_response(jsonify(results), 200)
    
    @api.route('/api/openai/usage')
    class OpenaiUsageResource(Resource):
        def get(self):
            settings = Setting.query.first()
            api_key = settings.api_key
            openai.api_key = api_key
            r = openai.api_requestor.APIRequestor()
            resp = r.request("GET", '/dashboard/billing/usage?end_date=2023-11-30&start_date=2023-11-01')
            resp_object = resp[0]
            print(resp_object.data)
            return(jsonify(resp_object.data))
    

    

    alias_model = api.model('Alias', {
        'model_name': fields.String(required=True, description='OpenAI에서 불러온 LLM 실제 이름'),
        'alias_name': fields.String(required=True, description='LLM Alias')
    })

    @settings_ns.route('/models/alias')
    class AliasResource(Resource):
        @settings_ns.marshal_with(alias_model, as_list=True)
        def get(self):
            """전체 조회"""
            aliases = Alias.query.all()
            return aliases

        @settings_ns.expect(alias_model)
        @settings_ns.marshal_with(alias_model, code=201)
        def post(self):
            """저장 또는 업데이트"""
            data = request.json
            model_name = data['model_name']
            existing_alias = Alias.query.filter_by(model_name=model_name).first()

            if existing_alias:
                # 기존 값이 존재하는 경우 업데이트
                existing_alias.alias_name = data['alias_name']
                db.session.commit()
                return existing_alias, 200
            else:
                # 기존 값이 존재하지 않는 경우 저장
                new_alias = Alias(model_name=model_name, alias_name=data['alias_name'])
                db.session.add(new_alias)
                db.session.commit()
                return new_alias, 201


    return app


if __name__ == '__main__':
    check_php_installation()
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=False)

# @app.route('/api/results')
# def results():
#     try:
#         # JSON이 담긴 폴더
#         folder_path = '.\\scanning_result'

#         # 폴더 내의 모든 파일을 검색하고 JSON 파일을 필터링
#         json_files = [f for f in os.listdir(folder_path) if f.endswith('.json')]

#         # JSON 파일들의 내용을 저장할 리스트
#         all_json_data = []

#         # 각 JSON 파일을 읽어와 리스트에 추가
#         for json_file in json_files:
#             json_file_path = os.path.join(folder_path, json_file)
#             with open(json_file_path, 'r') as file:
#                 data = json.load(file)
#                 all_json_data.append({json_file: data})

#         # JSON 형태로 데이터 반환
#         return jsonify(all_json_data)

#     except Exception as e:
#         # 오류가 발생했을 때 예외 처리
#         return jsonify({'error': str(e)}), 500


