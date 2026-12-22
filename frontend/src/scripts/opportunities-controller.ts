import type { FilterCategoryId, Opportunity } from '../types/opportunity';

type FilterState = Record<FilterCategoryId, string>;

export function initOpportunitiesPage(): void {
  const dataScript = document.getElementById('opportunities-data');
  if (!dataScript?.textContent) return;

  const opportunities: Opportunity[] = JSON.parse(dataScript.textContent);
  const opportunityBySlug = new Map(opportunities.map((item) => [item.slug, item]));

  const state: {
    activeTab: FilterCategoryId;
    filters: FilterState;
    sortDirection: 'asc' | 'desc';
    activeSlug: string | null;
  } = {
    activeTab: 'tags',
    filters: {
      tags: '',
      types: '',
      fees: '',
      locations: '',
      for: ''
    },
    sortDirection: 'asc',
    activeSlug: null
  };

  // DOM references
  const listContainer = document.querySelector<HTMLElement>('[data-opportunities-list]');
  const emptyState = document.querySelector<HTMLElement>('[data-empty-state]');
  const rows = Array.from(document.querySelectorAll<HTMLElement>('[data-opportunity-row]'));

  const tabButtons = Array.from(document.querySelectorAll<HTMLButtonElement>('[data-filter-tab]'));
  const tabPanels = Array.from(document.querySelectorAll<HTMLElement>('[data-filter-panel]'));
  const desktopOptions = Array.from(
    document.querySelectorAll<HTMLButtonElement>('[data-filter-group][data-filter-value]')
  );
  const stripViewport = document.querySelector<HTMLElement>('[data-strip-viewport]');
  const scrollLeftBtn = document.querySelector<HTMLButtonElement>('[data-scroll-left]');
  const scrollRightBtn = document.querySelector<HTMLButtonElement>('[data-scroll-right]');

  // Mobile sheet DOM references
  const openMobileFiltersBtn = document.querySelector<HTMLButtonElement>(
    '[data-open-mobile-filters]'
  );
  const mobileFiltersLabel = document.querySelector<HTMLElement>('[data-mobile-filters-label]');
  const mobileFilterSheet = document.querySelector<HTMLElement>('[data-mobile-filter-sheet]');
  const closeMobileFiltersBtns = Array.from(
    document.querySelectorAll<HTMLButtonElement>('[data-close-mobile-filters]')
  );
  const mobileOptions = Array.from(
    document.querySelectorAll<HTMLButtonElement>(
      '[data-mobile-filter-group][data-mobile-filter-value]'
    )
  );
  const clearAllButtons = Array.from(
    document.querySelectorAll<HTMLButtonElement>('[data-clear-all-filters]')
  );
  const mobileResultsCount = document.querySelector<HTMLElement>('[data-mobile-results-count]');

  // Sort buttons
  const sortDeadlineBtn = document.querySelector<HTMLButtonElement>('[data-sort-deadline]');
  const sortDeadlineMobileBtn = document.querySelector<HTMLButtonElement>(
    '[data-sort-deadline-mobile]'
  );
  const mobileSortLabel = document.querySelector<HTMLElement>('[data-mobile-sort-label]');

  // Drawer DOM references
  const drawer = document.querySelector<HTMLElement>('[data-drawer]');
  const drawerPanel = document.querySelector<HTMLElement>('[data-drawer-panel]');
  const drawerCloseBtns = Array.from(
    document.querySelectorAll<HTMLButtonElement>('[data-drawer-close]')
  );
  const drawerOrg = document.querySelector<HTMLElement>('[data-drawer-org]');
  const drawerTitle = document.querySelector<HTMLElement>('[data-drawer-title]');
  const drawerDeadline = document.querySelector<HTMLElement>('[data-drawer-deadline]');
  const drawerLocation = document.querySelector<HTMLElement>('[data-drawer-location]');
  const drawerFee = document.querySelector<HTMLElement>('[data-drawer-fee]');
  const drawerFor = document.querySelector<HTMLElement>('[data-drawer-for]');
  const drawerDescription = document.querySelector<HTMLElement>('[data-drawer-description]');
  const drawerWho = document.querySelector<HTMLElement>('[data-drawer-who]');
  const drawerFunding = document.querySelector<HTMLElement>('[data-drawer-funding]');
  const drawerProgramme = document.querySelector<HTMLElement>('[data-drawer-programme]');
  const drawerSections = document.querySelector<HTMLElement>('[data-drawer-sections]');
  const drawerSectionWho = document.querySelector<HTMLElement>('[data-drawer-section-who]');
  const drawerSectionFunding = document.querySelector<HTMLElement>('[data-drawer-section-funding]');
  const drawerSectionProgramme = document.querySelector<HTMLElement>(
    '[data-drawer-section-programme]'
  );
  const drawerTags = document.querySelector<HTMLElement>('[data-drawer-tags]');
  const drawerSource = document.querySelector<HTMLAnchorElement>('[data-drawer-source]');
  const drawerApply = document.querySelector<HTMLAnchorElement>('[data-drawer-apply]');

  let lastFocusedElement: HTMLElement | null = null;

  // Compute mobile countdown labels relative to today
  function populateCountdowns(): void {
    const now = new Date();
    const todayUtc = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
    const nodes = document.querySelectorAll<HTMLElement>('[data-deadline-countdown]');

    nodes.forEach((node) => {
      const iso = node.dataset.deadlineCountdown;
      if (!iso) return;
      const [y, m, d] = iso.split('-').map(Number);
      if (!y || !m || !d) return;
      const targetUtc = Date.UTC(y, m - 1, d);
      const diffDays = Math.round((targetUtc - todayUtc) / 86_400_000);

      if (diffDays < 0) {
        node.textContent = 'CERRADA';
      } else if (diffDays === 0) {
        node.textContent = 'HOY';
      } else if (diffDays === 1) {
        node.textContent = 'MAÑANA';
      } else {
        node.textContent = `QUEDAN ${diffDays} DÍAS`;
      }
    });
  }

  function updateStripArrows(): void {
    if (!stripViewport || !scrollLeftBtn || !scrollRightBtn) return;
    const hasOverflow = stripViewport.scrollWidth - stripViewport.clientWidth > 4;
    scrollLeftBtn.hidden = !hasOverflow;
    scrollRightBtn.hidden = !hasOverflow;
  }

  function setActiveTab(tabId: FilterCategoryId): void {
    state.activeTab = tabId;

    tabButtons.forEach((btn) => {
      const id = btn.dataset.filterTab as FilterCategoryId;
      const isOpen = id === tabId;
      btn.classList.toggle('is-open', isOpen);
      btn.setAttribute('aria-selected', String(isOpen));
    });

    tabPanels.forEach((panel) => {
      const id = panel.dataset.filterPanel as FilterCategoryId;
      panel.hidden = id !== tabId;
    });

    if (stripViewport) {
      stripViewport.scrollLeft = 0;
    }

    requestAnimationFrame(updateStripArrows);
  }

  function syncFilterUI(): void {
    // Update desktop category tab labels (renames tab to selected value, like FindArt Platform)
    tabButtons.forEach((btn) => {
      const id = btn.dataset.filterTab as FilterCategoryId;
      const defaultLabel = btn.dataset.defaultLabel ?? id;
      const activeValue = state.filters[id];
      btn.textContent = activeValue || defaultLabel;
      btn.classList.toggle('has-value', Boolean(activeValue));
    });

    // Update desktop strip active buttons
    desktopOptions.forEach((btn) => {
      const group = btn.dataset.filterGroup as FilterCategoryId;
      const val = btn.dataset.filterValue ?? '';
      const isActive = state.filters[group] === val;
      btn.classList.toggle('is-active', isActive);
      btn.setAttribute('aria-pressed', String(isActive));
    });

    // Update mobile sheet pills and radios
    mobileOptions.forEach((btn) => {
      const group = btn.dataset.mobileFilterGroup as FilterCategoryId;
      const val = btn.dataset.mobileFilterValue ?? '';
      const isActive = state.filters[group] === val;
      btn.classList.toggle('is-active', isActive);
      btn.setAttribute('aria-pressed', String(isActive));
    });

    // Update mobile FILTROS trigger count
    const activeCount = Object.values(state.filters).filter(Boolean).length;
    if (mobileFiltersLabel) {
      mobileFiltersLabel.textContent = activeCount > 0 ? `FILTROS (${activeCount})` : 'FILTROS';
    }
  }

  function applyFiltersAndSort(): void {
    let visibleCount = 0;

    rows.forEach((row) => {
      const type = row.dataset.type ?? '';
      const fee = row.dataset.fee ?? '';
      const country = row.dataset.country ?? '';
      const categories: string[] = JSON.parse(row.dataset.categories ?? '[]');
      const audiences: string[] = JSON.parse(row.dataset.audiences ?? '[]');

      const matchesTag = !state.filters.tags || categories.includes(state.filters.tags);
      const matchesType = !state.filters.types || type === state.filters.types;
      const matchesFee = !state.filters.fees || fee === state.filters.fees;
      const matchesLocation = !state.filters.locations || country === state.filters.locations;
      const matchesFor = !state.filters.for || audiences.includes(state.filters.for);

      const isVisible =
        matchesTag && matchesType && matchesFee && matchesLocation && matchesFor;
      row.hidden = !isVisible;
      if (isVisible) visibleCount += 1;
    });

    if (listContainer) {
      const sortedRows = [...rows].sort((a, b) => {
        const dateA = a.dataset.deadline ?? '';
        const dateB = b.dataset.deadline ?? '';
        if (!dateA && !dateB) return 0;
        if (!dateA) return 1;
        if (!dateB) return -1;
        return state.sortDirection === 'asc'
          ? dateA.localeCompare(dateB)
          : dateB.localeCompare(dateA);
      });
      sortedRows.forEach((row) => {
        listContainer.appendChild(row);
      });
    }

    if (emptyState) {
      emptyState.hidden = visibleCount > 0;
    }

    if (mobileResultsCount) {
      mobileResultsCount.textContent = String(visibleCount);
    }

    if (sortDeadlineBtn) {
      const isDesc = state.sortDirection === 'desc';
      sortDeadlineBtn.classList.toggle('is-desc', isDesc);
      sortDeadlineBtn.setAttribute(
        'aria-label',
        isDesc ? 'Ordenar por cierre ascendente' : 'Ordenar por cierre descendente'
      );
    }

    if (sortDeadlineMobileBtn && mobileSortLabel) {
      const isDesc = state.sortDirection === 'desc';
      sortDeadlineMobileBtn.classList.toggle('is-desc', isDesc);
      mobileSortLabel.textContent = isDesc ? 'CIERRE: LEJANOS' : 'CIERRE: PRÓXIMOS';
    }
  }

  function setFilterValue(group: FilterCategoryId, value: string): void {
    state.filters[group] = value;
    syncFilterUI();
    applyFiltersAndSort();
  }

  function clearAllFilters(): void {
    state.filters = { tags: '', types: '', fees: '', locations: '', for: '' };
    syncFilterUI();
    applyFiltersAndSort();
  }

  function toggleSortDirection(): void {
    state.sortDirection = state.sortDirection === 'asc' ? 'desc' : 'asc';
    applyFiltersAndSort();
  }

  // Mobile sheet helpers
  function openMobileSheet(): void {
    if (!mobileFilterSheet) return;
    mobileFilterSheet.hidden = false;
    openMobileFiltersBtn?.setAttribute('aria-expanded', 'true');
    document.body.classList.add('scroll-locked');
  }

  function closeMobileSheet(): void {
    if (!mobileFilterSheet) return;
    mobileFilterSheet.hidden = true;
    openMobileFiltersBtn?.setAttribute('aria-expanded', 'false');
    if (drawer?.hidden) {
      document.body.classList.remove('scroll-locked');
    }
  }

  // Drawer helpers
  function renderArrowList(container: HTMLElement | null, items: string[]): void {
    if (!container) return;
    container.innerHTML = '';
    items.forEach((text) => {
      const li = document.createElement('li');
      li.className = 'detail-list-item';

      const arrow = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      arrow.setAttribute('class', 'detail-arrow');
      arrow.setAttribute('width', '12');
      arrow.setAttribute('height', '12');
      arrow.setAttribute('viewBox', '0 0 12 12');
      arrow.setAttribute('fill', 'none');
      arrow.setAttribute('aria-hidden', 'true');
      arrow.innerHTML =
        '<path d="M1.5 6H10.5M10.5 6L6.75 2.25M10.5 6L6.75 9.75" stroke="currentColor" stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round" />';

      const span = document.createElement('span');
      span.textContent = text;

      li.append(arrow, span);
      container.appendChild(li);
    });
  }

  function openDrawer(slug: string, updateHistory = true): void {
    const opportunity = opportunityBySlug.get(slug);
    if (!opportunity || !drawer) return;

    lastFocusedElement = document.activeElement as HTMLElement | null;
    state.activeSlug = slug;

    if (drawerOrg) drawerOrg.textContent = opportunity.organization;
    if (drawerTitle) drawerTitle.textContent = opportunity.title;
    if (drawerDeadline) drawerDeadline.textContent = opportunity.deadlineDetail;
    if (drawerLocation) drawerLocation.textContent = opportunity.location;
    if (drawerFee) drawerFee.textContent = opportunity.feeDetail;
    if (drawerFor) drawerFor.textContent = opportunity.forSummary;
    if (drawerDescription) drawerDescription.textContent = opportunity.description;

    renderArrowList(drawerWho, opportunity.whoCanApply);
    renderArrowList(drawerFunding, opportunity.fundingAndCosts);
    renderArrowList(drawerProgramme, opportunity.programmeAndApplication);

    const hasWho = opportunity.whoCanApply.length > 0;
    const hasFunding = opportunity.fundingAndCosts.length > 0;
    const hasProgramme = opportunity.programmeAndApplication.length > 0;
    if (drawerSectionWho) drawerSectionWho.hidden = !hasWho;
    if (drawerSectionFunding) drawerSectionFunding.hidden = !hasFunding;
    if (drawerSectionProgramme) drawerSectionProgramme.hidden = !hasProgramme;
    if (drawerSections) drawerSections.hidden = !(hasWho || hasFunding || hasProgramme);

    if (drawerTags) {
      drawerTags.innerHTML = '';
      const tagLabels = Array.from(
        new Set(
          [opportunity.type, opportunity.country, ...opportunity.categories.slice(0, 3)].filter(
            (label) => Boolean(label) && label !== 'Sin especificar'
          )
        )
      );
      tagLabels.forEach((tagText) => {
        const tag = document.createElement('span');
        tag.className = 'drawer-tag';
        tag.textContent = tagText;
        drawerTags.appendChild(tag);
      });
    }

    if (drawerSource) {
      drawerSource.href = opportunity.sourceUrl;
      drawerSource.textContent = opportunity.sourceName
        ? `Ver en ${opportunity.sourceName} \u2197`
        : 'Fuente original \u2197';
    }

    if (drawerApply) {
      drawerApply.href = opportunity.externalUrl || opportunity.sourceUrl;
    }

    drawer.hidden = false;
    document.body.classList.add('scroll-locked');
    if (drawerPanel) {
      drawerPanel.scrollTop = 0;
      drawerPanel.focus();
    }

    if (updateHistory) {
      const url = new URL(window.location.href);
      url.searchParams.set('opp', slug);
      window.history.pushState({ opp: slug }, '', url);
    }
  }

  function closeDrawer(updateHistory = true): void {
    if (!drawer || drawer.hidden) return;
    drawer.hidden = true;
    state.activeSlug = null;

    if (mobileFilterSheet?.hidden ?? true) {
      document.body.classList.remove('scroll-locked');
    }

    if (updateHistory) {
      const url = new URL(window.location.href);
      url.searchParams.delete('opp');
      window.history.pushState({}, '', url);
    }

    lastFocusedElement?.focus();
    lastFocusedElement = null;
  }

  // Event listeners: Desktop filter tabs & strip
  tabButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const id = btn.dataset.filterTab as FilterCategoryId;
      setActiveTab(id);
    });
  });

  desktopOptions.forEach((btn) => {
    btn.addEventListener('click', () => {
      const group = btn.dataset.filterGroup as FilterCategoryId;
      const val = btn.dataset.filterValue ?? '';
      setFilterValue(group, val);
    });
  });

  scrollLeftBtn?.addEventListener('click', () => {
    stripViewport?.scrollBy({ left: -260, behavior: 'smooth' });
  });

  scrollRightBtn?.addEventListener('click', () => {
    stripViewport?.scrollBy({ left: 260, behavior: 'smooth' });
  });

  if (stripViewport && 'ResizeObserver' in window) {
    const resizeObserver = new ResizeObserver(() => {
      requestAnimationFrame(updateStripArrows);
    });
    resizeObserver.observe(stripViewport);
  }

  // Event listeners: Mobile filter sheet
  openMobileFiltersBtn?.addEventListener('click', openMobileSheet);
  closeMobileFiltersBtns.forEach((btn) => {
    btn.addEventListener('click', closeMobileSheet);
  });

  mobileOptions.forEach((btn) => {
    btn.addEventListener('click', () => {
      const group = btn.dataset.mobileFilterGroup as FilterCategoryId;
      const val = btn.dataset.mobileFilterValue ?? '';
      setFilterValue(group, val);
    });
  });

  clearAllButtons.forEach((btn) => {
    btn.addEventListener('click', clearAllFilters);
  });

  // Event listeners: Sort
  sortDeadlineBtn?.addEventListener('click', toggleSortDirection);
  sortDeadlineMobileBtn?.addEventListener('click', toggleSortDirection);

  // Event listeners: Opportunity rows & drawer
  rows.forEach((row) => {
    const slug = row.dataset.slug;
    if (!slug) return;

    row.addEventListener('click', (event) => {
      const target = event.target as HTMLElement;
      const anchor = target.closest('a');

      // Preserve native open-in-new-tab behavior when modifier keys are held
      if (anchor && (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey)) {
        return;
      }

      if (anchor) {
        event.preventDefault();
      }
      openDrawer(slug);
    });

    row.addEventListener('keydown', (event) => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        openDrawer(slug);
      }
    });
  });

  drawerCloseBtns.forEach((btn) => {
    btn.addEventListener('click', () => closeDrawer());
  });

  document.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape') return;
    if (drawer && !drawer.hidden) {
      closeDrawer();
    } else if (mobileFilterSheet && !mobileFilterSheet.hidden) {
      closeMobileSheet();
    }
  });

  window.addEventListener('popstate', () => {
    const params = new URLSearchParams(window.location.search);
    const slug = params.get('opp');
    if (slug && opportunityBySlug.has(slug)) {
      openDrawer(slug, false);
    } else {
      closeDrawer(false);
    }
  });

  // Initial hydration
  populateCountdowns();
  syncFilterUI();
  applyFiltersAndSort();
  requestAnimationFrame(updateStripArrows);

  // Open drawer if landed directly on /?opp=<slug>
  const initialSlug = new URLSearchParams(window.location.search).get('opp');
  if (initialSlug && opportunityBySlug.has(initialSlug)) {
    openDrawer(initialSlug, false);
  }
}
