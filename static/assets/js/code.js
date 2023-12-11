function selectReason1() {
    document.getElementById('select-reason').textContent = document.getElementById('reason1').textContent;
}

function selectReason2() {
    document.getElementById('select-reason').textContent = document.getElementById('reason2').textContent;
}

function selectReason3() {
    document.getElementById('select-reason').textContent = document.getElementById('reason3').textContent;
}

function save() {
    const id = document.getElementById('id').textContent;
    const on = document.getElementById('0');
    const is_correct = on.classList.contains('active');
    const reason = document.getElementById('select-reason').textContent;

    const url = 'http://127.0.0.1:5000/api/results/' + id;
    const data = {
        is_correct: is_correct,
        false_positive_reason: reason
    }

    fetch(url, {
        method: 'PUT',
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
            console.error('Error:', error);
        });

    location.reload();
}
