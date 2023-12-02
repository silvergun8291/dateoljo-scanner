function saveSettings() {
    const url = "http://127.0.0.1:5000/vul-scans";
    plugin_path_input = document.getElementById('plugin_path_input')
    plugin_path = plugin_path_input.value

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