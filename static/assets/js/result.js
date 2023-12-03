function sortImpact() {
    fetch('http://localhost:5000/api/results?recent=true')
        .then(response => response.json())
        .then(data => {
            const plugin_name = document.getElementById('plugin-name');
            plugin_name.innerText = data.results[0].plugin_name;

            const groupedData = {};
            data.results.forEach(item => {
                const filePath = item.file_path;

                if (!groupedData[filePath]) {
                    groupedData[filePath] = [];
                }

                groupedData[filePath].push(item);
            });

            let htmlCode = '';
            for (const filePath of Object.keys(groupedData)) {
                const items = groupedData[filePath];

                htmlCode += `
                                <div class="card">
                                    <div class="card-header">
                                        <h4 class="card-title" style="font-weight: 520">
                                            ${filePath}
                                        </h4>
                                    </div>
                                    <div class="card-body">
                                        <div class="table-responsive" style="overflow: hidden;">
                                            <table class="table tablesorter" id="">
                                                <thead class="text-primary">
                                                    <tr>
                                                        <th>function</th>
                                                        <th>vulnerable</th>
                                                        <th>Vulnerability</th>
                                                        <th class="text-center">
                                                            impact
                                                        </th>
                                                    </tr>
                                                </thead>
                                                <tbody>
                            `;

                for (const item of items) {
                    if (item.is_vulnerable === false)
                        continue;

                    htmlCode += `
                                    <tr>
                                        <td>
                                            <a href="./code">${item.function}</a>
                                        </td>
                                        <td>
                                            <a href="./code">${item.is_vulnerable}</a>
                                        </td>
                                        <td>
                                            <a href="./code">${item.vulnerability}</a>
                                        </td>
                                        <td class="text-center">
                                            <a href="./code">${item.impact}</a>
                                        </td>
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

            const result_table = document.getElementById('result-table');
            result_table.innerHTML = htmlCode;
        });
}
