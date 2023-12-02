import os
import subprocess


def extract_function(file_path: str) -> list[str]:
    p = subprocess.run(['php', 'services/php_parser/parsing.php', file_path, 'extractFunctions'], stdout=subprocess.PIPE)

    if p.returncode != 0:
        print(f'Error(extract_function): {p.stderr}')
        return []

    directory: str = p.stdout.decode('utf-8')
    function_paths: list[str] = []

    for filename in os.listdir(directory):
        filepath: str = os.path.join(directory, filename)

        if os.path.isfile(filepath):
            function_paths.append(filepath)

    return function_paths


def extract_function_calls(function_path: str) -> list[str]:
    p = subprocess.run(['php', 'services/php_parser/parsing.php', function_path, 'extractFunctionCalls'], stdout=subprocess.PIPE)

    if p.returncode != 0:
        print(f'Error(extract_function_calls): {p.stderr}')
        return []

    filename: str = p.stdout.decode('utf-8')
    function_calls: list[str] = []

    if os.path.exists(filename):
        with open(filename, 'r', encoding='utf-8') as file:
            function_calls = [line.rstrip('\n') for line in file.readlines()]

    function_calls = list(dict.fromkeys(function_calls))

    return function_calls


def extract_specific_function(file_name: str, function_calls: list[str]) -> list[str]:
    function_paths: list[str] = []

    for function in function_calls:
        path: str = "php/" + file_name + "/" + function + ".php"
        function_paths.append(path)

    return function_paths


def extract_external_variables(file_path: str, function_paths: list[str]) -> str:
    var_path: str = 'services/php/variables.php'
    variables: str = ''

    with open(var_path, 'a', encoding='utf-8') as file:
        for path in function_paths:
            function_name = os.path.basename(path)[:-4]

            p = subprocess.run(['php', 'services/php_parser/parsing.php', file_path, 'extractExternalVariables', function_name], stdout=subprocess.PIPE)

            if p.returncode != 0:
                print(f'Error(extract_external_variables): {p.stderr}')
                return ""

            filename: str = p.stdout.decode('utf-8')

            if os.path.exists(filename):
                with open(filename, 'r', encoding='utf-8') as f:
                    variables = f.read()

            file.write(variables + '\n')

    return var_path


if __name__ == '__main__':
    path = r'D:\BoB\scanner_test\file_upload.php'
    function_paths = extract_function(path)

    for path in function_paths:
        print(path)
