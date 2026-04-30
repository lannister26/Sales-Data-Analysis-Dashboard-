const { transactions, summary } = window.SALES_DASHBOARD_DATA;

const filters = {
  year: document.querySelector("#yearFilter"),
  region: document.querySelector("#regionFilter"),
  channel: document.querySelector("#channelFilter"),
  category: document.querySelector("#categoryFilter"),
  segment: document.querySelector("#segmentFilter"),
};

const palette = ["#2563eb", "#0f9f6e", "#e36a2c", "#7c3aed", "#d92d20", "#475467"];

const money = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

const number = new Intl.NumberFormat("en-US");

function uniqueValues(key) {
  return [...new Set(transactions.map((row) => row[key]))].sort();
}

function populateSelect(select, values, label = "All") {
  select.innerHTML = [`<option value="All">${label}</option>`, ...values.map((value) => `<option value="${value}">${value}</option>`)].join("");
}

function initializeFilters() {
  populateSelect(filters.year, uniqueValues("year"), "All Years");
  populateSelect(filters.region, uniqueValues("region"), "All Regions");
  populateSelect(filters.channel, uniqueValues("channel"), "All Channels");
  populateSelect(filters.category, uniqueValues("category"), "All Categories");
  populateSelect(filters.segment, uniqueValues("customer_segment"), "All Segments");

  Object.values(filters).forEach((select) => select.addEventListener("change", render));
  document.querySelector("#resetFilters").addEventListener("click", () => {
    Object.values(filters).forEach((select) => {
      select.value = "All";
    });
    render();
  });
}

function filteredRows() {
  return transactions.filter((row) => {
    return (
      (filters.year.value === "All" || String(row.year) === filters.year.value) &&
      (filters.region.value === "All" || row.region === filters.region.value) &&
      (filters.channel.value === "All" || row.channel === filters.channel.value) &&
      (filters.category.value === "All" || row.category === filters.category.value) &&
      (filters.segment.value === "All" || row.customer_segment === filters.segment.value)
    );
  });
}

function summarize(rows) {
  const totals = rows.reduce(
    (acc, row) => {
      acc.revenue += row.net_revenue;
      acc.profit += row.profit;
      acc.orders += 1;
      acc.units += row.quantity;
      acc.returns += row.returned_flag;
      acc.customers.add(row.customer_id);
      return acc;
    },
    { revenue: 0, profit: 0, orders: 0, units: 0, returns: 0, customers: new Set() }
  );

  const completed = totals.orders - totals.returns;
  return {
    ...totals,
    completed,
    customers: totals.customers.size,
    margin: totals.revenue ? (totals.profit / totals.revenue) * 100 : 0,
    aov: completed ? totals.revenue / completed : 0,
    returnRate: totals.orders ? (totals.returns / totals.orders) * 100 : 0,
  };
}

function groupBy(rows, key) {
  const groups = new Map();
  rows.forEach((row) => {
    const label = row[key];
    if (!groups.has(label)) {
      groups.set(label, { name: label, revenue: 0, profit: 0, orders: 0, units: 0, returns: 0, category: row.category });
    }
    const group = groups.get(label);
    group.revenue += row.net_revenue;
    group.profit += row.profit;
    group.orders += 1;
    group.units += row.quantity;
    group.returns += row.returned_flag;
  });

  return [...groups.values()]
    .map((item) => ({
      ...item,
      margin: item.revenue ? (item.profit / item.revenue) * 100 : 0,
      returnRate: item.orders ? (item.returns / item.orders) * 100 : 0,
    }))
    .sort((a, b) => b.revenue - a.revenue);
}

function groupMonth(rows) {
  const grouped = groupBy(rows, "month").sort((a, b) => a.name.localeCompare(b.name));
  return grouped.map((item) => ({ month: item.name, revenue: item.revenue, profit: item.profit, orders: item.orders }));
}

