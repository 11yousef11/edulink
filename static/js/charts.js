let library = null;

function color(name) {
    return getComputedStyle(root).getPropertyValue(name);
}

function splitLabel(text) {
    const lines = [];
    for (const word of text.split(" ")) {
        const last = lines.length - 1;
        if (lines.length && lines[last].length + word.length < 20) {
            lines[last] += " " + word;
        } else {
            lines.push(word);
        }
    }
    return lines;
}

function drawChart(box) {
    const rows = [...box.querySelectorAll("tr")];
    const sideways = box.classList.contains("sideways");
    const labels = rows.map(function (row) {
        return splitLabel(row.dataset.label);
    });
    const values = rows.map(function (row) {
        return parseInt(row.cells[1].textContent);
    });
    const names = {
        border: { color: function () { return color("--line-strong"); } },
        grid: { display: false },
        ticks: { color: function () { return color("--ink-2"); }, maxRotation: 0, autoSkip: !sideways }
    };
    const numbers = {
        beginAtZero: true,
        border: { display: false },
        grid: { color: function () { return color("--line"); } },
        ticks: { color: function () { return color("--ink-3"); }, precision: 0, maxTicksLimit: 5 }
    };
    const canvas = document.createElement("canvas");
    canvas.setAttribute("aria-hidden", "true");
    box.append(canvas);
    new Chart(canvas, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: function () { return color("--bar"); },
                hoverBackgroundColor: function () { return color("--blue"); },
                borderRadius: 4,
                maxBarThickness: 24
            }]
        },
        options: {
            indexAxis: sideways ? "y" : "x",
            maintainAspectRatio: false,
            animation: calm.matches ? false : { duration: 500 },
            interaction: { mode: "index", axis: sideways ? "y" : "x", intersect: false },
            scales: sideways ? { x: numbers, y: names } : { x: names, y: numbers },
            plugins: {
                legend: { display: false },
                tooltip: {
                    displayColors: false,
                    padding: 10,
                    backgroundColor: function () { return color("--ink"); },
                    titleColor: function () { return color("--bg"); },
                    bodyColor: function () { return color("--bg"); },
                    callbacks: {
                        title: function (items) { return rows[items[0].dataIndex].cells[0].textContent; },
                        label: function (item) { return rows[item.dataIndex].cells[1].textContent; }
                    }
                }
            }
        }
    });
}

function showCharts() {
    const boxes = document.querySelectorAll(".chart:not(:has(canvas))");
    if (window.Chart) {
        Chart.defaults.font.family = "Instrument Sans";
        Chart.defaults.font.size = 13;
        for (const chart of Object.values(Chart.instances)) {
            if (!chart.canvas.isConnected) {
                chart.destroy();
            }
        }
        boxes.forEach(drawChart);
    } else if (boxes.length && !library) {
        library = document.createElement("script");
        library.src = boxes[0].dataset.library;
        library.addEventListener("load", function () {
            document.fonts.ready.then(showCharts);
        });
        document.head.append(library);
    }
}

function repaintCharts() {
    if (window.Chart) {
        for (const chart of Object.values(Chart.instances)) {
            chart.update("none");
        }
    }
}

new MutationObserver(showCharts).observe(document.body, { childList: true, subtree: true });
new MutationObserver(repaintCharts).observe(root, { attributeFilter: ["data-theme"] });
showCharts();
