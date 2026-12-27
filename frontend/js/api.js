/* AllocateX API client — JSON and CSV blob download. Direct access, no login. Global: window.Api */
(function () {
  "use strict";

  function errorMessage(data, status) {
    if (data && typeof data === "object") {
      if (data.detail) return typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
      if (data.message) return data.message;
      if (data.error) return data.error;
    }
    if (status === 404) return "Not found.";
    return "Request failed (" + status + ").";
  }

  function request(method, path, body) {
    var headers = { "Accept": "application/json" };
    var opts = { method: method, headers: headers };
    if (body !== undefined && body !== null) {
      headers["Content-Type"] = "application/json";
      opts.body = JSON.stringify(body);
    }
    if (window.Utils) window.Utils.loading(true);
    return fetch(path, opts).then(function (res) {
      if (res.status === 204) return null;
      return res.text().then(function (text) {
        var data = null;
        try { data = text ? JSON.parse(text) : null; } catch (e) { data = text; }
        if (!res.ok) throw new Error(errorMessage(data, res.status));
        return data;
      });
    }).catch(function (err) {
      if (err instanceof TypeError) throw new Error("Cannot reach the server. Is the backend running on port 8000?");
      throw err;
    }).finally(function () {
      if (window.Utils) window.Utils.loading(false);
    });
  }

  function query(params) {
    var parts = [];
    Object.keys(params || {}).forEach(function (k) {
      var v = params[k];
      if (v !== undefined && v !== null && v !== "") {
        parts.push(encodeURIComponent(k) + "=" + encodeURIComponent(v));
      }
    });
    return parts.length ? "?" + parts.join("&") : "";
  }

  /* Fetch CSV as a blob and trigger the download from JS. */
  function download(path, filename) {
    var headers = {};
    if (window.Utils) window.Utils.loading(true);
    return fetch(path, { headers: headers }).then(function (res) {
      if (!res.ok) throw new Error("Download failed (" + res.status + ").");
      return res.blob();
    }).then(function (blob) {
      var url = URL.createObjectURL(blob);
      var a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(function () { URL.revokeObjectURL(url); }, 1500);
    }).finally(function () {
      if (window.Utils) window.Utils.loading(false);
    });
  }

  window.Api = {
    query: query,
    download: download,
    get: function (path) { return request("GET", path); },
    post: function (path, body) { return request("POST", path, body || {}); },
    put: function (path, body) { return request("PUT", path, body || {}); },
    del: function (path) { return request("DELETE", path); }
  };
})();
