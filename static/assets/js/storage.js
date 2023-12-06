function show() {
    fetch('http://127.0.0.1:5000/api/results?is_vulnerable=true')
        .then(response => response.json())
        .then(data => {
            if (data.results_by_plugin && Array.isArray(data.results_by_plugin)) {
                const pluginData = data.results_by_plugin;
                const tableDiv = document.getElementById('table-div');
                let htmlCode = '';

                for (const pluginInfo of pluginData) {
                    const plugin = Object.keys(pluginInfo)[0];
                    const pluginItems = pluginInfo[plugin];
                    const date = new Date(pluginItems[0].created_at).toISOString().split('T')[0];

                    htmlCode += `
                        <div class="card card-plain">
                            <div class="card-header">
                                <h4 id="date" class="card-title" style="font-weight: 520">
                                    ${date}
                                </h4>
                                <p id="plugin" class="category" style="font-weight: 520">
                                    ${plugin}
                                </p>
                            </div>
                            <div class="card-body">
                                <div class="table-responsive" style="overflow: hidden;">
                                    <table class="table tablesorter" id="">
                                        <thead class="text-primary">
                                        <tr>
                                            <th>function</th>
                                            <th>vulnerable</th>
                                            <th>Vulnerability</th>
                                            <th class="text-center">Impact</th>
                                        </tr>
                                        </thead>
                                        <tbody>
                    `;

                    for (const item of pluginItems) {
                        const functionName = item.function;
                        const isVulnerable = item.is_vulnerable;
                        const vulnerability = item.vulnerability;
                        let impact = item.impact;

                        if (impact === 1)
                            impact = 'Low';
                        else if (impact === 2)
                            impact = 'Middle';
                        else if (impact === 3)
                            impact = 'High';

                        htmlCode += `
                            <tr>
                                <td><a href="./code?func=${functionName}">${functionName}</a></td>
                                <td><a href="./code?func=${functionName}">${isVulnerable}</a></td>
                                <td><a href="./code?func=${functionName}">${vulnerability}</a></td>
                                <td class="text-center"><a href="./code?func=${functionName}">${impact}</a></td>
                            </tr>
                        `;
                    }

                    htmlCode += `
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </div>
                    `;
                }

                tableDiv.innerHTML = htmlCode;
            } else {
                console.log('results_by_plugin is not iterable');
            }
        });
}

function search() {
    const searchWord = document.getElementById('search-bar').value;

    fetch('http://127.0.0.1:5000/api/results?is_vulnerable=true&plugin_name=' + searchWord)
        .then(response => response.json())
        .then(data => {
            if (data.results_by_plugin && Array.isArray(data.results_by_plugin)) {
                const pluginData = data.results_by_plugin;
                const tableDiv = document.getElementById('table-div');
                let htmlCode = '';

                for (const pluginInfo of pluginData) {
                    const plugin = Object.keys(pluginInfo)[0];
                    const pluginItems = pluginInfo[plugin];
                    const date = new Date(pluginItems[0].created_at).toISOString().split('T')[0];

                    htmlCode += `
                        <div class="card card-plain">
                            <div class="card-header">
                                <h4 id="date" class="card-title" style="font-weight: 520">
                                    ${date}
                                </h4>
                                <p id="plugin" class="category" style="font-weight: 520">
                                    ${plugin}
                                </p>
                            </div>
                            <div class="card-body">
                                <div class="table-responsive" style="overflow: hidden;">
                                    <table class="table tablesorter" id="">
                                        <thead class="text-primary">
                                        <tr>
                                            <th>function</th>
                                            <th>vulnerable</th>
                                            <th>Vulnerability</th>
                                            <th class="text-center">Impact</th>
                                        </tr>
                                        </thead>
                                        <tbody>
                    `;

                    for (const item of pluginItems) {
                        const functionName = item.function;
                        const isVulnerable = item.is_vulnerable;
                        const vulnerability = item.vulnerability;
                        let impact = item.impact;

                        if (impact === 1)
                            impact = 'Low';
                        else if (impact === 2)
                            impact = 'Middle';
                        else if (impact === 3)
                            impact = 'High';

                        htmlCode += `
                            <tr>
                                <td><a href="./code?func=${functionName}">${functionName}</a></td>
                                <td><a href="./code?func=${functionName}">${isVulnerable}</a></td>
                                <td><a href="./code?func=${functionName}">${vulnerability}</a></td>
                                <td class="text-center"><a href="./code?func=${functionName}">${impact}</a></td>
                            </tr>
                        `;
                    }

                    htmlCode += `
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </div>
                    `;
                }

                tableDiv.innerHTML = htmlCode;
            } else {
                console.log('results_by_plugin is not iterable');
            }
        });
}