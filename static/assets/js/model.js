function setAlias() {
    const model = document.getElementById('select-model').textContent;
    const alias = document.getElementById('alias').value;

    let url = '';
    let data = {
        model: model,
        alias: alias
    };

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

    location.reload();
}
