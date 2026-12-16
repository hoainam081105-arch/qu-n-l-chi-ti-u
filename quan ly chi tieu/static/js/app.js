/**
 * MONEYFLOW - CLIENT JAVASCRIPT
 * Handles SPA Tabs, Modals, Toasts, Fast Math Calculation, Filtering & CSV Export
 */

document.addEventListener('DOMContentLoaded', function () {
  initTabs();
  initCalculatorPreview();
  initAmountChips();
  initTransactionFilter();
  initGoalFilter();
  initModals();
  initSidebarMobile();
  initToasts();
});

/* ==========================================================================
   1. SPA TABS SWITCHING (Dashboard, Transactions, Statistics)
   ========================================================================== */
function initTabs() {
  const tabBtns = document.querySelectorAll('.tab-btn');
  const sections = document.querySelectorAll('.spa-section');

  if (!tabBtns.length || !sections.length) return;

  function switchTab(targetTabId) {
    tabBtns.forEach(btn => {
      const tab = btn.getAttribute('data-tab');
      if (tab === targetTabId) {
        btn.classList.add('active');
      } else {
        btn.classList.remove('active');
      }
    });

    sections.forEach(sec => {
      if (sec.id === `section-${targetTabId}`) {
        sec.classList.remove('hidden');
        sec.classList.add('animate-fade-in');
      } else {
        sec.classList.add('hidden');
        sec.classList.remove('animate-fade-in');
      }
    });

    // Update URL hash without jumping
    if (history.pushState) {
      history.pushState(null, null, `#${targetTabId}`);
    } else {
      location.hash = `#${targetTabId}`;
    }

    // Trigger chart resize if switching to statistics or dashboard
    if (window.cashflowChart) {
      setTimeout(() => window.cashflowChart.resize(), 100);
    }
  }

  tabBtns.forEach(btn => {
    btn.addEventListener('click', function () {
      const tab = this.getAttribute('data-tab');
      switchTab(tab);
    });
  });

  // Check URL hash on page load
  const hash = window.location.hash.replace('#', '');
  if (hash && document.getElementById(`section-${hash}`)) {
    switchTab(hash);
  }

  // Global helper for "Xem tất cả" button
  window.navigateToTab = function(tabName) {
    switchTab(tabName);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };
}

/* ==========================================================================
   2. FAST SMART CALCULATOR PREVIEW (50k + 25k, 1.5tr, 100,000)
   ========================================================================== */
function parseSmartMath(str) {
  if (!str) return null;
  let raw = String(str).toLowerCase().trim();
  if (!raw) return null;

  // Remove currency marks
  raw = raw.replace(/[₫đ$]|vnd|vnđ/g, '').trim();

  // Normalize commas in numbers with abbreviations (e.g., 1,5tr -> 1.5tr)
  raw = raw.replace(/(\d+),(\d+)(?=\s*(tr|triệu|trieu|m|k|nghìn|nghin|tỷ|ty|b))/g, '$1.$2');

  // Strip standard thousands commas (100,000 -> 100000)
  raw = raw.replace(/(?<=\d),(?=\d{3}(?:\D|$))/g, '');

  // Strip Vietnamese thousands separator dots (100.000 -> 100000)
  raw = raw.replace(/(?<=\d)\.(?=\d{3}(?:\D|$))/g, '');

  // Remaining commas to dots
  raw = raw.replace(/,/g, '.');

  // Currency multiplier substitutions
  raw = raw.replace(/(\d+(?:\.\d+)?)\s*(?:tỷ|ty|b)\b/g, '($1*1000000000)');
  raw = raw.replace(/(\d+(?:\.\d+)?)\s*(?:triệu|trieu|tr|m)\b/g, '($1*1000000)');
  raw = raw.replace(/(\d+(?:\.\d+)?)\s*(?:nghìn|nghin|k)\b/g, '($1*1000)');

  // Validate allowed characters for safe calculation
  if (!/^[\d\s\+\-\*\/\(\)\.]+$/.test(raw)) {
    return null;
  }

  try {
    // Safe evaluation using Function
    const result = Function(`'use strict'; return (${raw})`)();
    if (typeof result === 'number' && !isNaN(result) && isFinite(result)) {
      return Math.max(0, result);
    }
  } catch (e) {
    return null;
  }
  return null;
}

