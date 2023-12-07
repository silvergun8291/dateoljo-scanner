async function accuracy() {
    const now = new Date();
    const currentMonth = now.getMonth() + 1;

    const fetchPromise = fetch('http://127.0.0.1:5000/api/stat/accuracy')
        .then(response => response.json());

    await fetchPromise; // fetchPromise 완료 대기

    const drawChartPromise = fetchPromise.then(data => {
        const monthNames = [
            "JAN", "FEB", "MAR", "APR", "MAY", "JUN",
            "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"
        ];
        const chartMonth = [];
        const chartData = [];

        data.forEach(item => {
            for (let i = currentMonth - 5; i <= currentMonth; i++) {
                chartMonth.push(monthNames[i - 1]);
                console.log(i, parseInt(item.month));

                if (parseInt(item.month) === i) {
                    chartData.push(Math.round(item.accuracy * 100));
                } else {
                    chartData.push(0);
                }
            }
        });

        let currentData = data.find(item => parseInt(item.month) === currentMonth);
        if (currentData) {
            console.log(currentData.accuracy * 100 + '%');
            document.getElementById('accuracy').textContent = Math.round(currentData.accuracy * 100) + '%';
        } else {
            console.log('현재 달에 해당하는 데이터가 없습니다.');
            document.getElementById('accuracy').textContent = '데이터 없음';
        }
        return {chartMonth, chartData};
    });

    Promise.all([fetchPromise, drawChartPromise])
        .then(([data, {chartMonth, chartData}]) => {
            console.log(chartMonth);
            console.log(chartData);
            drawAccuracy(chartMonth, chartData); // 그래프 그리기 함수 호출
        })
        .catch(error => {
            console.error(error); // 오류 처리
        });
}


function drawAccuracy(chartMonth, chartData) {
    gradientChartOptionsConfiguration = {
        maintainAspectRatio: false,
        legend: {
            display: false
        },

        tooltips: {
            backgroundColor: '#fff',
            titleFontColor: '#333',
            bodyFontColor: '#666',
            bodySpacing: 4,
            xPadding: 12,
            mode: "nearest",
            intersect: 0,
            position: "nearest"
        },
        responsive: true,
        scales: {
            yAxes: [{
                barPercentage: 1,
                gridLines: {
                    drawBorder: false,
                    color: 'rgba(29,140,248,0.0)',
                    zeroLineColor: "transparent",
                },
                ticks: {
                    suggestedMin: 0,
                    suggestedMax: 100,
                    padding: 20,
                    fontColor: "#9a9a9a"
                }
            }],

            xAxes: [{
                barPercentage: 1,
                gridLines: {
                    drawBorder: false,
                    color: 'rgba(220,53,69,0.1)',
                    zeroLineColor: "transparent",
                },
                ticks: {
                    padding: 20,
                    fontColor: "#9a9a9a"
                }
            }]
        }
    };

    var ctx = document.getElementById("chartBarGreen").getContext("2d");

    var gradientStroke = ctx.createLinearGradient(0, 230, 0, 50);

    gradientStroke.addColorStop(1, 'rgba(72,72,176,0.2)');
    gradientStroke.addColorStop(0.2, 'rgba(72,72,176,0.0)');
    gradientStroke.addColorStop(0, 'rgba(119,52,169,0)'); //purple colors

    var data = {
        labels: chartMonth,
        datasets: [{
            label: "Data",
            fill: true,
            backgroundColor: gradientStroke,
            borderColor: '#00d6b4',
            borderWidth: 2,
            borderDash: [],
            borderDashOffset: 0.0,
            pointBackgroundColor: '#00d6b4',
            pointBorderColor: 'rgba(255,255,255,0)',
            pointHoverBackgroundColor: '#00d6b4',
            pointBorderWidth: 20,
            pointHoverRadius: 4,
            pointHoverBorderWidth: 15,
            pointRadius: 4,
            data: chartData,
        }]
    };

    var myChart = new Chart(ctx, {
        type: 'line',
        data: data,
        options: gradientChartOptionsConfiguration
    });
}
