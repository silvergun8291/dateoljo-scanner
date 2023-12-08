function allCheck(id) {
    // 테이블 요소 선택
    const table = document.getElementById(id);

    // 테이블 내의 thead의 checkbox 요소 선택
    const theadCheckbox = table.querySelector("#thead_checkbox");

    // 테이블 내의 tbody의 checkbox 요소들 선택
    const tbodyCheckboxes = table.querySelectorAll("#tbody_checkbox");

    const isChecked = theadCheckbox.checked;

    // 테이블 내의 tbody의 모든 checkbox 상태 변경
    tbodyCheckboxes.forEach(function (checkbox) {
        checkbox.checked = isChecked;
    });
}

function show() {
    fetch('http://127.0.0.1:5000/api/results?is_vulnerable=true')
        .then(response => response.json())
        .then(data => {
            if (data.results_by_plugin && Array.isArray(data.results_by_plugin)) {
                const pluginData = data.results_by_plugin;
                const tableDiv = document.getElementById('table-div');
                let htmlCode = '';
                let i = 1;

                for (const pluginInfo of pluginData) {
                    const plugin = Object.keys(pluginInfo)[0];
                    const pluginItems = pluginInfo[plugin];
                    const date = new Date(pluginItems[0].created_at).toISOString().split('T')[0];
                    let tableName = "table" + i;
                    i++;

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
                                    <table class="table tablesorter table-group1" id="${tableName}">
                                        <thead class="text-primary">
                                        <tr>
                                            <th>
                                                <div class="form-check">
                                                    <label class="form-check-label">
                                                        <input id="thead_checkbox" class="form-check-input"
                                                               type="checkbox" value="" onclick="allCheck('${tableName}')"/>
                                                        <span class="form-check-sign">
                                                                    <span class="check"></span>
                                                                </span>
                                                    </label>
                                                </div>
                                            </th>
                                            <th>function</th>
                                            <th>vulnerable</th>
                                            <th>Vulnerability</th>
                                            <th class="text-center">Correct</th>
                                        </tr>
                                        </thead>
                                        <tbody>
                    `;

                    for (const item of pluginItems) {
                        const functionName = item.function;
                        const isVulnerable = item.is_vulnerable;
                        const vulnerability = item.vulnerability;
                        const isCorrect = item.is_correct;

                        htmlCode += `
                            <tr>
                                <td>
                                    <div class="form-check">
                                        <label class="form-check-label">
                                            <input id="tbody_checkbox" class="form-check-input"
                                                type="checkbox" value=""/>
                                            <span class="form-check-sign">
                                                <span class="check"></span>
                                            </span>
                                        </label>
                                    </div>
                                </td>
                                <td><a href="./code?func=${functionName}">${functionName}</a></td>
                                <td><a href="./code?func=${functionName}">${isVulnerable}</a></td>
                                <td><a href="./code?func=${functionName}">${vulnerability}</a></td>
                                <td class="text-center"><a href="./code?func=${functionName}">${isCorrect}</a></td>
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
                let i = 1;

                for (const pluginInfo of pluginData) {
                    const plugin = Object.keys(pluginInfo)[0];
                    const pluginItems = pluginInfo[plugin];
                    const date = new Date(pluginItems[0].created_at).toISOString().split('T')[0];

                    let tableName = "table" + i;
                    console.log(tableName);
                    i++;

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
                                    <table class="table tablesorter table-group1" id="${tableName}">
                                        <thead class="text-primary">
                                        <tr>
                                            <th>
                                                <div class="form-check">
                                                    <label class="form-check-label">
                                                        <input id="thead_checkbox" class="form-check-input"
                                                               type="checkbox" value="" onclick="allCheck('${tableName}')"/>
                                                        <span class="form-check-sign">
                                                                    <span class="check"></span>
                                                                </span>
                                                    </label>
                                                </div>
                                            </th>
                                            <th>function</th>
                                            <th>vulnerable</th>
                                            <th>Vulnerability</th>
                                            <th class="text-center">Correct</th>
                                        </tr>
                                        </thead>
                                        <tbody>
                    `;

                    for (const item of pluginItems) {
                        const functionName = item.function;
                        const isVulnerable = item.is_vulnerable;
                        const vulnerability = item.vulnerability;
                        const isCorrect = item.is_correct;

                        htmlCode += `
                            <tr>
                                <td>
                                    <div class="form-check">
                                        <label class="form-check-label">
                                            <input id="tbody_checkbox" class="form-check-input"
                                                type="checkbox" value=""/>
                                            <span class="form-check-sign">
                                                <span class="check"></span>
                                            </span>
                                        </label>
                                    </div>
                                </td>
                                <td><a href="./code?func=${functionName}">${functionName}</a></td>
                                <td><a href="./code?func=${functionName}">${isVulnerable}</a></td>
                                <td><a href="./code?func=${functionName}">${vulnerability}</a></td>
                                <td class="text-center"><a href="./code?func=${functionName}">${isCorrect}</a></td>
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

function showModel() {
    fetch('http://127.0.0.1:5000/api/openai/models')
        .then(response => response.json())
        .then(data => {
            const model = document.getElementById('model');
            const selectModel = document.getElementById('select-model');

            data.forEach(function (item, index) {
                var paragraph = document.createElement('a');
                paragraph.setAttribute('class', 'dropdown-item');
                paragraph.setAttribute('id', 'model' + (index + 1));
                paragraph.href = "#";
                paragraph.textContent = item;
                paragraph.setAttribute('onclick', 'selectModel(this.id)');
                model.appendChild(paragraph);

                paragraph.addEventListener('click', function () {
                    selectModel.textContent = paragraph.textContent;
                });
            });
        });
}

function selectModel(id) {
    const model = document.getElementById(id).textContent;
    const button = document.getElementById('select-model');
    button.textContent = model;
}

async function fineTuning() {
    const tableDiv = document.getElementById('table-div');
    const checkBoxes = tableDiv.querySelectorAll('#tbody_checkbox');
    let funcArray = [];
    let idArray = [];

    checkBoxes.forEach((checkBox) => {
        if (checkBox.checked) {
            let parentRow = checkBox.closest('tr');
            let firstLink = parentRow.querySelector('a');
            let funcName = firstLink.textContent;

            funcArray.push(funcName);
        }
    });
    console.log(funcArray);
    for (let func of funcArray) {
        let url = 'http://127.0.0.1:5000/api/results?is_vulnerable=true&filter_by_function=' + func;
        let response = await fetch(url);
        let data = await response.json();
        let firstKeyFirstItem = Object.values(data.results_by_plugin[0])[0][0];
        let id = firstKeyFirstItem.id;
        idArray.push(id);
    }

    const model = document.getElementById('select-model').textContent;
    const url = 'http://127.0.0.1:5000/api/openai/finetune'

    let data = {
        model: model,
        results_ids: idArray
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
