function scan() {
    if (document.getElementById('plugin-path-input').value === '') {
        alert('Input Value is empty!');
        location.reload();
    }

    // 로딩 애니메이션 보여주기
    const loading = document.getElementById('loading');
    loading.style.display = 'block';

    // 스캔 버튼 비활성화
    const scanBtn = document.getElementById('scan-btn');
    scanBtn.disabled = true;

    const url = "http://127.0.0.1:5000/api/scan";
    const plugin_path_input = document.getElementById('plugin-path-input');
    const plugin_path = plugin_path_input.value;
    const on = document.getElementById('0');
    let deep_scan;

    if (on.classList.contains('active')) {
        deep_scan = true;
    } else {
        deep_scan = false;
    }

    const data = {
        plugin_path: plugin_path,
        deep_scan: deep_scan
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

            // 로딩 애니메이션 숨기기
            loading.style.display = 'none';

            // 스캔 버튼 활성화
            scanBtn.disabled = false;

            // 페이지 새로고침
            location.reload();
        })
        .catch(error => {
            console.error('Error:', error)

            // 로딩 애니메이션 숨기기
            loading.style.display = 'none';

            // 스캔 버튼 활성화
            scanBtn.disabled = false;
        });
}

function lightMode() {
    const scannerImg = document.getElementById('scanner-img');
    scannerImg.src = '../static/assets/img/scanner_black.png';
}

function darkMode() {
    const scannerImg = document.getElementById('scanner-img');
    scannerImg.src = '../static/assets/img/scanner.png';
}
