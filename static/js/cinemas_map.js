document.addEventListener('DOMContentLoaded', () => {
  const mapEl = document.getElementById('cinemas-map');
  if (!mapEl || typeof L === 'undefined') return;

  const cinemas = JSON.parse(mapEl.dataset.cinemas || '[]');
  const cityCoords = JSON.parse(mapEl.dataset.cityCoords || '{}');
  const apiUrl = mapEl.dataset.apiUrl || '/api/cinemas/nearby/';

  const locateBtn = document.getElementById('locate-me-btn');
  const quickCitySelect = document.getElementById('quick-location-city');
  const statusEl = document.getElementById('location-status');
  const cardsContainer = document.getElementById('cinema-cards-list');

  // Initialize Leaflet map centered on India / first cinema
  const defaultCenter = cinemas.length
    ? [cinemas[0].lat || 12.9716, cinemas[0].lng || 77.5946]
    : [12.9716, 77.5946];

  const map = L.map('cinemas-map', { scrollWheelZoom: false }).setView(defaultCenter, 5);

  L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}', {
    maxZoom: 19,
    attribution: 'Tiles &copy; Esri &mdash; OpenStreetMap contributors',
  }).addTo(map);

  const markerById = {};
  const bounds = [];

  cinemas.forEach((c) => {
    if (c.lat == null || c.lng == null) return;
    const marker = L.marker([c.lat, c.lng]).addTo(map);
    marker.bindPopup(`
      <div style="min-width: 190px; font-family: Inter, sans-serif;">
        <strong style="font-size: 14px; color: #0f172a;">${c.name}</strong><br>
        <span style="font-size: 12px; color: #475569;">${c.screen_name} &bull; ${c.screen_type}</span><br>
        <span style="font-size: 12px; color: #64748b;">${c.location}, ${c.city}</span><br>
        <div style="margin-top: 8px; display: flex; gap: 6px; flex-wrap: wrap;">
          <a href="/movies/?theater=${c.id}" style="color: #e11d48; font-weight: 600; font-size: 12px;">View Movies (${c.movies_count})</a>
          &bull;
          <a href="${c.maps_url}" target="_blank" rel="noopener" style="color: #0284c7; font-weight: 600; font-size: 12px;">Directions &rarr;</a>
        </div>
      </div>
    `);
    markerById[String(c.id)] = marker;
    bounds.push([c.lat, c.lng]);
  });

  if (bounds.length > 1) {
    map.fitBounds(bounds, { padding: [36, 36] });
  } else if (bounds.length === 1) {
    map.setView(bounds[0], 13);
  }

  let userMarker = null;

  function setStatus(msg, isError = false) {
    if (!statusEl) return;
    statusEl.textContent = msg;
    statusEl.style.color = isError ? '#fca5a5' : '#6ee7b7';
  }

  async function applyUserLocation(lat, lng, label) {
    setStatus(`Finding nearest cinemas from ${label}...`);

    if (userMarker) {
      map.removeLayer(userMarker);
    }
    userMarker = L.circleMarker([lat, lng], {
      radius: 9,
      fillColor: '#38bdf8',
      color: '#ffffff',
      weight: 3,
      opacity: 1,
      fillOpacity: 0.95,
    })
      .addTo(map)
      .bindPopup(`<strong>Your Location</strong><br>${label}`)
      .openPopup();

    try {
      const res = await fetch(`${apiUrl}?lat=${encodeURIComponent(lat)}&lng=${encodeURIComponent(lng)}`);
      if (!res.ok) throw new Error('Location API error');
      const data = await res.json();

      const distanceById = {};
      data.cinemas.forEach((item, idx) => {
        distanceById[String(item.id)] = { dist: item.distance_km, order: idx };
      });

      // Update distance badges and sort cards nearest-first
      if (cardsContainer) {
        const cards = Array.from(cardsContainer.querySelectorAll('.theater-block[data-cinema-id]'));
        cards.forEach((card) => {
          const id = card.dataset.cinemaId;
          const badge = card.querySelector('.distance-badge');
          const info = distanceById[id];
          if (info && info.dist != null && badge) {
            badge.textContent = `${info.dist.toFixed(1)} km away`;
            badge.style.display = 'inline-flex';
          }
        });

        cards.sort((a, b) => {
          const da = distanceById[a.dataset.cinemaId]?.dist ?? 999999;
          const db = distanceById[b.dataset.cinemaId]?.dist ?? 999999;
          return da - db;
        });

        cards.forEach((card) => cardsContainer.appendChild(card));
      }

      const nearest = data.cinemas[0];
      if (nearest) {
        map.setView([nearest.latitude, nearest.longitude], 11);
        const m = markerById[String(nearest.id)];
        if (m) m.openPopup();
        setStatus(
          `Nearest cinema: ${nearest.name} (${nearest.distance_km.toFixed(1)} km away) — sorted closest first.`
        );
      } else {
        setStatus('Location detected, no cinemas matched current filters.');
      }
    } catch (err) {
      setStatus('Could not fetch nearby cinemas from local API.', true);
    }
  }

  if (locateBtn) {
    locateBtn.addEventListener('click', () => {
      if (!navigator.geolocation) {
        setStatus('Geolocation is not supported by your browser. Choose a city preset instead.', true);
        return;
      }
      setStatus('Requesting your browser location...');
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          applyUserLocation(pos.coords.latitude, pos.coords.longitude, 'Your GPS Location');
        },
        () => {
          setStatus('Location permission denied. Pick a city from "Quick Locate" to sort by distance.', true);
        },
        { enableHighAccuracy: true, timeout: 8000 }
      );
    });
  }

  if (quickCitySelect) {
    quickCitySelect.addEventListener('change', () => {
      const cityName = quickCitySelect.value;
      if (!cityName || !cityCoords[cityName]) return;
      const [lat, lng] = cityCoords[cityName];
      applyUserLocation(lat, lng, `${cityName} City Center`);
    });
  }

  // Per-cinema "View on Map" buttons
  document.querySelectorAll('[data-focus-cinema]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const id = btn.dataset.focusCinema;
      const marker = markerById[id];
      if (marker) {
        mapEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
        const ll = marker.getLatLng();
        map.setView(ll, 14, { animate: true });
        marker.openPopup();
      }
    });
  });
});
