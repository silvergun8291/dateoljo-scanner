function allCheck() {
    const theadCheckbox = document.getElementById('thead_checkbox');
    const tbodyCheckboxes = document.querySelectorAll("#tbody_checkbox");

    const isChecked = theadCheckbox.checked;

    // 테이블 내의 tbody의 모든 checkbox 상태 변경
    tbodyCheckboxes.forEach(function (checkbox) {
        checkbox.checked = isChecked;
    });
}

function deleteDataset() {
    const trTags = document.querySelectorAll('tr');
    const checkedTrIds = [];

    trTags.forEach(tr => {
        const checkbox = tr.querySelector('input[type="checkbox"]');
        if (checkbox && checkbox.checked) {
            checkedTrIds.push(tr.id);
        }
    });

    const data = {"ids": checkedTrIds};

    fetch('http://127.0.0.1:5000/api/datasets', {
        method: 'DELETE',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
    })
        .then(response => {
            if (response.ok) {
                // 요청이 성공적으로 처리되었을 때의 작업 수행
            } else {
                // 요청이 실패했을 때의 작업 수행
            }
        })
        .catch(error => {
            // 오류가 발생했을 때의 작업 수행
        });

    location.reload();
}

function show() {
    fetch("http://127.0.0.1:5000/api/datasets")
        .then((response) => response.json())
        .then((data) => {
            let htmlCode = `
                <div class="card">
                  <div class="card-body">
                    <div class="table-responsive" style="overflow: hidden;">
                      <table class="table tablesorter" id="">
                        <thead class="text-primary">
                          <tr>
                            <th>
                              <div class="form-check">
                                <label class="form-check-label">
                                  <input id="thead_checkbox" class="form-check-input"
                                      type="checkbox" value="" onclick="allCheck()"/>
                                  <span class="form-check-sign">
                                    <span class="check"></span>
                                  </span>
                                </label>
                              </div>
                            </th>
                            <th>plugin</th>
                            <th>function</th>
                            <th>vulnerability</th>
                            <th>reason</th>
                            <th>date</th>
                          </tr>
                        </thead>
                        <tbody>
                      `;

            data.forEach((item) => {
                htmlCode += `
                  <tr id="${item.id}">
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
                    <td>
                      <a href="./code?func=${item.function_name}">${item.plugin_name}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function_name}">${item.function_name}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function_name}">${JSON.parse(JSON.parse(item.jsonl_data).messages.slice(-1)[0].content).type}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function_name}">${item.reason}</a>
                    </td>
                    <td>
                      <a href="./code?func=${item.function_name}">${item.created_at.split("T")[0]}</a>
                    </td>
                  </tr>
                `;
            });

            htmlCode += `
                    </tbody>
                  </table>
                </div>
                    <button id="save_button" type="submit" class="btn btn-fill btn-primary"
                            onclick="deleteDataset()">
                        Delete
                    </button>
              </div>
            </div>
            `;

            const tableDiv = document.getElementById('table-div');
            tableDiv.innerHTML = htmlCode;
        });
}
