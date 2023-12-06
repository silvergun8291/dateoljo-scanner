function getArbitraryFileUpload() {
    const url = '';
    fetch(url)
        .then(response => response.json())
        .then(data => {
            const prompt = document.getElementById('file-upload');
            prompt.setAttribute("placeholder", data.prompt);
        });
}

function getSQLInjection() {
    const url = '';
    fetch(url)
        .then(response => response.json())
        .then(data => {
            const prompt = document.getElementById('sql-injection');
            prompt.setAttribute("placeholder", data.prompt);
        });
}

function savePrompt() {
    const arbitraryFileUpload = document.getElementById('file-upload').value;
    const sqlInjection = document.getElementById('sql-injection').value;

    let data = {
        prompt1: arbitraryFileUpload,
        prompt2: sqlInjection
    };

    const url = ''
    fetch(url, {
        method: 'POST',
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