function formatVND(num) {
  if (num === null || isNaN(num)) return '0 ₫';
  return Math.round(num).toLocaleString('vi-VN') + ' ₫';
}

function initCalculatorPreview() {
  const inputs = document.querySelectorAll('.calc-input, input[name="amount"], input[name="balance"], input[name="target_amount"], input[name="amount_limit"]');

  inputs.forEach(input => {
    // Create preview box if not existing
    let previewBox = input.parentNode.querySelector('.calc-preview-box');
    if (!previewBox) {
      previewBox = document.createElement('div');
      previewBox.className = 'calc-preview-box';
      input.parentNode.appendChild(previewBox);
    }

    function updatePreview() {
      const val = input.value.trim();
      if (!val) {
        previewBox.style.display = 'none';
        return;
      }

      const calculated = parseSmartMath(val);
      if (calculated !== null) {
        previewBox.innerHTML = `<i class="fa-solid fa-calculator mr-1"></i> Tính nhanh: <strong>${formatVND(calculated)}</strong>`;
        previewBox.style.display = 'block';
      } else {
        previewBox.style.display = 'none';
      }
    }

    input.addEventListener('input', updatePreview);
    input.addEventListener('focus', updatePreview);
  });
}

/* ==========================================================================
   3. QUICK AMOUNT CHIPS (+50k, +100k, +200k, +500k, +1tr)
   ========================================================================== */
function initAmountChips() {
  document.querySelectorAll('.amount-chip').forEach(chip => {
    chip.addEventListener('click', function () {
      const targetSelector = this.getAttribute('data-target') || 'input[name="amount"]';
      const valToAdd = this.getAttribute('data-val');
      const input = document.querySelector(targetSelector);

      if (!input) return;

      const currentVal = input.value.trim();
      if (!currentVal || currentVal === '0') {
        input.value = valToAdd;
      } else {
        input.value = `${currentVal} + ${valToAdd}`;
      }

      // Trigger input event to re-evaluate preview
      input.dispatchEvent(new Event('input', { bubbles: true }));
      input.focus();
    });
  });
}

/* ==========================================================================
   4. TRANSACTIONS 3-COLUMN FILTER & INSTANT SEARCH
   ========================================================================== */
