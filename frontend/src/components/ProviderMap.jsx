import { useEffect, useRef } from "react";

// Leaflet is loaded from CDN in index.html (window.L). We avoid an npm dep so
// the build stays light. Providers are pinned by ZIP centroid, and the map
// frames the results, falling back to the search center when needed.
export default function ProviderMap({ providers, center, activeNpi, onSelect }) {
  const containerRef = useRef(null);
  const mapRef = useRef(null);
  const markersRef = useRef(new Map());

  useEffect(() => {
    const L = window.L;
    if (!L || mapRef.current || !containerRef.current) return;
    mapRef.current = L.map(containerRef.current, { scrollWheelZoom: false })
      .setView([39.5, -98.35], 4); // continental US
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
      maxZoom: 18,
    }).addTo(mapRef.current);
  }, []);

  useEffect(() => {
    const L = window.L;
    const map = mapRef.current;
    if (!L || !map) return;

    markersRef.current.forEach((m) => map.removeLayer(m));
    markersRef.current.clear();

    const located = providers.filter((p) => p.latitude != null && p.longitude != null);
    located.forEach((p) => {
      const marker = L.marker([p.latitude, p.longitude]).addTo(map);
      const dist = p.distance_miles != null ? `<br>~${p.distance_miles} mi` : "";
      marker.bindPopup(`<strong>${p.name}</strong><br>${p.primary_specialty || ""}${dist}`);
      marker.on("click", () => onSelect?.(p.npi));
      markersRef.current.set(p.npi, marker);
    });

    if (located.length) {
      const pts = located.map((p) => [p.latitude, p.longitude]);
      if (center) pts.push(center);
      map.fitBounds(L.latLngBounds(pts), { padding: [44, 44], maxZoom: 12 });
    } else if (center) {
      map.setView(center, 10);
    }
  }, [providers, center, onSelect]);

  useEffect(() => {
    const marker = markersRef.current.get(activeNpi);
    if (marker) marker.openPopup();
  }, [activeNpi]);

  return <div ref={containerRef} className="provmap" aria-label="Map of clinicians" />;
}
