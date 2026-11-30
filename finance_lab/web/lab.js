"use strict";
const byId = (id) => document.getElementById(id);
const number = new Intl.NumberFormat("zh-CN", { maximumFractionDigits: 2 });
const percent = new Intl.NumberFormat("zh-CN", { style: "percent", minimumFractionDigits: 2, maximumFractionDigits: 2 });
const yuan = new Intl.NumberFormat("zh-CN", { style: "currency", currency: "CNY", maximumFractionDigits: 2 });
let currentIndex;

function addRow(tbody, values) {
  const row = tbody.insertRow();
  for (const value of values) row.insertCell().textContent = value;
}

function draw(index) {
  const canvas = byId("path");
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  if (width < 100 || height < 80) return;
  const ratio = window.devicePixelRatio || 1;
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  ctx.scale(ratio, ratio);
  const values = index.monthly.map(([, value]) => value);
  const minimum = Math.min(...values) - 2;
  const maximum = Math.max(...values) + 2;
  const left = 37, right = width - 10, top = 12, bottom = height - 26;
  const x = (i) => left + (right - left) * i / (values.length - 1);
  const y = (value) => bottom - (bottom - top) * (value - minimum) / (maximum - minimum);
  ctx.font = "12px system-ui";
  ctx.fillStyle = "#a4b7c3";
  ctx.strokeStyle = "#293943";
  for (let i = 0; i < 5; i++) {
    const value = minimum + (maximum - minimum) * i / 4;
    ctx.beginPath();
    ctx.moveTo(left, y(value));
    ctx.lineTo(right, y(value));
    ctx.stroke();
    ctx.fillText(value.toFixed(0), 0, y(value) + 4);
  }
  ctx.textAlign = "center";
  for (const i of [0, 3, 6, 9, 12]) {
    const label = index.monthly[i][0].slice(2, 7);
    ctx.fillText(label, Math.min(x(i), right - 9), height - 6);
  }
  ctx.beginPath();
  values.forEach((value, i) => i ? ctx.lineTo(x(i), y(value)) : ctx.moveTo(x(i), y(value)));
  ctx.strokeStyle = "#75e0c2";
  ctx.lineWidth = 2.5;
  ctx.stroke();
}

function renderIndex(index) {
  currentIndex = index;
  const metrics = byId("metrics");
  metrics.replaceChildren();
  for (const [label, value] of [
    ["区间收益", percent.format(index.total_return)], ["最大回撤", percent.format(index.max_drawdown)],
    ["日收益波动", percent.format(index.period_volatility)], ["期末点位", number.format(index.end_close)],
  ]) {
    const box = document.createElement("div");
    box.className = "metric";
    const caption = document.createElement("span");
    caption.textContent = label;
    const metric = document.createElement("strong");
    metric.textContent = value;
    box.append(caption, metric);
    metrics.append(box);
  }
  const tbody = byId("months");
  tbody.replaceChildren();
  for (const [date, value] of index.monthly) addRow(tbody, [date, number.format(value)]);
  byId("path").setAttribute("aria-label", index.name + "月末相对指数折线图，数据可在下方表格查看");
  draw(index);
}

function addSource(parent, title, url) {
  const row = document.createElement("li");
  const link = document.createElement("a");
  link.textContent = title;
  link.href = url;
  row.append(link);
  parent.append(row);
  return row;
}

function render(report) {
  byId("coverage").textContent = report.sessions + " 个交易日 · " + report.indexes.length + " 条价格指数";
  const select = byId("index-select");
  for (const [i, item] of report.indexes.entries()) select.add(new Option(item.name, String(i)));
  select.addEventListener("change", () => renderIndex(report.indexes[Number(select.value)]));
  for (const item of report.portfolio) addRow(byId("portfolio"), [item.name, yuan.format(item.end_value), percent.format(item.max_drawdown)]);
  const [hold, rebalance] = report.portfolio;
  const difference = (rebalance.max_drawdown - hold.max_drawdown) * 100;
  byId("hypothesis").textContent = "零成本样本中，月度再平衡的最大回撤比固定持有" +
    (difference > 0 ? "高 " : difference < 0 ? "低 " : "相同。") +
    (difference ? number.format(Math.abs(difference)) + " 个百分点。" : "");
  const refs = report.provenance[0];
  addSource(byId("sources"), "上交所休市公告", refs.calendar[0]);
  addSource(byId("sources"), "深交所休市公告", refs.calendar[1]);
  addSource(byId("sources"), "年末点位核对", refs.anchor_refs[0]);
  for (const item of report.provenance) {
    for (const [provider, source] of [["腾讯财经", item.primary], ["东方财富", item.comparison]]) {
      const row = addSource(byId("provenance"), item.name + " · " + provider, source.url);
      row.append(" · " + source.retrieved_at + " · SHA-256 " + source.sha256);
    }
  }
  byId("research").hidden = false;
  renderIndex(report.indexes[0]);
  window.addEventListener("resize", () => draw(currentIndex));
  byId("status").hidden = true;
}

function renderStress() {
  const loss = Number(byId("loss").value) / 100;
  byId("loss-label").textContent = percent.format(loss);
  byId("recovery").textContent = percent.format(loss / (1 - loss));
}
byId("loss").addEventListener("input", renderStress);
renderStress();

fetch("./report.json")
  .then((response) => {
    if (!response.ok) throw new Error("Report unavailable");
    return response.json();
  })
  .then(render)
  .catch(() => { byId("status").textContent = "历史报告读取失败，请刷新页面重试。"; });
