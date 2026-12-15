document.addEventListener('DOMContentLoaded', () => {
  const hall = document.querySelector('[data-seat-picker]');
  if (!hall) return;

  const ticketPrice = parseFloat(hall.dataset.ticketPrice || '0');
  const seatInput = document.getElementById('id_seat_numbers');
  const summarySeats = document.getElementById('summary-seats');
  const summaryCount = document.getElementById('summary-count');
  const summaryTotal = document.getElementById('summary-total');
  const seatButtons = hall.querySelectorAll('.seat-btn:not(:disabled)');

  const selected = new Set();

  // Initialize from pre-selected buttons or existing input value
  seatButtons.forEach((btn) => {
    if (btn.classList.contains('selected')) {
      selected.add(btn.dataset.seat);
    }
  });

  function syncUI() {
    const sorted = Array.from(selected).sort((a, b) => {
      if (a[0] !== b[0]) return a.charCodeAt(0) - b.charCodeAt(0);
      return parseInt(a.slice(1), 10) - parseInt(b.slice(1), 10);
    });
    if (seatInput) {
      seatInput.value = sorted.join(',');
    }
    if (summarySeats) {
      summarySeats.textContent = sorted.length ? sorted.join(', ') : 'None selected';
    }
    if (summaryCount) {
      summaryCount.textContent = String(sorted.length);
    }
    if (summaryTotal) {
      const total = sorted.length * ticketPrice;
      summaryTotal.textContent = `₹${total.toFixed(2)}`;
    }
  }

  seatButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const code = btn.dataset.seat;
      if (selected.has(code)) {
        selected.delete(code);
        btn.classList.remove('selected');
      } else {
        if (selected.size >= 10) {
          alert('You can select up to 10 seats per booking.');
          return;
        }
        selected.add(code);
        btn.classList.add('selected');
      }
      syncUI();
    });
  });

  syncUI();
});
