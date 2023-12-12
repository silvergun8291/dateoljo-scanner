import json
import os

import tiktoken
from langchain.pydantic_v1 import BaseModel, Field

from models import Prompt
from ..utils import chatbot_utils
from app import db


class ScanResult(BaseModel):
    vuln: bool = Field(description="Whether a vulnerability exists")
    type: str = Field(description="Vulnerability type (e.g. Arbitrary File Upload)")
    # reason: str = Field(description="Explain how the vulnerability occurred")
    impact: int = Field(description="Returns the vulnerability impact as a number (Low=1, Medium=2, High=3)")


def get_token_length(question: str) -> int:
    encoding = tiktoken.encoding_for_model("ft:gpt-3.5-turbo-1106:personal:vulscan:8JJ4Yhtz")
    token_count = len(encoding.encode(question))

    print(f"토큰 수: {token_count}")
    return token_count


def delete_file_upload_and_variable(files_to_delete: list[str]) -> None:

    for file in files_to_delete:
        if os.path.exists(file):
            os.remove(file)
        else:
            print("Failed to delete " + file)


def check_sanitizer_in_file_upload(function_paths: list[str], variables_path: str) -> json:
    # prompt_path: str = "services/prompt/vulnerability.txt"
    target_file_path: str = "services/php/full_file_upload_code.php"
    function_paths.append(variables_path)

    files_to_delete: list[str] = [target_file_path, variables_path]

    for function_path in function_paths:
        if os.path.exists(function_path):
            with open(function_path, 'r', encoding='utf-8') as source_file:
                content = source_file.read()
            with open(target_file_path, 'a', encoding='utf-8') as target_file:
                target_file.write(content + '\n')
    
    prompt_data = Prompt.query.first()
    prompt = prompt_data.upload_vuln_detection

    completed = chatbot_utils.ask_chat_gpt(prompt, target_file_path, ScanResult)

    delete_file_upload_and_variable(files_to_delete)

    return completed


def test(function_paths: list[str], variables_path: str) -> str:
    prompt_path: str = "services/prompt/vulnerability.txt"
    target_file_path: str = "php/full_file_upload_code.php"
    function_paths.append(variables_path)

    for function_path in function_paths:
        if os.path.exists(function_path):
            with open(function_path, 'r', encoding='utf-8') as source_file:
                content = source_file.read()
            with open(target_file_path, 'a', encoding='utf-8') as target_file:
                target_file.write(content + '\n')

    read_content = ""

    if os.path.exists(target_file_path):
        with open(target_file_path, 'r', encoding='utf-8') as file:
            read_content = file.read()

    return read_content


if __name__ == "__main__":
    delete_file_upload_and_variable()
