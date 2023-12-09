function show() {
    fetch('http://127.0.0.1:5000/api/results?is_vulnerable=true&recent=true')
        .then(response => response.json())
        .then(data => {
            const plugin_name = document.getElementById('plugin-name');
            plugin_name.innerText = Object.keys(data.results_by_plugin[0])[0].split('_')[0];

            const results = data.results_by_plugin[0][Object.keys(data.results_by_plugin[0])[0]];

            const groupedData = {};
            for (const item of results) {
                const filePath = item.file_path;

                if (!groupedData[filePath]) {
                    groupedData[filePath] = [];
                }

                groupedData[filePath].push(item);
            }

            let htmlCode = '';
            for (const filePath of Object.keys(groupedData)) {
                const items = groupedData[filePath];

                htmlCode += `
                <div class="card">
                  <div class="card-header">
                    <h4 class="card-title" style="font-weight: 520">
                      ${filePath.split('_')[0]}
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
                    htmlCode += `
                  <tr>
                    <td>
                      <a href="./code?func=${item.function}">${item.function}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function}">${item.is_vulnerable}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function}">${item.vulnerability}</a>
                    </td>
                    <td class="text-center">
                      <a href="./code?func=${item.function}">${item.impact}</a>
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

function sortImpact() {
    fetch('http://127.0.0.1:5000/api/results?is_vulnerable=true&sort_by_impact=desc&recent=true')
        .then(response => response.json())
        .then(data => {
            const plugin_name = document.getElementById('plugin-name');
            plugin_name.innerText = Object.keys(data.results_by_plugin[0])[0].split('_')[0];

            const results = data.results_by_plugin[0][Object.keys(data.results_by_plugin[0])[0]];

            const groupedData = {};
            for (const item of results) {
                const filePath = item.file_path;

                if (!groupedData[filePath]) {
                    groupedData[filePath] = [];
                }

                groupedData[filePath].push(item);
            }

            let htmlCode = '';
            for (const filePath of Object.keys(groupedData)) {
                const items = groupedData[filePath];

                htmlCode += `
                <div class="card">
                  <div class="card-header">
                    <h4 class="card-title" style="font-weight: 520">
                      ${filePath.split('_')[0]}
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
                    htmlCode += `
                  <tr>
                    <td>
                      <a href="./code?func=${item.function}">${item.function}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function}">${item.is_vulnerable}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function}">${item.vulnerability}</a>
                    </td>
                    <td class="text-center">
                      <a href="./code?func=${item.function}">${item.impact}</a>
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

function sortVulnerability() {
    fetch('http://127.0.0.1:5000/api/results?is_vulnerable=true&sort_by_vulnerability=asc&recent=true')
        .then(response => response.json())
        .then(data => {
            const plugin_name = document.getElementById('plugin-name');
            plugin_name.innerText = Object.keys(data.results_by_plugin[0])[0].split('_')[0];

            const results = data.results_by_plugin[0][Object.keys(data.results_by_plugin[0])[0]];

            const groupedData = {};
            for (const item of results) {
                const filePath = item.file_path;

                if (!groupedData[filePath]) {
                    groupedData[filePath] = [];
                }

                groupedData[filePath].push(item);
            }

            let htmlCode = '';
            for (const filePath of Object.keys(groupedData)) {
                const items = groupedData[filePath];

                htmlCode += `
                <div class="card">
                  <div class="card-header">
                    <h4 class="card-title" style="font-weight: 520">
                      ${filePath.split('_')[0]}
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
                    htmlCode += `
                  <tr>
                    <td>
                      <a href="./code?func=${item.function}">${item.function}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function}">${item.is_vulnerable}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function}">${item.vulnerability}</a>
                    </td>
                    <td class="text-center">
                      <a href="./code?func=${item.function}">${item.impact}</a>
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

function filterUpload() {
    fetch('http://127.0.0.1:5000/api/results?is_vulnerable=true&vulnerability=Arbitrary%20File%20Upload&recent=true')
        .then(response => response.json())
        .then(data => {
            if (data.results_by_plugin.length === 0) {
                console.log('response is emtpy!');
                const result_table = document.getElementById('result-table');
                result_table.innerHTML = '';
                return;
            }

            const plugin_name = document.getElementById('plugin-name');
            plugin_name.innerText = Object.keys(data.results_by_plugin[0])[0].split('_')[0];

            if (data.results_by_plugin.length === 0) {
                const result_table = document.getElementById('result-table');
                result_table.innerHTML = '';
                return;
            }

            const results = data.results_by_plugin[0][Object.keys(data.results_by_plugin[0])[0]];

            const groupedData = {};
            for (const item of results) {
                const filePath = item.file_path;

                if (!groupedData[filePath]) {
                    groupedData[filePath] = [];
                }

                groupedData[filePath].push(item);
            }

            let htmlCode = '';
            for (const filePath of Object.keys(groupedData)) {
                const items = groupedData[filePath];

                htmlCode += `
                <div class="card">
                  <div class="card-header">
                    <h4 class="card-title" style="font-weight: 520">
                      ${filePath.split('_')[0]}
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
                    htmlCode += `
                  <tr>
                    <td>
                      <a href="./code?func=${item.function}">${item.function}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function}">${item.is_vulnerable}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function}">${item.vulnerability}</a>
                    </td>
                    <td class="text-center">
                      <a href="./code?func=${item.function}">${item.impact}</a>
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

function filterInjection() {
    fetch('http://127.0.0.1:5000/api/results?is_vulnerable=true&filter_by_vulnerability=SQL%20Injection&recent=true')
        .then(response => response.json())
        .then(data => {
            if (data.results_by_plugin.length === 0) {
                console.log('response is emtpy!');
                const result_table = document.getElementById('result-table');
                result_table.innerHTML = '';
                return;
            }

            const plugin_name = document.getElementById('plugin-name');
            plugin_name.innerText = Object.keys(data.results_by_plugin[0])[0].split('_')[0];

            const results = data.results_by_plugin[0][Object.keys(data.results_by_plugin[0])[0]];

            const groupedData = {};
            for (const item of results) {
                const filePath = item.file_path;

                if (!groupedData[filePath]) {
                    groupedData[filePath] = [];
                }

                groupedData[filePath].push(item);
            }

            let htmlCode = '';
            for (const filePath of Object.keys(groupedData)) {
                const items = groupedData[filePath];

                htmlCode += `
                <div class="card">
                  <div class="card-header">
                    <h4 class="card-title" style="font-weight: 520">
                      ${filePath.split('_')[0]}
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
                    htmlCode += `
                  <tr>
                    <td>
                      <a href="./code?func=${item.function}">${item.function}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function}">${item.is_vulnerable}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function}">${item.vulnerability}</a>
                    </td>
                    <td class="text-center">
                      <a href="./code?func=${item.function}">${item.impact}</a>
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

function searchFilePath(searchWord) {
    fetch('http://127.0.0.1:5000/api/results?is_vulnerable=true&recent=true&file_path=' + searchWord)
        .then(response => response.json())
        .then(data => {
            const plugin_name = document.getElementById('plugin-name');
            plugin_name.innerText = Object.keys(data.results_by_plugin[0])[0].split('_')[0];

            const results = data.results_by_plugin[0][Object.keys(data.results_by_plugin[0])[0]];

            const groupedData = {};
            for (const item of results) {
                const filePath = item.file_path;

                if (!groupedData[filePath]) {
                    groupedData[filePath] = [];
                }

                groupedData[filePath].push(item);
            }

            let htmlCode = '';
            for (const filePath of Object.keys(groupedData)) {
                const items = groupedData[filePath];

                htmlCode += `
                <div class="card">
                  <div class="card-header">
                    <h4 class="card-title" style="font-weight: 520">
                      ${filePath.split('_')[0]}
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
                    htmlCode += `
                  <tr>
                    <td>
                      <a href="./code?func=${item.function}">${item.function}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function}">${item.is_vulnerable}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function}">${item.vulnerability}</a>
                    </td>
                    <td class="text-center">
                      <a href="./code?func=${item.function}">${item.impact}</a>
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

function searchFunction(searchWord) {
    fetch('http://127.0.0.1:5000/api/results?is_vulnerable=true&recent=true&function=' + searchWord)
        .then(response => response.json())
        .then(data => {
            const plugin_name = document.getElementById('plugin-name');
            plugin_name.innerText = Object.keys(data.results_by_plugin[0])[0].split('_')[0];

            const results = data.results_by_plugin[0][Object.keys(data.results_by_plugin[0])[0]];

            const groupedData = {};
            for (const item of results) {
                const filePath = item.file_path;

                if (!groupedData[filePath]) {
                    groupedData[filePath] = [];
                }

                groupedData[filePath].push(item);
            }

            let htmlCode = '';
            for (const filePath of Object.keys(groupedData)) {
                const items = groupedData[filePath];

                htmlCode += `
                <div class="card">
                  <div class="card-header">
                    <h4 class="card-title" style="font-weight: 520">
                      ${filePath.split('_')[0]}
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
                    htmlCode += `
                  <tr>
                    <td>
                      <a href="./code?func=${item.function}">${item.function}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function}">${item.is_vulnerable}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function}">${item.vulnerability}</a>
                    </td>
                    <td class="text-center">
                      <a href="./code?func=${item.function}">${item.impact}</a>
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

function search() {
    const searchWord = document.getElementById('search-bar').value;

    if (searchWord.endsWith('.php')) {
        searchFilePath(searchWord);
    } else {
        searchFunction(searchWord);
    }
}