import json

from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///scanner.db'
db = SQLAlchemy(app)

from models import Result, Dataset


def generate_json() -> json:
    results: list[list[str, json]] = []

    rows = Result.query.filter_by(further_learning=True).all()
    file = db.relationship('File', backref='results')

    for row in rows:
        plugin_name: str = row.file.plugin_name
        function: str = row.function
        code: str = row.code
        vulnerability: str = row.vulnerability
        is_correct: bool = row.is_correct

        if is_correct:
            is_vulnerable: bool = bool(row.is_vulnerable)
        else:
            is_vulnerable: bool = not bool(row.is_vulnerable)

        data = {
            "messages": [
                {"role": "system",
                 "content": "You're a senior information security professional doing code reviews. Always answer in JSON only."},
                {"role": "user", "content": code},
                {"role": "assistant", "content": json.dumps({"vuln": is_vulnerable, "type": vulnerability})}
            ]
        }

        json_data = json.dumps(data, indent=4)
        results.append([plugin_name, function, json_data])

    return results


def convert_json_to_jsonl(json_data: json):
    jsonl_data = json_data.replace("\n", "")

    return jsonl_data


def generate_dataset() -> None:
    datasets_json = generate_json()

    for dataset_json in datasets_json:
        plugin_name, function_name, dataset = dataset_json
        dataset_jsonl = convert_json_to_jsonl(dataset)
        new_dataset = Dataset(plugin_name=plugin_name, function_name=function_name, json_data=dataset, jsonl_data=dataset_jsonl)

        db.session.add(new_dataset)
    db.session.commit()


def change_is_correct(id: int, is_correct: bool) -> None:
    dataset = Dataset.query.get(id)

    if not is_correct:
        jsonl: str = dataset.jsonl
        if '"vuln": 1' in jsonl:
            jsonl = jsonl.replace('"vuln": 1', '"vuln": 0')
        elif '"vuln": 0' in jsonl:
            jsonl = jsonl.replace('"vuln": 0', '"vuln": 1')

    Dataset.query.filter(Dataset.id == id).update({Dataset.jsonl: jsonl})


def search_with_function_name(function_name: str) -> json:
    results = Dataset.query.filter(Dataset.function_name == function_name).all()

    results_dict = [result.to_dict() for result in results]
    results_json = jsonify(results_dict)

    return results_json


def test() -> None:
    is_correct_detection: bool = True
    result: json = {
        "function": "wctg_custom_child_theme_form",
        "vuln": "true",
        "type": "Arbitrary File Upload",
        "reason": "The file upload code is missing a sanitizer.",
        "file": ".\\src\\wp-child-theme-generator\\wp-custom-child\\wp-custom-child-form.php",
        "code": """
            function handle_file_upload($uploaded_file, $name, $size, $type, $error, $index = null, $content_range = null)
    {
        $file = new stdClass();
        $file->name = $this->get_file_name($name, $type, $index, $content_range);
        $file->size = $this->fix_integer_overflow(intval($size));
        $file->type = $type;
        if ($this->validate($uploaded_file, $file, $error, $index)) {
            $this->handle_form_data($file, $index);
            $upload_dir = $this->get_upload_path();
            if (!is_dir($upload_dir)) {
                mkdir($upload_dir, $this->options['mkdir_mode'], true);
            }
            $file_path = $this->get_upload_path($file->name);
            $append_file = $content_range && is_file($file_path) && $file->size > $this->get_file_size($file_path);
            if ($uploaded_file && is_uploaded_file($uploaded_file)) {
                // multipart/formdata uploads (POST method uploads)
                if ($append_file) {
                    file_put_contents($file_path, fopen($uploaded_file, 'r'), FILE_APPEND);
                } else {
                    move_uploaded_file($uploaded_file, $file_path);
                }
            } else {
                // Non-multipart uploads (PUT method support)
                file_put_contents($file_path, fopen('php://input', 'r'), $append_file ? FILE_APPEND : 0);
            }
            $file_size = $this->get_file_size($file_path, $append_file);
            if ($file_size === $file->size) {
                $file->url = $this->get_download_url($file->name);
                list($img_width, $img_height) = @getimagesize($file_path);
                if (is_int($img_width)) {
                    $this->handle_image_file($file_path, $file);
                }
            } else {
                $file->size = $file_size;
                if (!$content_range && $this->options['discard_aborted_uploads']) {
                    unlink($file_path);
                    $file->error = 'abort';
                }
            }
            $this->set_additional_file_properties($file);
        }
        return $file;
    }
            """
    }


if __name__ == "__main__":
    test()
