import { useEffect, useRef } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

// Fix default Leaflet marker icon resolution with Vite bundlers
const defaultIcon = L.divIcon({
  className: "wf-pin",
  html: `<div style="width:26px;height:26px;border-radius:50% 50% 50% 0;background:#0f4c5c;transform:rotate(-45deg);border:3px solid #fff;box-shadow:0 3px 10px rgba(0,0,0,0.3);"></div>`,
  iconSize: [26, 26],
  iconAnchor: [13, 26],
  popupAnchor: [0, -24],
});

export function LeafletMap({ markers = [], routeGeometry = [], center = [22.9734, 78.6569], zoom = 5, height = 460 }) {
  const containerRef = useRef(null);
  const mapRef = useRef(null);
  const layerRef = useRef(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;
    const map = L.map(containerRef.current).setView(center, zoom);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
      maxZoom: 18,
    }).addTo(map);
    layerRef.current = L.layerGroup().addTo(map);
    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
      layerRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    const group = layerRef.current;
    if (!map || !group) return;

    group.clearLayers();
    const boundsPoints = [];

    markers.forEach((m, idx) => {
      if (m.latitude == null || m.longitude == null) return;
      const pos = [m.latitude, m.longitude];
      boundsPoints.push(pos);
      const marker = L.marker(pos, { icon: defaultIcon });
      const popup = document.createElement("div");
      const title = document.createElement("strong");
      title.textContent = `${idx + 1}. ${m.name || "Stop"}`;
      popup.append(title);
      if (m.subtitle) {
        const subtitle = document.createElement("span");
        subtitle.style.color = "#526071";
        subtitle.textContent = m.subtitle;
        popup.append(document.createElement("br"), subtitle);
      }
      marker.bindPopup(popup);
      marker.addTo(group);
    });

    if (routeGeometry.length >= 2) {
      L.polyline(routeGeometry, { color: "#e07a5f", weight: 4, opacity: 0.9 }).addTo(group);
      routeGeometry.forEach((pt) => boundsPoints.push(pt));
    }

    if (boundsPoints.length === 1) {
      map.setView(boundsPoints[0], 11);
    } else if (boundsPoints.length > 1) {
      map.fitBounds(L.latLngBounds(boundsPoints), { padding: [40, 40] });
    }
  }, [markers, routeGeometry]);

  return <div ref={containerRef} className="leaflet-box" style={{ height }} />;
}
