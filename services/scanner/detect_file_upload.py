import json

import tiktoken
from langchain.pydantic_v1 import BaseModel, Field

from ..utils import chatbot_utils

from app import db
from models import Prompt


class ScanResult(BaseModel):
    function: str = Field(description="Name of the function where the vulnerability occurs")
    is_file_upload: bool = Field(description="Whether the code is capable of uploading files")
    # is_sql: bool = Field(description="Whether the code performs SQL query operations")

def get_token_length(question: str) -> int:
    encoding = tiktoken.encoding_for_model("ft:gpt-3.5-turbo-1106:personal:vulscan:8JJ4Yhtz")
    token_count = len(encoding.encode(question))

    print(f"토큰 수: {token_count}")
    return token_count


def find_is_file_upload(result_json: json) -> bool:
    check: str = 'is_file_upload'

    for key in result_json:
        if isinstance(result_json.get(key), dict):
            ret: bool = find_is_file_upload(result_json.get(key))
            if ret:
                return True
        elif key == check and result_json.get(check):
            return True
    return False


def detect_file_upload_feature(function_path: str) -> bool:
    # prompt_path: str = "services/prompt/file_upload.txt"

    prompt_data = Prompt.query.first()
    prompt = prompt_data.upload_func_classifier

    result = chatbot_utils.ask_chat_gpt(prompt, function_path, ScanResult)

    try:
        parsed_data: json = json.loads(result)
    except json.JSONDecodeError:
        return False

    return find_is_file_upload(parsed_data)
