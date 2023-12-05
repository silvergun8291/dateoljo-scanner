import json

import tiktoken
from dotenv import load_dotenv
from langchain.chat_models import ChatOpenAI
from langchain.output_parsers import OutputFixingParser
from langchain.output_parsers import PydanticOutputParser
from langchain.prompts import ChatPromptTemplate
from app import db
from models import *

load_dotenv()

def get_token_length(question: str) -> int:
    encoding = tiktoken.encoding_for_model("ft:gpt-3.5-turbo-1106:personal:vulscan:8JJ4Yhtz")
    
    token_count = len(encoding.encode(question))

    return token_count


def ask_chat_gpt(prompt_path: str, function_path: str, scan_result: object) -> json:
    with open(function_path, "r", encoding='utf-8') as f:
        code: str = f.read()

    with open(prompt_path, "r", encoding='utf-8') as f:
        template: str = f.read()

    db_setting = Setting.query.filter_by(id=1).first()
    llm_model = db_setting.model

    chat_model = ChatOpenAI(model_name=llm_model, temperature=0.0, request_timeout=30)
    pydantic_parser = PydanticOutputParser(pydantic_object=scan_result)
    new_parser = OutputFixingParser.from_llm(parser=pydantic_parser, llm=chat_model)
    format_instructions = pydantic_parser.get_format_instructions()
    prompt = ChatPromptTemplate.from_template(template=template)
    prompt = prompt.format(input_code=code, format_instructions=format_instructions)
    # print("debug"+prompt)

    if get_token_length(prompt) <= 14000:
        result = chat_model.predict(prompt)
        try:
            print(json.loads(result))
        except json.JSONDecodeError:
            fixResult = new_parser.parse(result)
            print("jsondecodeerror from chatbot_util fixing...")
            print(fixResult)
            return fixResult
        return result
    else:
        print("token exceeded")
        print(prompt)
        print(get_token_length(prompt))
        return json.dumps({})


if __name__ == "main":
    pass
