async function getAlias(modelName) {
    let aliasMap = new Map();
    const aliasInput = document.getElementById('alias');

    try {
        let response = await fetch('http://127.0.0.1:5000/api/settings/models/alias');
        let data = await response.json();

        data.forEach(item => {
            aliasMap.set(item.model_name.toLowerCase(), item.alias_name);
        });

        const alias = aliasMap.get(modelName.toLowerCase());

        if (alias) {
            aliasInput.placeholder = alias;
        } else {
            aliasInput.placeholder = '';
        }
    } catch (error) {
        console.error(error);
    }
}


function setAlias() {
    const model = document.getElementById('select-model').textContent;
    const alias = document.getElementById('alias').value;

    let url = 'http://127.0.0.1:5000/api/settings/models/alias';
    let data = {
        model_name: model,
        alias_name: alias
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
