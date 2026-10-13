/**
 * BusEase — Interactive Seat Map
 * Generates a 2+aisle+2 seat grid layout
 */
(function () {
    'use strict';

    const grid = document.getElementById('seatGrid');
    const selectedInput = document.getElementById('selectedSeatInput');
    const proceedBtn = document.getElementById('proceedBtn');
    const seatInfo = document.getElementById('selectedSeatInfo');

    if (!grid) return;

    let selectedSeat = null;
    const rows = Math.ceil(totalSeats / 4);

    grid.style.gridTemplateColumns = 'repeat(5, 1fr)';
    grid.innerHTML = '';

    let seatNum = 1;

    for (let r = 0; r < rows; r++) {
        // Left 2 seats
        for (let c = 0; c < 2; c++) {
            if (seatNum <= totalSeats) {
                grid.appendChild(createSeat(seatNum++));
            } else {
                grid.appendChild(createEmpty());
            }
        }
        // Aisle
        const aisle = document.createElement('div');
        aisle.className = 'aisle-gap';
        aisle.innerHTML = `<small style="color:rgba(148,163,184,0.3);font-size:.6rem;line-height:44px;text-align:center;display:block">${r + 1}</small>`;
        grid.appendChild(aisle);
        // Right 2 seats
        for (let c = 0; c < 2; c++) {
            if (seatNum <= totalSeats) {
                grid.appendChild(createSeat(seatNum++));
            } else {
                grid.appendChild(createEmpty());
            }
        }
    }

    function createSeat(num) {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'seat-btn';
        btn.textContent = num;
        btn.dataset.seat = num;

        if (bookedSeats.includes(num)) {
            btn.classList.add('booked');
            btn.disabled = true;
            btn.title = `Seat ${num} — Booked`;
        } else {
            btn.classList.add('available');
            btn.title = `Seat ${num} — Available`;
            btn.addEventListener('click', () => selectSeat(btn, num));
        }
        return btn;
    }

    function createEmpty() {
        const div = document.createElement('div');
        div.style.cssText = 'width:44px;height:44px';
        return div;
    }

    function selectSeat(btn, num) {
        // Deselect previous
        if (selectedSeat !== null) {
            const prev = grid.querySelector(`[data-seat="${selectedSeat}"]`);
            if (prev) { prev.classList.remove('selected'); prev.classList.add('available'); }
        }
        btn.classList.remove('available');
        btn.classList.add('selected');
        selectedSeat = num;
        selectedInput.value = num;
        proceedBtn.disabled = false;
        seatInfo.innerHTML = `<i class="bi bi-check-circle-fill text-success me-2"></i>Seat <strong class="text-orange">${num}</strong> selected — Click <strong>Proceed</strong> to continue.`;
        seatInfo.style.borderColor = 'rgba(34,197,94,0.4)';
    }
})();
