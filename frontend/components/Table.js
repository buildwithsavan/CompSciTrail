/**
 * Create a structured data table element.
 */
export function createTable({
    columns = [],
    rows = [],
    emptyMessage = "No records available.",
    onRowClick = null,
} = {}) {
    const container = document.createElement("div");
    container.className = "cst-table-wrap";

    const table = document.createElement("table");
    table.className = "cst-table";

    const thead = document.createElement("thead");
    const headerRow = document.createElement("tr");
    for (const column of columns) {
        const th = document.createElement("th");
        th.textContent = column.label ?? column.key ?? "";
        headerRow.appendChild(th);
    }
    thead.appendChild(headerRow);
    table.appendChild(thead);

    const tbody = document.createElement("tbody");
    if (!rows.length) {
        const emptyRow = document.createElement("tr");
        const emptyCell = document.createElement("td");
        emptyCell.className = "cst-table__empty";
        emptyCell.colSpan = Math.max(columns.length, 1);
        emptyCell.textContent = emptyMessage;
        emptyRow.appendChild(emptyCell);
        tbody.appendChild(emptyRow);
    } else {
        for (const row of rows) {
            const tr = document.createElement("tr");
            if (typeof onRowClick === "function") {
                tr.className = "cst-table__row--clickable";
                tr.addEventListener("click", () => onRowClick(row));
            }
            for (const column of columns) {
                const td = document.createElement("td");
                if (typeof column.render === "function") {
                    const rendered = column.render(row);
                    if (rendered instanceof Node) {
                        td.appendChild(rendered);
                    } else {
                        td.textContent = rendered ?? "";
                    }
                } else {
                    const value = row?.[column.key];
                    td.textContent = value !== undefined && value !== null ? String(value) : "";
                }
                tr.appendChild(td);
            }
            tbody.appendChild(tr);
        }
    }

    table.appendChild(tbody);
    container.appendChild(table);
    return container;
}