function initTransactionFilter() {
  const searchInput = document.getElementById('txSearchInput');
  const filterType = document.getElementById('txFilterType');
  const filterCategory = document.getElementById('txFilterCategory');
  const filterWallet = document.getElementById('txFilterWallet');
  const tableBody = document.getElementById('txTableBody');
  const emptyState = document.getElementById('txEmptyState');
  const visibleCountBadge = document.getElementById('txVisibleCount');

  const incomeSumBadge = document.getElementById('txFilterIncomeSum');
  const expenseSumBadge = document.getElementById('txFilterExpenseSum');
  const netSumBadge = document.getElementById('txFilterNetSum');

  const dateChips = document.querySelectorAll('[data-date-chip]');
  let activeDateRange = 'all';

  if (!tableBody) return;

  function formatMoney(num) {
    return Math.round(num).toLocaleString('vi-VN') + ' ₫';
  }

  function getTodayString() {
    const d = new Date();
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    return `${y}-${m}-${day}`;
  }

  function getSevenDaysAgoString() {
    const d = new Date();
    d.setDate(d.getDate() - 7);
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    return `${y}-${m}-${day}`;
  }

  function getCurrentMonthPrefix() {
    const d = new Date();
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, '0');
    return `${y}-${m}`;
  }

  function applyFilter() {
    const q = (searchInput ? searchInput.value : '').toLowerCase().trim();
    const typeVal = filterType ? filterType.value.toLowerCase() : 'all';
    const catVal = filterCategory ? filterCategory.value.toLowerCase() : 'all';
    const walletVal = filterWallet ? filterWallet.value.toLowerCase() : 'all';

    const todayStr = getTodayString();
    const sevenDaysAgoStr = getSevenDaysAgoString();
    const curMonthPrefix = getCurrentMonthPrefix();

    const rows = tableBody.querySelectorAll('tr[data-tx-row]');
    let visibleCount = 0;
    let totalIncome = 0;
    let totalExpense = 0;

    rows.forEach(row => {
      const text = row.innerText.toLowerCase();
      const rType = (row.getAttribute('data-type') || '').toLowerCase();
      const rCat = (row.getAttribute('data-category') || '').toLowerCase();
      const rWallet = (row.getAttribute('data-wallet') || '').toLowerCase();
      const rDate = (row.getAttribute('data-date') || '').trim();

      // Check search query
      const matchSearch = !q || text.includes(q);

      // Check type (support both English and Vietnamese)
      let matchType = (typeVal === 'all');
      if (!matchType) {
        if (typeVal === 'income' && (rType === 'income' || rType.includes('thu'))) {
          matchType = true;
        } else if (typeVal === 'expense' && (rType === 'expense' || rType.includes('chi'))) {
          matchType = true;
        }
      }

      // Check category
      const matchCat = (catVal === 'all') || (rCat === catVal);

      // Check wallet
      const matchWallet = (walletVal === 'all') || (rWallet === walletVal);

      // Check date chip
      let matchDate = true;
      if (activeDateRange === 'today') {
        matchDate = (rDate === todayStr);
      } else if (activeDateRange === '7days') {
        matchDate = (rDate >= sevenDaysAgoStr);
      } else if (activeDateRange === 'month') {
        matchDate = rDate.startsWith(curMonthPrefix);
      }

      if (matchSearch && matchType && matchCat && matchWallet && matchDate) {
        row.style.display = '';
        visibleCount++;

        // Read amount for live sum
        const amountEl = row.querySelector('.tx-amount');
        if (amountEl) {
          const amtText = amountEl.innerText.replace(/[^\d]/g, '');
          const amtVal = parseFloat(amtText) || 0;
          if (rType === 'income' || rType.includes('thu')) {
            totalIncome += amtVal;
          } else {
            totalExpense += amtVal;
          }
        }
      } else {
        row.style.display = 'none';
      }
    });

    if (emptyState) {
      if (visibleCount === 0) {
        emptyState.classList.remove('hidden');
      } else {
        emptyState.classList.add('hidden');
      }
    }

    if (visibleCountBadge) {
      visibleCountBadge.textContent = `${visibleCount} giao dịch`;
    }

    if (incomeSumBadge) incomeSumBadge.textContent = `+${formatMoney(totalIncome)}`;
    if (expenseSumBadge) expenseSumBadge.textContent = `-${formatMoney(totalExpense)}`;
    if (netSumBadge) {
      const net = totalIncome - totalExpense;
      netSumBadge.textContent = (net >= 0 ? '+' : '') + formatMoney(net);
      if (net >= 0) {
        netSumBadge.className = 'font-bold font-mono text-[#0ecb81]';
      } else {
        netSumBadge.className = 'font-bold font-mono text-[#f6465d]';
      }
    }
  }

  if (searchInput) searchInput.addEventListener('input', applyFilter);
  if (filterType) filterType.addEventListener('change', applyFilter);
  if (filterCategory) filterCategory.addEventListener('change', applyFilter);
  if (filterWallet) filterWallet.addEventListener('change', applyFilter);

  // Date chips
  dateChips.forEach(chip => {
    chip.addEventListener('click', function () {
      dateChips.forEach(c => {
        c.classList.remove('bg-[#2962ff]', 'text-white', 'border-transparent');
        c.classList.add('bg-[#12232f]', 'text-gray-400', 'border-[#20323e]');
      });
      this.classList.remove('bg-[#12232f]', 'text-gray-400', 'border-[#20323e]');
      this.classList.add('bg-[#2962ff]', 'text-white', 'border-transparent');

      activeDateRange = this.getAttribute('data-date-chip') || 'all';
      applyFilter();
    });
  });

  // Run initial calculation once
  applyFilter();

  // Export visible transactions to CSV
  const exportBtn = document.getElementById('btnExportCSV');
  if (exportBtn) {
    exportBtn.addEventListener('click', exportVisibleTransactionsToCSV);
  }
}

