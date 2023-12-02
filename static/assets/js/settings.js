function saveSettings() {
    const url = "http://127.0.0.1:5000/api/settings";
    const api_key = document.getElementById('api_key');
    const llm_model = document.getElementById('select_model');
    const save_report = document.getElementById('save_report');
    const on = document.getElementById('0');
    let further_learning;

    if (on.classList.contains('active')) {
        further_learning = true;
    }
    else {
        further_learning = false;
    }

    const data = {
        api_key: api_key.value,
        model: llm_model.textContent,
        report_storage_location: save_report.value,
        further_learning: further_learning
    };

    fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
    })
        .then(response => response.json())
        .then(result => {
            console.log(result);
        })
        .catch(error => {
            console.error('Error:', error)
        });

    location.reload();
}

function hideLearning() {
    fetch('http://localhost:5000/api/settings')
    .then(response => response.json())
    .then(data => {
        if (!data.further_learning) {
            document.getElementById('sidebar-learning').style.display = 'none';
        }
    });
}