function drawLineChart(canvas, points) {
  const context = canvas.getContext("2d");
  const width = canvas.clientWidth;
  const height = Number(canvas.getAttribute("height"));
  canvas.width = width * devicePixelRatio;
  canvas.height = height * devicePixelRatio;
  context.scale(devicePixelRatio, devicePixelRatio);
  context.clearRect(0, 0, width, height);

  const padding = { top: 18, right: 18, bottom: 42, left: 62 };
  const chartWidth = width - padding.left - padding.right;
  const chartHeight = height - padding.top - padding.bottom;
  const max = Math.max(...points.map((point) => point.revenue), 1);
  const min = Math.min(...points.map((point) => point.revenue), 0);
  const range = Math.max(max - min, 1);

  context.strokeStyle = "#d8dee8";
  context.lineWidth = 1;
  context.font = "12px Inter, sans-serif";
  context.fillStyle = "#667085";
  for (let i = 0; i <= 4; i += 1) {
    const y = padding.top + (chartHeight / 4) * i;
    const value = max - (range / 4) * i;
    context.beginPath();
    context.moveTo(padding.left, y);
    context.lineTo(width - padding.right, y);
    context.stroke();
    context.fillText(money.format(value), 8, y + 4);
  }

  if (points.length < 2) {
    context.fillText("Not enough data for selected filters", padding.left, height / 2);
    return;
  }

  const toX = (index) => padding.left + (chartWidth / (points.length - 1)) * index;
  const toY = (value) => padding.top + chartHeight - ((value - min) / range) * chartHeight;

  context.beginPath();
  points.forEach((point, index) => {
    const x = toX(index);
    const y = toY(point.revenue);
    if (index === 0) context.moveTo(x, y);
    else context.lineTo(x, y);
  });
  context.strokeStyle = "#2563eb";
  context.lineWidth = 3;
  context.stroke();

  points.forEach((point, index) => {
    const x = toX(index);
    const y = toY(point.revenue);
    context.fillStyle = "#ffffff";
    context.strokeStyle = "#2563eb";
    context.lineWidth = 2;
    context.beginPath();
    context.arc(x, y, 4, 0, Math.PI * 2);
    context.fill();
    context.stroke();
  });

  const labelEvery = Math.max(1, Math.ceil(points.length / 8));
  context.fillStyle = "#667085";
  points.forEach((point, index) => {
    if (index % labelEvery === 0 || index === points.length - 1) {
      context.fillText(point.month.slice(2), toX(index) - 12, height - 14);
    }
  });
}

function drawDonutChart(canvas, values) {
  const context = canvas.getContext("2d");
  const width = canvas.clientWidth;
  const height = Number(canvas.getAttribute("height"));
  canvas.width = width * devicePixelRatio;
  canvas.height = height * devicePixelRatio;
  context.scale(devicePixelRatio, devicePixelRatio);
  context.clearRect(0, 0, width, height);

  const total = values.reduce((sum, item) => sum + item.revenue, 0);
  const radius = Math.min(width, height) / 2 - 30;
  const centerX = width / 2;
  const centerY = height / 2 - 4;
  let start = -Math.PI / 2;

  values.slice(0, 6).forEach((item, index) => {
    const angle = total ? (item.revenue / total) * Math.PI * 2 : 0;
    context.beginPath();
    context.moveTo(centerX, centerY);
    context.arc(centerX, centerY, radius, start, start + angle);
    context.closePath();
    context.fillStyle = palette[index % palette.length];
    context.fill();
    start += angle;
  });

  context.globalCompositeOperation = "destination-out";
  context.beginPath();
  context.arc(centerX, centerY, radius * 0.58, 0, Math.PI * 2);
  context.fill();
  context.globalCompositeOperation = "source-over";

  context.fillStyle = "#17202a";
  context.font = "700 18px Inter, sans-serif";
  context.textAlign = "center";
  context.fillText(money.format(total), centerX, centerY + 6);
  context.font = "12px Inter, sans-serif";
  context.fillStyle = "#667085";
  context.fillText("category revenue", centerX, centerY + 26);
  context.textAlign = "left";
}