function exportVisibleTransactionsToCSV() {
  const tableBody = document.getElementById('txTableBody');
  if (!tableBody) return;

  const rows = tableBody.querySelectorAll('tr[data-tx-row]');
  const csvData = [];

  // Header row
  csvData.push(['Ngày', 'Loại', 'Danh mục', 'Ví tiền', 'Số tiền (VND)', 'Ghi chú']);

  rows.forEach(row => {
    if (row.style.display !== 'none') {
      const date = row.querySelector('.tx-date')?.innerText.trim() || '';
      const type = row.querySelector('.tx-type')?.innerText.trim() || '';
      const cat = row.querySelector('.tx-category')?.innerText.trim() || '';
      const wallet = row.querySelector('.tx-wallet')?.innerText.trim() || '';
      const amount = row.querySelector('.tx-amount')?.innerText.replace(/[^\d]/g, '') || '';
      const note = row.querySelector('.tx-note')?.innerText.trim() || '';

      csvData.push([`"${date}"`, `"${type}"`, `"${cat}"`, `"${wallet}"`, amount, `"${note.replace(/"/g, '""')}"`]);
    }
  });

  if (csvData.length <= 1) {
    showToast('Không có giao dịch nào để xuất.', 'warning');
    return;
  }

  // Add UTF-8 BOM so Excel displays Vietnamese correctly
  let csvContent = '\uFEFF' + csvData.map(e => e.join(',')).join('\n');
  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  const todayStr = new Date().toISOString().slice(0, 10);
  a.download = `MoneyFlow_GiaoDich_${todayStr}.csv`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);

  showToast('Đã xuất file CSV thành công!', 'success');
}

/* ==========================================================================
   4B. GOAL & FUND FILTER TABS
   ========================================================================== */
function initGoalFilter() {
  const filterBtns = document.querySelectorAll('.goal-filter-tab');
  const cards = document.querySelectorAll('.goal-item-card');
  const emptyNotice = document.getElementById('goalFilterEmpty');
  if (!filterBtns.length || !cards.length) return;

  filterBtns.forEach(btn => {
    btn.addEventListener('click', function () {
      filterBtns.forEach(b => {
        b.classList.remove('active', 'border-[#2962ff]', 'text-white', 'bg-[#2962ff]/10');
        b.classList.add('text-gray-400', 'border-transparent');
      });
      btn.classList.add('active', 'border-[#2962ff]', 'text-white', 'bg-[#2962ff]/10');
      btn.classList.remove('text-gray-400', 'border-transparent');

      const filter = btn.getAttribute('data-goal-filter');
      let visibleCount = 0;

      cards.forEach(card => {
        const status = card.getAttribute('data-goal-status') || '';
        const isOverdue = card.getAttribute('data-is-overdue') === 'true';

        let show = false;
        if (filter === 'all') {
          show = true;
        } else if (filter === 'active') {
          show = (status === 'active');
        } else if (filter === 'completed') {
          show = (status === 'completed');
        } else if (filter === 'overdue') {
          show = (status === 'active' && isOverdue);
        }

        if (show) {
          card.classList.remove('hidden');
          visibleCount++;
        } else {
          card.classList.add('hidden');
        }
      });

      if (emptyNotice) {
        if (visibleCount === 0) {
          emptyNotice.classList.remove('hidden');
        } else {
          emptyNotice.classList.add('hidden');
        }
      }
    });
  });
}

/* ==========================================================================
   5. MODAL SYSTEM
   ========================================================================== */
