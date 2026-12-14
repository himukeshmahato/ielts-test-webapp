(function () {
  'use strict';
  var filter = document.getElementById('review-answer-filter');
  if (filter) filter.addEventListener('change', function () {
    var visible = 0, total = 0;
    document.querySelectorAll('[data-review-row]').forEach(function (row) {
      var correct = row.dataset.correct === 'true', blank = row.dataset.blank === 'true';
      row.hidden = !(filter.value === 'all' || filter.value === 'missed' && !correct ||
        filter.value === 'blank' && blank || filter.value === 'correct' && correct);
      total += 1; if (!row.hidden) visible += 1;
    });
    document.getElementById('review-filter-count').textContent = visible + ' of ' + total + ' questions';
  });
  var exportButton = document.getElementById('download-answer-review');
  var source = document.getElementById('answer-review-data');
  if (!exportButton || !source) return;
  exportButton.addEventListener('click', function () {
    var rows;
    try { rows = JSON.parse(source.textContent); } catch (error) { return; }
    function cell(value) {
      var text = String(value == null ? '' : value);
      // Spreadsheet programs may execute cells beginning with these characters.
      if (/^[\s]*[=+@-]/.test(text)) text = "'" + text;
      return '"' + text.replace(/"/g, '""') + '"';
    }
    var data = [['Question', 'Part', 'Type', 'Prompt', 'Your answer', 'Accepted answer', 'Correct', 'Explanation']];
    rows.forEach(function (row) { data.push([row.number, row.part, row.type_label, row.text, row.given, row.expected, row.correct ? 'Yes' : 'No', row.explanation]); });
    var blob = new Blob(['\uFEFF' + data.map(function (row) { return row.map(cell).join(','); }).join('\r\n')], {type:'text/csv;charset=utf-8'});
    var url = URL.createObjectURL(blob), link = document.createElement('a');
    link.href = url; link.download = 'ielts-answer-review.csv';
    document.body.appendChild(link); link.click(); link.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 2000);
  });
})();
