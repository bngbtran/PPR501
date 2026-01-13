<script setup>
    /**
     * LiveMap.vue
     * Vue 3 + Leaflet (Vite safe)
     * Camera + Tuyến đường + nhiều map nền (OpenStreetMap + Google Maps)
     */
    
    import { onMounted, onBeforeUnmount } from 'vue'
    import L from 'leaflet'
    import 'leaflet/dist/leaflet.css'
    import axios from 'axios'
    
    /* =========================
       CONFIG
    ========================= */
    const MAP_CENTER = [16.0773, 108.2203] // Tâm ngã tư
    const DEFAULT_ZOOM = 16
    
    // API Base URL
    const API_BASE_URL = import.meta.env.VITE_API_BASE_URL
    
    // Google Maps API Key - Có thể lấy từ environment variable hoặc config
    const GOOGLE_MAPS_API_KEY = import.meta.env.VITE_GOOGLE_MAPS_API_KEY || ''
    
    const CAMERAS = [
      {
        id: 'CAM_01',
        name: 'Camera Cầu Rồng',
        lat: 16.075833,
        lng: 108.220278,
        status: 'online'
      },
      {
        id: 'CAM_02',
        name: 'Camera Nguyễn Văn Linh',
        lat: 16.074889,
        lng: 108.219222,
        status: 'offline'
      },
      {
        id: 'CAM_03',
        name: 'Camera Trường Nguyễn Huệ',
        lat: 16.075833,
        lng: 108.220278,
        status: 'online'
      },
      {
        id: 'CAM_04',
        name: 'Camera Trường Lý Tự Trọng',
        lat: 16.077471,
        lng: 108.220867,
        status: 'online'
      },
      {
        id: 'CAM_05',
        name: 'Camera Trường Lý Tự Trọng',
        lat: 16.077571, 
        lng: 108.221946,
        status: 'online'
      },
      {
        id: 'CAM_06',
        name: 'Camera Trường Lý Tự Trọng',
        lat: 16.077388,
        lng:  108.220244 ,
        status: 'online'
      }
    ]
    
    // Mapping TEST_STREAM với tên địa điểm
    const STREAM_NAMES = {
      'TEST_STREAM_001': 'Nguyễn Huyệ',
      'TEST_STREAM_002': 'Bệnh Viện C',
      'TEST_STREAM_003': 'Trường tiểu học lý tự trọng - Đầu cam',
      'TEST_STREAM_004': 'Trường tiểu học lý tự trọng - cuối cam (cầu sông hàn)',
      'TEST_STREAM_005': 'Trường tiểu học lý tự trọng - Cổng trường'
    }
    
    // 2 đường thẳng cắt nhau tại ngã tư
    // Map với TEST_STREAM_001-005
    const ROUTES = [
      {
        id: 'ROUTE_1',
        name: 'Tuyến đường 1',
        intersection_id: 'TEST_STREAM_001', // TEST_STREAM_001 - Nguyễn Huyệ
        coords: [
          [16.077583, 108.220257],
          [16.076955, 108.220329]
        ],
        status: 'Clear', // Clear, Crowded, Jam
        estimatedTime: null // Thời gian dự đoán kẹt xe (phút)
      },
      {
        id: 'ROUTE_2',
        name: 'Tuyến đường 2',
        intersection_id: 'TEST_STREAM_003', // TEST_STREAM_003 - Trường tiểu học lý tự trọng - Đầu cam
        coords: [
          [16.077307, 108.219897],
          [16.077411, 108.220659]
        ],
        status: 'Clear',
        estimatedTime: null
      }
    ]
    
    // Màu sắc theo trạng thái
    // Jam (kẹt xe) → Đỏ, Clear (thông thoáng) → Xanh, Crowded (bình thường) → Vàng
    const STATUS_COLORS = {
      Clear: '#52c41a',      // Xanh - Thông thoáng
      Crowded: '#faad14',    // Vàng - Bình thường (kẹt nhẹ)
      Jam: '#ff4d4f'         // Đỏ - Kẹt xe nặng
    }
    
    /* =========================
       MAP INSTANCE & STATE
    ========================= */
    let map = null
    let routePolylines = {} // Lưu trữ polyline objects để cập nhật màu
    let trafficData = {} // Dữ liệu traffic từ API
    
    /* =========================
       FIX DEFAULT ICON ISSUE
    ========================= */
    // Fix lỗi icon mặc định của Leaflet không hiển thị
    function fixLeafletIcons() {
      if (L.Icon && L.Icon.Default) {
        delete L.Icon.Default.prototype._getIconUrl
        L.Icon.Default.mergeOptions({
          iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
          iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
          shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png'
        })
      }
    }
    
    /* =========================
       ICON CAMERA (CUSTOM ONLY)
    ========================= */
    function createCameraIcons() {
      return {
        online: L.icon({
          iconUrl: 'https://cdn-icons-png.flaticon.com/512/814/814513.png',
          iconSize: [32, 32],
          iconAnchor: [16, 32],
          popupAnchor: [0, -32]
        }),
        offline: L.icon({
          iconUrl: 'https://cdn-icons-png.flaticon.com/512/814/814476.png',
          iconSize: [32, 32],
          iconAnchor: [16, 32],
          popupAnchor: [0, -32]
        })
      }
    }
    
    /* =========================
       INIT MAP
    ========================= */
    function initMap() {
      map = L.map('map', {
        center: MAP_CENTER,
        zoom: DEFAULT_ZOOM,
        zoomControl: true
      })
    }
    
    /* =========================
       GOOGLE MAPS LAYERS
    ========================= */
    function createGoogleMapsLayers() {
      if (!GOOGLE_MAPS_API_KEY) {
        console.warn('Google Maps API Key chưa được cấu hình. Sử dụng biến môi trường VITE_GOOGLE_MAPS_API_KEY')
        return {}
      }
      
      // Google Maps Roadmap
      const googleRoadmap = L.tileLayer(
        `https://mt1.google.com/vt/lyrs=m&x={x}&y={y}&z={z}`,
        {
          attribution: '© Google Maps',
          maxZoom: 20,
          subdomains: ['mt0', 'mt1', 'mt2', 'mt3']
        }
      )
      
      // Google Maps Satellite
      const googleSatellite = L.tileLayer(
        `https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}`,
        {
          attribution: '© Google Maps',
          maxZoom: 20,
          subdomains: ['mt0', 'mt1', 'mt2', 'mt3']
        }
      )
      
      // Google Maps Terrain
      const googleTerrain = L.tileLayer(
        `https://mt1.google.com/vt/lyrs=p&x={x}&y={y}&z={z}`,
        {
          attribution: '© Google Maps',
          maxZoom: 20,
          subdomains: ['mt0', 'mt1', 'mt2', 'mt3']
        }
      )
      
      // Google Maps Hybrid (Satellite + Labels)
      const googleHybrid = L.tileLayer(
        `https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}`,
        {
          attribution: '© Google Maps',
          maxZoom: 20,
          subdomains: ['mt0', 'mt1', 'mt2', 'mt3']
        }
      )
      
      return {
        '🗺️ Google Đường phố': googleRoadmap,
        '🛰️ Google Vệ tinh': googleSatellite,
        '⛰️ Google Địa hình': googleTerrain,
        '🌍 Google Hybrid': googleHybrid
      }
    }
    
    /* =========================
       BASE MAPS (OpenStreetMap + Others)
    ========================= */
    function createBaseLayers() {
      const osm = L.tileLayer(
        'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
        { 
          attribution: '© OpenStreetMap',
          maxZoom: 19
        }
      )
    
      const satellite = L.tileLayer(
        'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        { 
          attribution: '© Esri',
          maxZoom: 19
        }
      )
    
      const terrain = L.tileLayer(
        'https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png',
        { 
          attribution: '© OpenTopoMap',
          maxZoom: 17
        }
      )
    
      // Mặc định sử dụng OpenStreetMap
      osm.addTo(map)
    
      const baseLayers = {
        '🗺️ OpenStreetMap': osm,
        '🛰️ Vệ tinh (Esri)': satellite,
        '⛰️ Địa hình (Topo)': terrain
      }
      
      // Thêm Google Maps layers nếu có API key
      const googleLayers = createGoogleMapsLayers()
      if (Object.keys(googleLayers).length > 0) {
        Object.assign(baseLayers, googleLayers)
      }
      
      return baseLayers
    }
    
    /* =========================
       CAMERA LAYER
    ========================= */
    function createCameraLayer(cameraIcons) {
      const layer = L.layerGroup()
    
      CAMERAS.forEach(cam => {
        L.marker([cam.lat, cam.lng], {
          icon: cameraIcons[cam.status] || cameraIcons.offline
        })
          .bindPopup(`
            <b>${cam.name}</b><br/>
            Trạng thái: <b>${cam.status}</b>
          `)
          .addTo(layer)
      })
    
      layer.addTo(map)
      return layer
    }
    
    /* =========================
       FETCH TRAFFIC DATA FROM API
    ========================= */
    async function fetchTrafficData() {
      try {
        // Sử dụng API intersection-status mới để lấy trạng thái kẹt xe tại ngã tư
        const response = await axios.get(`${API_BASE_URL}/api/intersection-status`)
        
        if (response.data && response.data.status === 'success' && response.data.data) {
          const dataMap = {}
          
          response.data.data.forEach(item => {
            const intersectionId = item.intersection_id
            // Chỉ lấy TEST_STREAM_001 đến TEST_STREAM_005
            if (intersectionId && intersectionId.startsWith('TEST_STREAM_')) {
              const streamNum = parseInt(intersectionId.replace('TEST_STREAM_', ''))
              if (streamNum >= 1 && streamNum <= 5) {
                dataMap[intersectionId] = {
                  status: item.congestion_status || 'Clear',
                  vehicle_count: item.vehicle_count || 0,
                  density_value: item.density_value || 0,
                  timestamp: item.timestamp,
                  color: item.color || STATUS_COLORS.Clear // Màu từ API
                }
              }
            }
          })
          
          trafficData = dataMap
        } else {
          // Fallback: sử dụng empty data
          trafficData = {}
        }
        
        // Cập nhật màu sắc và trạng thái cho các tuyến đường
        updateRouteStatus()
      } catch (error) {
        console.error('Lỗi khi lấy dữ liệu traffic từ API:', error)
        // Fallback: sử dụng empty data nếu API lỗi
        trafficData = {}
        updateRouteStatus()
      }
    }
    
    /* =========================
       CALCULATE ESTIMATED TIME
    ========================= */
    function calculateEstimatedTime(status, vehicleCount) {
      // Tính toán thời gian dự đoán kẹt xe dựa trên trạng thái
      if (status === 'Clear') {
        return null // Không có kẹt xe
      } else if (status === 'Crowded') {
        // Kẹt xe nhẹ: ước tính 5-15 phút
        return Math.min(15, Math.max(5, Math.floor(vehicleCount / 2)))
      } else if (status === 'Jam') {
        // Kẹt nặng: ước tính 15-45 phút
        return Math.min(45, Math.max(15, Math.floor(vehicleCount / 1.5)))
      }
      return null
    }
    
    /* =========================
       UPDATE ROUTE STATUS
    ========================= */
    function updateRouteStatus() {
      ROUTES.forEach(route => {
        const data = trafficData[route.intersection_id]
        if (data) {
          // Đảm bảo status được chuẩn hóa (Clear, Crowded, Jam)
          const normalizedStatus = normalizeStatus(data.status)
          route.status = normalizedStatus
          route.estimatedTime = calculateEstimatedTime(normalizedStatus, data.vehicle_count)
          
          // Cập nhật màu sắc của polyline dựa trên trạng thái kẹt xe
          const polyline = routePolylines[route.id]
          if (polyline) {
            // Ưu tiên sử dụng màu từ API, nếu không có thì dùng STATUS_COLORS
            const color = data.color || STATUS_COLORS[normalizedStatus] || STATUS_COLORS.Clear
            polyline.setStyle({ 
              color: color,
              weight: 8,
              opacity: 0.9
            })
            
            // Cập nhật popup với thông tin mới
            const popupContent = createRoutePopup(route, data)
            polyline.setPopupContent(popupContent)
          }
        } else {
          // Nếu không có dữ liệu, mặc định là Clear (xanh)
          route.status = 'Clear'
          const polyline = routePolylines[route.id]
          if (polyline) {
            polyline.setStyle({ 
              color: STATUS_COLORS.Clear,
              weight: 8,
              opacity: 0.9
            })
            const popupContent = createRoutePopup(route, null)
            polyline.setPopupContent(popupContent)
          }
        }
      })
    }
    
    /* =========================
       NORMALIZE STATUS
    ========================= */
    function normalizeStatus(status) {
      if (!status) return 'Clear'
      
      const statusUpper = status.toString().toUpperCase()
      if (statusUpper === 'JAM' || statusUpper === 'KẸT NẶNG') {
        return 'Jam'
      } else if (statusUpper === 'CROWDED' || statusUpper === 'KẸT XE' || statusUpper === 'BÌNH THƯỜNG') {
        return 'Crowded'
      } else {
        return 'Clear'
      }
    }
    
    /* =========================
       CREATE ROUTE POPUP
    ========================= */
    function createRoutePopup(route, trafficInfo = null) {
      const statusText = {
        Clear: 'Thông thoáng',
        Crowded: 'Kẹt xe',
        Jam: 'Kẹt nặng'
      }
      
      const statusColor = STATUS_COLORS[route.status] || STATUS_COLORS.Clear
      const statusName = statusText[route.status] || 'Thông thoáng'
      
      // Lấy tên địa điểm từ STREAM_NAMES
      const locationName = STREAM_NAMES[route.intersection_id] || route.name
      
      let html = '<div style="min-width: 200px;">'
      html += '<b>' + locationName + '</b><br/>'
      html += '<div style="margin-top: 8px;">'
      html += '<span style="display: inline-block; width: 12px; height: 12px; background-color: ' + statusColor + '; border-radius: 50%; margin-right: 6px;"></span>'
      html += '<b>Trạng thái: ' + statusName + '</b>'
      html += '</div>'
      
      if (trafficInfo) {
        html += '<div style="margin-top: 6px; font-size: 0.9em;">'
        html += 'Số xe: ' + trafficInfo.vehicle_count + '<br/>'
        html += 'Mật độ: ' + trafficInfo.density_value.toFixed(4)
        html += '</div>'
      }
      
      if (route.estimatedTime) {
        html += '<div style="margin-top: 8px; padding: 6px; background-color: #fff7e6; border-left: 3px solid ' + statusColor + '; border-radius: 4px;">'
        html += '<b>⏱️ Thời gian dự đoán kẹt xe: ' + route.estimatedTime + ' phút</b>'
        html += '</div>'
      } else if (route.status === 'Clear') {
        html += '<div style="margin-top: 8px; padding: 6px; background-color: #f6ffed; border-left: 3px solid ' + statusColor + '; border-radius: 4px;">'
        html += '<b>✅ Đường thông thoáng</b>'
        html += '</div>'
      }
      
      html += '</div>'
      return html
    }
    
    /* =========================
       ROUTE LAYER
    ========================= */
    function createRouteLayer() {
      const layer = L.layerGroup()
    
      ROUTES.forEach(route => {
        const color = STATUS_COLORS[route.status] || STATUS_COLORS.Clear
        const data = trafficData[route.intersection_id]
        
        const polyline = L.polyline(route.coords, {
          color: color,
          weight: 8,
          opacity: 0.9,
          lineCap: 'round',
          lineJoin: 'round'
        })
          .bindPopup(createRoutePopup(route, data))
          .on('mouseover', function(e) {
            this.setStyle({ weight: 10 })
          })
          .on('mouseout', function(e) {
            this.setStyle({ weight: 8 })
          })
          .addTo(layer)
        
        // Lưu polyline để có thể cập nhật sau
        routePolylines[route.id] = polyline
      })
    
      layer.addTo(map)
      return layer
    }
    
    /* =========================
       LAYER CONTROL
    ========================= */
    function initLayerControl(baseMaps, overlays) {
      L.control.layers(baseMaps, overlays, {
        collapsed: false,
        position: 'topright'
      }).addTo(map)
    }
    
    /* =========================
       LIFECYCLE
    ========================= */
    let trafficUpdateInterval = null
    
    onMounted(async () => {
      // Fix icon trước khi khởi tạo map
      fixLeafletIcons()
      
      initMap()
    
      const baseMaps = createBaseLayers()
      const cameraIcons = createCameraIcons()
      const cameraLayer = createCameraLayer(cameraIcons)
      
      // Fetch traffic data trước khi tạo route layer
      await fetchTrafficData()
      const routeLayer = createRouteLayer()
    
      initLayerControl(baseMaps, {
        '📷 Camera': cameraLayer,
        '🛣️ Tuyến đường': routeLayer
      })
      
      // Cập nhật dữ liệu traffic mỗi 30 giây từ API
      trafficUpdateInterval = setInterval(async () => {
        await fetchTrafficData()
      }, 30000)
    })
    
    onBeforeUnmount(() => {
      // Clear interval
      if (trafficUpdateInterval) {
        clearInterval(trafficUpdateInterval)
        trafficUpdateInterval = null
      }
      
      if (map) {
        map.remove()
        map = null
      }
    })
    </script>
    
    <template>
      <div id="map" class="map-container"></div>
    </template>
    
    <style scoped>
    .map-container {
      width: 100%;
      height: 100vh;
    }
    </style>
    