function allCheck() {
    // 그룹 내의 thead의 checkbox 요소 선택
    const theadCheckbox = document.querySelector(
        ".table-group1 #thead_checkbox"
    );

    // 그룹 내의 tbody의 checkbox 요소들 선택
    const tbodyCheckboxes = document.querySelectorAll(
        ".table-group1 #tbody_checkbox"
    );

    const isChecked = theadCheckbox.checked;

    // 그룹 내의 tbody의 모든 checkbox 상태 변경
    tbodyCheckboxes.forEach(function(checkbox) {
        checkbox.checked = isChecked;
    });
}
