function getPrompt() {
    const url = 'http://127.0.0.1:5000/api/settings/prompts';
    fetch(url)
        .then(response => response.json())
        .then(data => {
            document.getElementById('file-upload').placeholder = data.upload_func_classifier;
            document.getElementById('arbitrary-file-upload').placeholder = data.upload_vuln_detection;
            document.getElementById('sql-query').placeholder = data.sql_func_classifier;
            document.getElementById('sql-injection').placeholder = data.sql_vuln_detection;
        });
}

function saveFileUpload() {
    const fileUpload = document.getElementById('file-upload').value;
    const arbitraryFileUpload = document.getElementById('arbitrary-file-upload').value;

    let data = {
        upload_func_classifier: fileUpload,
        upload_vuln_detection: arbitraryFileUpload
    };

    const url = 'http://127.0.0.1:5000/api/settings/prompts'
    fetch(url, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
    })
        .then(response => response.json())
        .then(data => {
            console.log('Success:', data);
        })
        .catch((error) => {
            console.error('Error:', error);
        });
}

function saveSQLInjection() {
    const sqlQuery = document.getElementById('sql-query').value;
    const sqlInjection = document.getElementById('sql-injection').value;

    let data = {
        sql_func_classifier: sqlQuery,
        sql_vuln_detection: sqlInjection
    };

    const url = 'http://127.0.0.1:5000/api/settings/prompts'
    fetch(url, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
    })
        .then(response => response.json())
        .then(data => {
            console.log('Success:', data);
        })
        .catch((error) => {
            console.error('Error:', error);
        });
}

function reset() {
    const url = 'http://127.0.0.1:5000/api/settings/prompts';
    const data = {}; // POST 요청에 포함할 데이터

    fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
    })
        .then(response => response.json())
        .then(data => {
            // POST 요청에 대한 응답 처리
            console.log(data);
        })
        .catch(error => {
            // 오류 처리
            console.error('Error:', error);
        });

    location.reload();
}