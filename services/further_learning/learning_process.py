import os
import openai





    
def finetune_progress():
    return 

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


