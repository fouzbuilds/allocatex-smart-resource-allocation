/* AllocateX charts — dependency-free canvas bar chart. Global: window.Charts */
(function () {
  "use strict";
  var COLORS = ["#2dd4bf", "#f5b544", "#34d399", "#5eead4", "#f59e0b", "#99f6e4"];

  /* barChart(canvas, [{label, value, color?}], {animate}) */
  function barChart(canvas, data, opts) {
    if (!canvas) return;
    opts = opts || {};
    var items = (data || []).filter(function (d) { return d && isFinite(Number(d.value)); });
    var dpr = window.devicePixelRatio || 1;
    var cssW = canvas.clientWidth || canvas.parentElement.clientWidth || 480;
    var cssH = Number(canvas.getAttribute("height")) || 220;
    canvas.width = cssW * dpr;
    canvas.height = cssH * dpr;
    canvas.style.height = cssH + "px";
    var ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    var padL = 34, padR = 10, padT = 22, padB = 34;
    var plotW = cssW - padL - padR, plotH = cssH - padT - padB;
    var max = Math.max.apply(null, items.map(function (d) { return Number(d.value); }).concat([1]));
    var niceMax = Math.ceil(max * 1.15);

    function draw(progress) {
      ctx.clearRect(0, 0, cssW, cssH);
      ctx.font = "11px 'Segoe UI', system-ui, sans-serif";
      /* gridlines + y labels */
      for (var g = 0; g <= 4; g++) {
        var y = padT + plotH - (plotH * g / 4);
        ctx.strokeStyle = g === 0 ? "rgba(94,234,212,.55)" : "rgba(94,234,212,.13)";
        ctx.lineWidth = g === 0 ? 2 : 1;
        ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(padL + plotW, y); ctx.stroke();
        ctx.fillStyle = "#9db8b2"; ctx.textAlign = "right";
        ctx.fillText(String(Math.round(niceMax * g / 4)), padL - 6, y + 4);
      }
      if (!items.length) {
        ctx.fillStyle = "#9db8b2"; ctx.textAlign = "center"; ctx.font = "600 13px 'Segoe UI', sans-serif";
        ctx.fillText("No data yet", padL + plotW / 2, padT + plotH / 2);
        return;
      }
      var slot = plotW / items.length;
      var barW = Math.min(64, slot * 0.58);
      items.forEach(function (d, i) {
        var v = Number(d.value);
        var h = (v / niceMax) * plotH * progress;
        var x = padL + slot * i + (slot - barW) / 2;
        var y = padT + plotH - h;
        ctx.fillStyle = d.color || COLORS[i % COLORS.length];
        ctx.fillRect(x, y, barW, h);
        ctx.strokeStyle = "rgba(6,24,27,.85)"; ctx.lineWidth = 1.5;
        ctx.strokeRect(x, y, barW, h);
        ctx.fillStyle = "#e8f4f1"; ctx.textAlign = "center";
        ctx.font = "800 12px 'Segoe UI', sans-serif";
        ctx.fillText(String(v), x + barW / 2, y - 6);
        ctx.fillStyle = "#9db8b2"; ctx.font = "600 11px 'Segoe UI', sans-serif";
        var label = String(d.label || "");
        if (label.length > 12) label = label.slice(0, 11) + "…";
        ctx.fillText(label, x + barW / 2, padT + plotH + 18);
      });
    }

    if (opts.animate === false || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      draw(1);
      return;
    }
    var start = null, duration = 550;
    function frame(ts) {
      if (!start) start = ts;
      var p = Math.min(1, (ts - start) / duration);
      draw(1 - Math.pow(1 - p, 3)); /* ease-out cubic */
      if (p < 1) requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  window.Charts = { barChart: barChart, COLORS: COLORS };
})();