function initModals() {
  window.openModal = function (modalId) {
    const modal = document.getElementById(modalId);
    if (!modal) return;
    modal.classList.add('open');
    document.body.style.overflow = 'hidden';

    // Auto-focus first input
    const firstInput = modal.querySelector('input:not([type="hidden"]), select, textarea');
    if (firstInput) {
      setTimeout(() => firstInput.focus(), 150);
    }
  };

  window.closeModal = function (modalId) {
    const modal = document.getElementById(modalId);
    if (!modal) return;
    modal.classList.remove('open');
    document.body.style.overflow = '';
  };

  // Close when clicking on backdrop
  document.querySelectorAll('.modal-backdrop').forEach(backdrop => {
    backdrop.addEventListener('click', function (e) {
      if (e.target === this) {
        this.classList.remove('open');
        document.body.style.overflow = '';
      }
    });
  });

  // Close on Escape key
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      document.querySelectorAll('.modal-backdrop.open').forEach(modal => {
        modal.classList.remove('open');
      });
      document.body.style.overflow = '';
    }
  });

  // Setup Edit Goal Modal helper
  window.openEditGoalModal = function(id, name, target, deadline, color, icon) {
    const modal = document.getElementById('editGoalModal');
    if (!modal) return;

    modal.querySelector('input[name="goal_id"]').value = id;
    modal.querySelector('input[name="goal_name"]').value = name;
    modal.querySelector('input[name="target_amount"]').value = target;
    
    const deadlineInput = modal.querySelector('input[name="deadline"]');
    if (deadlineInput) deadlineInput.value = deadline || '';
    
    const colorSelect = modal.querySelector('select[name="color"]') || modal.querySelector('input[name="color"]');
    if (colorSelect && color) colorSelect.value = color;
    
    const iconSelect = modal.querySelector('select[name="icon"]');
    if (iconSelect && icon) iconSelect.value = icon;

    // Trigger calc preview
    const targetInput = modal.querySelector('input[name="target_amount"]');
    if (targetInput) targetInput.dispatchEvent(new Event('input', { bubbles: true }));

    openModal('editGoalModal');
  };

  // Setup Add Fund to Goal Modal helper
  window.openFundGoalModal = function(goalId, goalName, remainingAmount) {
    const modal = document.getElementById('fundGoalModal');
    if (!modal) return;

    modal.querySelector('input[name="goal_id"]').value = goalId;
    modal.querySelector('.goal-target-title').textContent = goalName;
    const amountInput = modal.querySelector('input[name="amount"]');
    amountInput.value = '';

    const hintEl = modal.querySelector('.goal-remaining-hint');
    if (hintEl && remainingAmount !== undefined) {
      hintEl.textContent = `(Còn thiếu: ${formatVND(remainingAmount)})`;
    }

    openModal('fundGoalModal');
  };

  // Setup Withdraw Goal Modal helper with percentage chips
  let currentWithdrawMax = 0;
  window.openWithdrawGoalModal = function(goalId, goalName, savedAmount) {
    const modal = document.getElementById('withdrawGoalModal');
    if (!modal) return;

    currentWithdrawMax = Number(savedAmount) || 0;
    modal.querySelector('input[name="goal_id"]').value = goalId;
    modal.querySelector('.withdraw-goal-title').textContent = goalName;
    modal.querySelector('.withdraw-max-amount').textContent = formatVND(savedAmount);
    const amountInput = modal.querySelector('input[name="amount"]');
    amountInput.value = '';

    openModal('withdrawGoalModal');
  };

  window.setWithdrawPercent = function(pct) {
    const input = document.getElementById('withdrawAmountInput');
    if (!input || currentWithdrawMax <= 0) return;
    const calculated = Math.round(currentWithdrawMax * (pct / 100));
    input.value = calculated;
    input.dispatchEvent(new Event('input', { bubbles: true }));
  };

  // Setup Delete Goal Modal helper
  window.openDeleteGoalModal = function(goalId, goalName, savedAmount) {
    const modal = document.getElementById('deleteGoalModal');
    if (!modal) return;

    modal.querySelector('input[name="goal_id"]').value = goalId;
    modal.querySelector('.delete-goal-title').textContent = goalName;
    const refundBox = modal.querySelector('#deleteGoalRefundBox');
    const noMoneyNotice = modal.querySelector('#deleteGoalNoMoneyNotice');

    const numSaved = Number(savedAmount) || 0;
    if (numSaved > 0) {
      if (refundBox) refundBox.classList.remove('hidden');
      if (noMoneyNotice) noMoneyNotice.classList.add('hidden');
      const amtEl = modal.querySelector('.delete-goal-saved-amount');
      if (amtEl) amtEl.textContent = formatVND(numSaved);
    } else {
      if (refundBox) refundBox.classList.add('hidden');
      if (noMoneyNotice) noMoneyNotice.classList.remove('hidden');
    }

    openModal('deleteGoalModal');
  };

  // Setup Goal History Modal helper
  window.openGoalHistoryModal = function(goalId, goalName) {
    const modal = document.getElementById('goalHistoryModal');
    if (!modal) return;

    modal.querySelector('.history-goal-title').textContent = goalName;

    // Show only the table matching this goal
    const allLists = modal.querySelectorAll('.goal-history-list');
    let hasData = false;
    allLists.forEach(list => {
      if (list.getAttribute('data-history-goal-id') === String(goalId)) {
        list.classList.remove('hidden');
        hasData = true;
      } else {
        list.classList.add('hidden');
      }
    });

    const emptyNotice = modal.querySelector('.goal-history-empty');
    if (emptyNotice) {
      if (!hasData) {
        emptyNotice.classList.remove('hidden');
      } else {
        emptyNotice.classList.add('hidden');
      }
    }

    openModal('goalHistoryModal');
  };

  // Setup Edit Transaction Modal helper
  window.openEditTransactionModal = function(id, date, type, categoryId, walletId, amount, note) {
    const modal = document.getElementById('editTransactionModal');
    if (!modal) return;

    modal.querySelector('#editTxId').value = id;
    modal.querySelector('#editTxDate').value = date;
    modal.querySelector('#editTxAmount').value = amount;
    modal.querySelector('#editTxNote').value = note || '';

    if (type === 'income') {
      const incRadio = modal.querySelector('#editTypeIncome');
      if (incRadio) incRadio.checked = true;
    } else {
      const expRadio = modal.querySelector('#editTypeExpense');
      if (expRadio) expRadio.checked = true;
    }

    if (walletId) {
      const wSel = modal.querySelector('#editTxWallet');
      if (wSel) wSel.value = walletId;
    }

    if (categoryId) {
      const cSel = modal.querySelector('#editTxCategory');
      if (cSel) cSel.value = categoryId;
    }

    // Trigger calc preview
    modal.querySelector('#editTxAmount').dispatchEvent(new Event('input', { bubbles: true }));

    openModal('editTransactionModal');
  };

  // Setup Transfer Wallet Modal helper
  window.openTransferWalletModal = function(fromWalletId) {
    const modal = document.getElementById('transferWalletModal');
    if (!modal) return;

    if (fromWalletId) {
      const fromSel = modal.querySelector('#transferFromWallet');
      if (fromSel) fromSel.value = fromWalletId;
    }

    openModal('transferWalletModal');
  };

  // Setup Deposit Wallet Modal helper
  window.openDepositModal = function(walletId) {
    const modal = document.getElementById('depositWalletModal');
    if (!modal) return;

    if (walletId) {
      const wSel = modal.querySelector('#depositWalletSelect');
      if (wSel) wSel.value = walletId;
    }

    openModal('depositWalletModal');
  };
  window.openQuickDepositModal = window.openDepositModal;
}