function renderBars(target, values, metric = "revenue") {
  const max = Math.max(...values.map((item) => item[metric]), 1);
  target.innerHTML = values
    .slice(0, 6)
    .map((item, index) => {
      const width = Math.round((item[metric] / max) * 100);
      const value = metric === "margin" ? `${item.margin.toFixed(1)}%` : money.format(item[metric]);
      return `
        <div class="bar-row">
          <div class="bar-meta">
            <span>${item.name}</span>
            <span>${value}</span>
          </div>
          <div class="bar-track"><div class="bar-fill" style="width:${width}%;background:${palette[index % palette.length]}"></div></div>
        </div>
      `;
    })
    .join("");
}

function renderTable(rows) {
  const productRows = groupBy(rows, "product_name").slice(0, 10);
  document.querySelector("#tableCount").textContent = `${productRows.length} products shown`;
  document.querySelector("#productTable").innerHTML = productRows
    .map(
      (item) => `
      <tr>
        <td>${item.name}</td>
        <td>${item.category}</td>
        <td>${money.format(item.revenue)}</td>
        <td>${money.format(item.profit)}</td>
        <td>${number.format(item.orders)}</td>
        <td>${item.margin.toFixed(1)}%</td>
        <td>${item.returnRate.toFixed(1)}%</td>
      </tr>`
    )
    .join("");
}

function renderInsights(rows) {
  const category = groupBy(rows, "category")[0];
  const channel = groupBy(rows, "channel")[0];
  const weakMargin = groupBy(rows, "product_name").sort((a, b) => a.margin - b.margin)[0];
  const highReturn = groupBy(rows, "category").sort((a, b) => b.returnRate - a.returnRate)[0];
  const insights = [
    `${category?.name ?? "Selected category"} leads filtered revenue at ${money.format(category?.revenue ?? 0)}, making it the first place to protect stock availability.`,
    `${channel?.name ?? "Selected channel"} is the strongest channel by revenue; compare its margin before increasing discount spend.`,
    `${weakMargin?.name ?? "Lowest-margin product"} has the lowest product margin in this slice and should be reviewed for pricing, bundling, or shipping cost leakage.`,
    `${highReturn?.name ?? "Highest-return category"} shows the highest return rate, so quality checks and product-page clarity can improve retained revenue.`,
  ];

  document.querySelector("#insightList").innerHTML = insights.map((item) => `<li>${item}</li>`).join("");
}

function render() {
  const rows = filteredRows();
  const totals = summarize(rows);
  const fullRevenue = summary.kpis.revenue;

  document.querySelector("#kpiRevenue").textContent = money.format(totals.revenue);
  document.querySelector("#kpiProfit").textContent = money.format(totals.profit);
  document.querySelector("#kpiOrders").textContent = number.format(totals.orders);
  document.querySelector("#kpiReturns").textContent = `${totals.returnRate.toFixed(1)}%`;
  document.querySelector("#kpiRevenueDelta").textContent = `${((totals.revenue / fullRevenue) * 100).toFixed(1)}% of total revenue`;
  document.querySelector("#kpiMargin").textContent = `${totals.margin.toFixed(1)}% profit margin`;
  document.querySelector("#kpiAov").textContent = `${money.format(totals.aov)} average order value`;
  document.querySelector("#kpiUnits").textContent = `${number.format(totals.units)} units sold`;

  const monthly = groupMonth(rows);
  const last = monthly.at(-1);
  const first = monthly[0];
  const trend = first && last && first.revenue ? ((last.revenue - first.revenue) / first.revenue) * 100 : 0;
  document.querySelector("#trendNote").textContent = `${trend.toFixed(1)}% from first to latest month`;

  drawLineChart(document.querySelector("#trendChart"), monthly);
  drawDonutChart(document.querySelector("#categoryChart"), groupBy(rows, "category"));
  renderBars(document.querySelector("#regionBars"), groupBy(rows, "region"));
  renderBars(document.querySelector("#channelBars"), groupBy(rows, "channel"));
  renderBars(document.querySelector("#segmentBars"), groupBy(rows, "customer_segment"));
  renderTable(rows);
  renderInsights(rows);
}

initializeFilters();
render();
window.addEventListener("resize", render);
