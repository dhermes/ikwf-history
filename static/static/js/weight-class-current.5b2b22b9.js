(() => {
  const tableBody = document.getElementById("athlete-rows");
  const rows = Array.from(tableBody.querySelectorAll("tr"));

  const sectionalFilter = document.getElementById("sectional-filter");
  const primaryFilter = document.getElementById("primary-filter");
  const pageSizeFilter = document.getElementById("page-size-filter");

  const resultCount = document.getElementById("result-count");
  const pageStatus = document.getElementById("page-status");
  const previousButton = document.getElementById("previous-page");
  const nextButton = document.getElementById("next-page");

  const DEFAULT_PAGE = 1;
  const DEFAULT_PAGE_SIZE = 20;
  const VALID_PAGE_SIZES = [10, 20, 50, 100, 200];

  const SECTIONALS = [
    "Central",
    "Central Chicago",
    "North",
    "North Chicago",
    "South",
    "South Chicago",
    "West",
    "West Chicago",
  ];

  // One shared tooltip, outside the table wrapper.
  const sharedTooltip = document.createElement("div");
  sharedTooltip.className = "athlete-tooltip";
  document.body.append(sharedTooltip);

  function hideTooltip() {
    sharedTooltip.style.display = "none";
    delete sharedTooltip.dataset.target;
  }

  function showTooltip(cell, content) {
    sharedTooltip.replaceChildren(
      ...Array.from(content.cloneNode(true).childNodes),
    );
    sharedTooltip.style.display = "block";

    const cellRect = cell.getBoundingClientRect();
    const tooltipRect = sharedTooltip.getBoundingClientRect();

    const padding = 12;
    const gap = 8;

    // Center horizontally over the cell, clamping to the viewport.
    const maxLeft = window.innerWidth - tooltipRect.width - padding;
    const left = Math.max(
      padding,
      Math.min(
        cellRect.left + cellRect.width / 2 - tooltipRect.width / 2,
        maxLeft,
      ),
    );

    // Prefer above the cell, but move below when there isn't enough room.
    let top;

    if (cellRect.top >= tooltipRect.height + gap + padding) {
      top = cellRect.top - tooltipRect.height - gap;
    } else {
      top = cellRect.bottom + gap;

      // Keep the tooltip inside the viewport if below is tight too.
      const maxTop = window.innerHeight - tooltipRect.height - padding;
      top = Math.min(top, maxTop);
      top = Math.max(padding, top);
    }

    sharedTooltip.style.left = `${left}px`;
    sharedTooltip.style.top = `${top}px`;
  }

  function attachTooltip(cell, content) {
    cell.addEventListener("mouseenter", () => {
      if (window.matchMedia("(hover: hover)").matches) {
        showTooltip(cell, content);
      }
    });

    cell.addEventListener("mouseleave", () => {
      if (window.matchMedia("(hover: hover)").matches) {
        hideTooltip();
      }
    });

    cell.addEventListener("click", (event) => {
      if (window.matchMedia("(hover: hover)").matches) {
        return;
      }

      event.stopPropagation();

      if (
        sharedTooltip.dataset.target ===
        String(rows.indexOf(cell.parentElement)) + ":" + cell.cellIndex
      ) {
        hideTooltip();
        return;
      }

      sharedTooltip.dataset.target =
        String(rows.indexOf(cell.parentElement)) + ":" + cell.cellIndex;
      showTooltip(cell, content);
    });
  }

  // Parse and render win/loss records.
  function parseRecordTooltip(tooltipJSON) {
    if (!tooltipJSON) {
      return null;
    }

    try {
      return JSON.parse(tooltipJSON);
    } catch {
      return null;
    }
  }

  function renderRecordTooltip(items) {
    if (items === null || items.length === 0) {
      return null;
    }

    const tooltip = document.createElement("div");

    for (const item of items) {
      const entry = document.createElement("div");
      entry.className = "athlete-tooltip-entry";

      const division = document.createElement("span");
      division.className = "athlete-tooltip-key";
      division.textContent = item.division;

      const record = document.createElement("span");
      record.className = "athlete-tooltip-value";
      record.textContent = item.record;

      entry.append(division, record);
      tooltip.append(entry);
    }

    return tooltip;
  }

  // Parse and render weigh-in history.
  function parseWeighInTooltip(tooltipJSON) {
    if (!tooltipJSON) {
      return null;
    }

    try {
      return JSON.parse(tooltipJSON);
    } catch {
      return null;
    }
  }

  function renderWeighInTooltip(items) {
    if (items === null || items.length === 0) {
      return null;
    }

    const tooltip = document.createElement("div");

    for (const item of items) {
      const entry = document.createElement("div");
      entry.className = "athlete-tooltip-entry";

      const eventDate = document.createElement("span");
      eventDate.className = "athlete-tooltip-key";
      eventDate.textContent = item.event_date;

      const weight = document.createElement("span");
      weight.className = "athlete-tooltip-value";
      weight.textContent = item.weight === null ? "-" : item.weight;

      entry.append(eventDate, weight);
      tooltip.append(entry);
    }

    return tooltip;
  }

  // Attach tooltips to the appropriate cells.
  for (const row of rows) {
    const recordTooltipItems = parseRecordTooltip(
      row.dataset.winLossByDivision,
    );
    const recordTooltip = renderRecordTooltip(recordTooltipItems);

    const weighInTooltipItems = parseWeighInTooltip(row.dataset.weighIns);
    const weighInTooltip = renderWeighInTooltip(weighInTooltipItems);

    if (recordTooltip !== null) {
      for (const cell of [row.cells[3], row.cells[4]]) {
        attachTooltip(cell, recordTooltip);
      }
    }

    if (weighInTooltip !== null) {
      attachTooltip(row.cells[6], weighInTooltip);
    }
  }

  // Hide the tooltip if the page moves underneath it.
  window.addEventListener("scroll", hideTooltip, true);
  window.addEventListener("resize", hideTooltip);
  document.addEventListener("click", hideTooltip);

  function readState() {
    const params = new URLSearchParams(window.location.search);

    const requestedPage = Number.parseInt(params.get("page"), 10);
    const requestedPageSize = Number.parseInt(params.get("page_size"), 10);
    const requestedSectional = params.get("sectional") || "all";
    const requestedPrimary = params.get("primary");

    return {
      page:
        Number.isInteger(requestedPage) && requestedPage > 0
          ? requestedPage
          : DEFAULT_PAGE,

      pageSize: VALID_PAGE_SIZES.includes(requestedPageSize)
        ? requestedPageSize
        : DEFAULT_PAGE_SIZE,

      sectional: SECTIONALS.includes(requestedSectional)
        ? requestedSectional
        : "all",

      primary: requestedPrimary !== "false",
    };
  }

  function writeState(state, replace = false) {
    const url = new URL(window.location.href);

    const defaults = {
      page: DEFAULT_PAGE,
      page_size: DEFAULT_PAGE_SIZE,
      sectional: "all",
      primary: true,
    };

    const values = {
      page: state.page,
      page_size: state.pageSize,
      sectional: state.sectional,
      primary: state.primary,
    };

    for (const [key, value] of Object.entries(values)) {
      if (value === defaults[key]) {
        url.searchParams.delete(key);
      } else {
        url.searchParams.set(key, String(value));
      }
    }

    const method = replace ? "replaceState" : "pushState";
    window.history[method](null, "", url);

    render();
  }

  function render() {
    hideTooltip();

    const state = readState();

    // Keep controls synchronized with the URL.
    sectionalFilter.value = state.sectional;
    primaryFilter.checked = state.primary;
    pageSizeFilter.value = String(state.pageSize);

    // Apply filters without changing the original row order.
    const matchingRows = rows.filter((row) => {
      const matchesPrimary = !state.primary || row.dataset.primary === "true";

      const matchesSectional =
        state.sectional === "all" || row.dataset.sectional === state.sectional;

      return matchesPrimary && matchesSectional;
    });

    const totalRows = matchingRows.length;
    const totalPages = Math.max(1, Math.ceil(totalRows / state.pageSize));

    // Clamp the page if filters have reduced the result count.
    const page = Math.min(state.page, totalPages);

    if (page !== state.page) {
      writeState({ ...state, page }, true);
      return;
    }

    const start = (page - 1) * state.pageSize;
    const end = Math.min(start + state.pageSize, totalRows);
    const visibleRows = new Set(matchingRows.slice(start, end));

    // Hide every row except the current page.
    for (const row of rows) {
      row.hidden = !visibleRows.has(row);
    }

    // Update counts and pagination.
    resultCount.textContent =
      totalRows === 0
        ? "No athletes found"
        : `Showing ${start + 1}-${end} of ${totalRows} athletes`;

    pageStatus.textContent = `Page ${page} of ${totalPages}`;

    previousButton.disabled = page <= 1;
    nextButton.disabled = page >= totalPages;
  }

  function updateFilters() {
    const state = readState();

    writeState({
      ...state,
      page: DEFAULT_PAGE,
      sectional: sectionalFilter.value,
      primary: primaryFilter.checked,
      pageSize: Number(pageSizeFilter.value),
    });
  }

  sectionalFilter.addEventListener("change", updateFilters);
  primaryFilter.addEventListener("change", updateFilters);
  pageSizeFilter.addEventListener("change", updateFilters);

  previousButton.addEventListener("click", () => {
    const state = readState();

    writeState({
      ...state,
      page: Math.max(DEFAULT_PAGE, state.page - 1),
    });
  });

  nextButton.addEventListener("click", () => {
    const state = readState();

    writeState({
      ...state,
      page: state.page + 1,
    });
  });

  // Restore the view when navigating with browser Back / Forward.
  window.addEventListener("popstate", render);

  // Normalize the initial URL, including all four query parameters.
  writeState(readState(), true);
})();
