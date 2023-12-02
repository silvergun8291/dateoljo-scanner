import os

import openai
from dotenv import load_dotenv

load_dotenv()
openai.api_key = os.environ["OPENAI_API_KEY"]

def finetune(api_key, llm_model):
    # openai.api_key = os.environ["OPENAI_API_KEY"]
    openai.api_key = api_key
    # llm_model = os.environ["LLM_MODEL"]
    print(llm_model)
    file_create = openai.File.create(
        file=open("./learning/dataset.jsonl", "rb"),
        purpose="fine-tune"
    )
    print(file_create)
    finetune_job = openai.FineTuningJob.create(
        training_file=file_create.get("id"), 
        model="gpt-3.5-turbo-1106",
        suffix="vulscan"
    )
    print(finetune_job)
    
def finetune_progress():
    openai.api_key = os.environ["OPENAI_API_KEY"]
    return openai.FineTuningJob.list(limit=10)

def model_list():
    model_list = openai.Model.list()
    # print(model_list)
    ids = [item["id"] for item in model_list["data"]]
    # print(ids)
    filtered_ids = [model_id for model_id in ids if model_id.startswith("gpt") or model_id.startswith("ft")]
    print(filtered_ids)
    return filtered_ids

# result = openai.FineTuningJob.create(
#   training_file="file-qtBwlnsRadO9gRiIb82b5AtI", 
#   model="gpt-3.5-turbo-1106",
#   suffix="vulscan"
# )


# model_list()
# finetune()


