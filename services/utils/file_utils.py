import fnmatch
import os


def extract_php_file_paths(path: str) -> list[str]:
    php_file_paths: list[str] = []

    exclude_patterns = ['*lib*', '*vendor*', '*snapshot*', '*node_modules*', '*dist*', '*build*', '.*', '*__MACOSX*', '*__pycache__*', '*assets*', '*css*', '*js*', '*img*', '*fonts*', '*template*']
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if not any(fnmatch.fnmatch(d, pattern) for pattern in exclude_patterns)]
        for file in files:
            if file.endswith(".php"):
                file_path: str = os.path.join(root, file)
                php_file_paths.append(file_path)

    return php_file_paths


if __name__ == '__main__':
    path: str = r'C:\Users\sv550\PycharmProjects\Wordpress-Scanner\wpvivid-backuprestore'
    php_file_paths: list[str] = extract_php_file_paths(path)

    for path in php_file_paths:
        print(path)
