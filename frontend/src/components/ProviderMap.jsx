import { useEffect, useRef } from "react";

// Leaflet is loaded from CDN in index.html (window.L). We avoid an npm dep so
// the build stays light. The map plots providers that geocoded successfully.
export default function ProviderMap({ providers, activeNpi, onSelect }) {
  const containerRef = useRef(null);
  const mapRef = useRef(null);
  const markersRef = useRef(new Map());

  // init once
  useEffect(() => {
    const L = window.L;
    if (!L || mapRef.current || !containerRef.current) return;
    mapRef.current = L.map(containerRef.current, {
      scrollWheelZoom: false,
    }).setView([39.5, -98.35], 4); // continental US
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
      maxZoom: 18,
    }).addTo(mapRef.current);
  }, []);

  // redraw markers when providers change
  useEffect(() => {
    const L = window.L;
    const map = mapRef.current;
    if (!L || !map) return;

    markersRef.current.forEach((m) => map.removeLayer(m));
    markersRef.current.clear();

    const located = providers.filter((p) => p.latitude != null && p.longitude != null);
    located.forEach((p) => {
      const marker = L.marker([p.latitude, p.longitude]).addTo(map);
      marker.bindPopup(`<strong>${p.name}</strong><br>${p.primary_specialty || ""}`);
      marker.on("click", () => onSelect?.(p.npi));
      markersRef.current.set(p.npi, marker);
    });

    if (located.length) {
      const bounds = L.latLngBounds(located.map((p) => [p.latitude, p.longitude]));
      map.fitBounds(bounds, { padding: [40, 40], maxZoom: 12 });
    }
  }, [providers, onSelect]);

  // open popup for the active provider
  useEffect(() => {
    const marker = markersRef.current.get(activeNpi);
    if (marker) marker.openPopup();
  }, [activeNpi]);

  return <div ref={containerRef} className="provmap" aria-label="Map of clinicians" />;
}