/* ==========================================================================
   6. MOBILE SIDEBAR
   ========================================================================== */
function initSidebarMobile() {
  const toggleBtn = document.getElementById('mobileMenuToggle');
  const sidebar = document.querySelector('.sidebar');
  const backdrop = document.getElementById('sidebarBackdrop');

  if (!toggleBtn || !sidebar) return;

  function openSidebar() {
    sidebar.classList.add('mobile-open');
    if (backdrop) backdrop.classList.remove('hidden');
  }

  function closeSidebar() {
    sidebar.classList.remove('mobile-open');
    if (backdrop) backdrop.classList.add('hidden');
  }

  toggleBtn.addEventListener('click', openSidebar);
  if (backdrop) backdrop.addEventListener('click', closeSidebar);
}

/* ==========================================================================
   7. TOAST NOTIFICATIONS
   ========================================================================== */
function initToasts() {
  // Show any flash messages that came from server
  document.querySelectorAll('.flash-toast-data').forEach(item => {
    const msg = item.getAttribute('data-message');
    const category = item.getAttribute('data-category') || 'info';
    showToast(msg, category);
  });
}

function showToast(message, type = 'info') {
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    document.body.appendChild(container);
  }

  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;

  let icon = 'fa-info-circle text-blue-400';
  if (type === 'success') icon = 'fa-check-circle text-emerald-400';
  if (type === 'danger' || type === 'error') icon = 'fa-circle-xmark text-rose-400';
  if (type === 'warning') icon = 'fa-triangle-exclamation text-amber-400';

  toast.innerHTML = `
    <i class="fa-solid ${icon} text-lg"></i>
    <div class="flex-1 text-sm font-medium leading-snug">${message}</div>
    <button onclick="this.parentElement.remove()" class="text-gray-400 hover:text-white transition">
      <i class="fa-solid fa-xmark"></i>
    </button>
  `;

  container.appendChild(toast);

  // Trigger animation
  requestAnimationFrame(() => {
    toast.classList.add('show');
  });

  // Auto remove after 4 seconds
  setTimeout(() => {
    toast.classList.remove('show');
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}
