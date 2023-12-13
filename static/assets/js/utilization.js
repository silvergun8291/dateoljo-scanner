async function utilization() {
    const now = new Date();
    const currentYear = now.getFullYear();
    let chart_data = [];
    let max;

    const fetchPromise = fetch('http://127.0.0.1:5000/api/stat/usage/' + currentYear)
    .then(response => {
        // API 응답 로깅
        // console.log('API Response:', response);
        return response.json();
    })
    .then(data => {
        // 실제 API 응답 데이터 로깅
        // console.log('API Response Data:', data);
        return data;
    });

    const drawChartPromise = fetchPromise.then(data => {
        let chart_data = Array.from({ length: 12 }, (_, i) => {
            const monthData = data.find(item => item.month === (i + 1).toString());
            return monthData ? monthData.usage_count : 0;
        });
    
        // 각 월에 대한 데이터 로깅
        // console.log('Chart Data:', chart_data);
    
        return chart_data;
    });

    Promise.all([fetchPromise, drawChartPromise])
        .then(([data, chartData]) => {
            max = Math.max(...chartData);
            drawUtilization(chartData, max); // 그래프 그리기 함수 호출
        });

    document.getElementById('year').textContent = currentYear;
}

function drawUtilization(chart_data, max) {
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
                barPercentage: 1.6,
                gridLines: {
                    drawBorder: false,
                    color: 'rgba(29,140,248,0.0)',
                    zeroLineColor: "transparent",
                },
                ticks: {
                    suggestedMin: 0,
                    suggestedMax: max * 2,
                    padding: 20,
                    fontColor: "#9a9a9a"
                }
            }],

            xAxes: [{
                barPercentage: 1.6,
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

    var ctx = document.getElementById("utilization").getContext("2d");

    var gradientStroke = ctx.createLinearGradient(0, 230, 0, 50);

    gradientStroke.addColorStop(1, 'rgba(72,72,176,0.2)');
    gradientStroke.addColorStop(0.2, 'rgba(72,72,176,0.0)');
    gradientStroke.addColorStop(0, 'rgba(119,52,169,0)'); //purple colors

    var data = {
        labels: ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'],
        datasets: [{
            label: "Data",
            fill: true,
            backgroundColor: gradientStroke,
            borderColor: '#d048b6',
            borderWidth: 2,
            borderDash: [],
            borderDashOffset: 0.0,
            pointBackgroundColor: '#d048b6',
            pointBorderColor: 'rgba(255,255,255,0)',
            pointHoverBackgroundColor: '#d048b6',
            pointBorderWidth: 20,
            pointHoverRadius: 4,
            pointHoverBorderWidth: 15,
            pointRadius: 4,
            data: chart_data,
        }]
    };

    var myChart = new Chart(ctx, {
        type: 'line',
        data: data,
        options: gradientChartOptionsConfiguration
    });
}

