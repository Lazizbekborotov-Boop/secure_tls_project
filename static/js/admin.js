document.addEventListener("DOMContentLoaded", () => {
    const searchInput = document.getElementById("userSearch");
    const roleFilter = document.getElementById("roleFilter");
    const certFilter = document.getElementById("certFilter");
    const tbody = document.getElementById("usersTableBody");
    const noResultsMessage = document.getElementById("noResultsMessage");
    const deleteForms = document.querySelectorAll(".delete-user-form");
    const sortableHeaders = document.querySelectorAll(".sortable");
    const prevPageBtn = document.getElementById("prevPageBtn");
    const nextPageBtn = document.getElementById("nextPageBtn");
    const pageIndicator = document.getElementById("pageIndicator");
    const toast = document.getElementById("toast");

    if (!tbody) return;

    let rows = Array.from(tbody.querySelectorAll(".user-row"));
    let filteredRows = [...rows];
    let currentPage = 1;
    const rowsPerPage = 5;
    let currentSort = { key: null, direction: "asc" };

    function getDatasetValue(row, key) {
        return row.dataset[key] ?? "";
    }

    function compareValues(a, b, isNumeric = false) {
        if (isNumeric) {
            return Number(a) - Number(b);
        }
        return String(a).localeCompare(String(b), "uz", {
            numeric: true,
            sensitivity: "base",
        });
    }

    function renderTable() {
        rows.forEach((row) => {
            row.style.display = "none";
        });

        const totalPages = Math.max(1, Math.ceil(filteredRows.length / rowsPerPage));
        if (currentPage > totalPages) currentPage = totalPages;

        const start = (currentPage - 1) * rowsPerPage;
        const end = start + rowsPerPage;
        const visibleRows = filteredRows.slice(start, end);

        visibleRows.forEach((row) => {
            row.style.display = "";
            tbody.appendChild(row);
        });

        if (noResultsMessage) {
            noResultsMessage.style.display = filteredRows.length === 0 ? "block" : "none";
        }

        if (pageIndicator) {
            pageIndicator.textContent = `${currentPage} / ${totalPages}`;
        }

        if (prevPageBtn) prevPageBtn.disabled = currentPage === 1;
        if (nextPageBtn) nextPageBtn.disabled = currentPage === totalPages || filteredRows.length === 0;
    }

    function sortRows(key, direction = "asc", rerender = true) {
        const numericKeys = ["id", "cert_days_left"];
        const isNumeric = numericKeys.includes(key);

        filteredRows.sort((rowA, rowB) => {
            const valueA = getDatasetValue(rowA, key);
            const valueB = getDatasetValue(rowB, key);

            const result = compareValues(valueA, valueB, isNumeric);
            return direction === "asc" ? result : -result;
        });

        currentSort = { key, direction };

        sortableHeaders.forEach((header) => {
            header.classList.remove("sort-asc", "sort-desc");
            if (header.dataset.sort === key) {
                header.classList.add(direction === "asc" ? "sort-asc" : "sort-desc");
            }
        });

        if (rerender) {
            currentPage = 1;
            renderTable();
        }
    }

    function applyFilters() {
        const searchValue = (searchInput?.value || "").trim().toLowerCase();
        const roleValue = roleFilter?.value || "all";
        const certValue = certFilter?.value || "all";

        filteredRows = rows.filter((row) => {
            const username = (row.dataset.username || "").toLowerCase();
            const role = row.dataset.role || "";
            const certStatus = row.dataset.cert_status || "";
            const serial = (row.dataset.cert_serial || "").toLowerCase();

            const matchesSearch =
                !searchValue ||
                username.includes(searchValue) ||
                serial.includes(searchValue);

            const matchesRole =
                roleValue === "all" || role === roleValue;

            const matchesCert =
                certValue === "all" || certStatus === certValue;

            return matchesSearch && matchesRole && matchesCert;
        });

        if (currentSort.key) {
            sortRows(currentSort.key, currentSort.direction, false);
        }

        currentPage = 1;
        renderTable();
    }

    if (searchInput) {
        searchInput.addEventListener("input", applyFilters);
    }

    if (roleFilter) {
        roleFilter.addEventListener("change", applyFilters);
    }

    if (certFilter) {
        certFilter.addEventListener("change", applyFilters);
    }

    sortableHeaders.forEach((header) => {
        header.addEventListener("click", () => {
            const key = header.dataset.sort;
            if (!key) return;

            let direction = "asc";
            if (currentSort.key === key && currentSort.direction === "asc") {
                direction = "desc";
            }

            sortRows(key, direction);
        });
    });

    if (prevPageBtn) {
        prevPageBtn.addEventListener("click", () => {
            if (currentPage > 1) {
                currentPage--;
                renderTable();
            }
        });
    }

    if (nextPageBtn) {
        nextPageBtn.addEventListener("click", () => {
            const totalPages = Math.max(1, Math.ceil(filteredRows.length / rowsPerPage));
            if (currentPage < totalPages) {
                currentPage++;
                renderTable();
            }
        });
    }

    deleteForms.forEach((form) => {
        form.addEventListener("submit", (event) => {
            const username = form.dataset.username || "shu foydalanuvchi";
            const confirmed = window.confirm(
                `"${username}" foydalanuvchisini o‘chirishni tasdiqlaysizmi?`
            );

            if (!confirmed) {
                event.preventDefault();
            }
        });
    });

    if (toast) {
        setTimeout(() => {
            toast.classList.add("toast-show");
        }, 100);

        setTimeout(() => {
            toast.classList.remove("toast-show");
        }, 3500);
    }

    applyFilters();
});