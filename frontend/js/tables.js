/* AllocateX tables — safe generic table renderer. Global: window.Tables
   Columns: [{label, key} | {label, render(row) -> html}]
   Cell values from `key` are always HTML-escaped; render() must escape itself. */
(function () {
  "use strict";
  var U = window.Utils;

  function renderTable(columns, rows, emptyMessage) {
    if (!rows || !rows.length) return U.emptyHtml(emptyMessage || "No records yet.");
    var head = columns.map(function (c) { return "<th>" + U.esc(c.label) + "</th>"; }).join("");
    var body = rows.map(function (row) {
      var cells = columns.map(function (c) {
        if (c.render) return "<td>" + c.render(row) + "</td>";
        var v = row ? row[c.key] : null;
        return "<td>" + U.esc(v === null || v === undefined || v === "" ? "—" : v) + "</td>";
      }).join("");
      return "<tr>" + cells + "</tr>";
    }).join("");
    return "<table><thead><tr>" + head + "</tr></thead><tbody>" + body + "</tbody></table>";
  }

  /* Delete button wired via event delegation in app.js (data-del="path:id"). */
  function deleteBtn(resource, id) {
    if (id === undefined || id === null) return "";
    return '<span class="row-actions"><button type="button" class="btn btn-small btn-danger" ' +
      'data-write data-del="' + U.esc(resource) + '" data-del-id="' + U.esc(id) + '">Delete</button></span>';
  }

  function miniList(items, renderItem, emptyMessage) {
    if (!items || !items.length) return U.emptyHtml(emptyMessage || "Nothing here yet.");
    return '<ul class="mini-list">' + items.map(renderItem).join("") + "</ul>";
  }

  window.Tables = { renderTable: renderTable, deleteBtn: deleteBtn, miniList: miniList };
})();
