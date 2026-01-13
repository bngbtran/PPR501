<script setup>
import DashboardCards from '@/components/DashboardCards.vue';
import DashboardTable from '@/components/DashboardTable.vue';
import HistogramChart from '@/components/HistogramChart.vue';
import { API_BASE_URL } from '@/constants';
import axios from 'axios';
import { onMounted, ref } from 'vue';

const isChartZooming = ref(false);
const isLoading = ref(false);

const cardStats = ref({
    activeCameras: 0,
    jamRoads: 0,
    clearestRoad: 'Loading...',
    lastHour: '--:--',
    lastDay: ''
});

const formatRoadName = (id) => {
    return id
        .replace('DANANG_', '')
        .replace(/_/g, ' ')
        .toLowerCase()
        .split(' ')
        .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
        .join(' ');
};

const updateTimestampLabels = (timestamp) => {
    const dateObj = new Date(timestamp);

    const hours = String(dateObj.getHours()).padStart(2, '0');
    const minutes = String(dateObj.getMinutes()).padStart(2, '0');
    const day = String(dateObj.getDate()).padStart(2, '0');
    const month = String(dateObj.getMonth() + 1).padStart(2, '0');
    const year = dateObj.getFullYear();

    cardStats.value.lastHour = `${hours}:${minutes}`;
    cardStats.value.lastDay = `${day}/${month}/${year}`;
};

const handleChartUpdate = (latestTimestamp) => {
    if (latestTimestamp) {
        updateTimestampLabels(latestTimestamp);
    }
};

const handleZoomChange = (isZooming) => {
    isChartZooming.value = isZooming;

    if (!isZooming) {
        fetchDashboardStats();
    }
};

const fetchDashboardStats = async () => {
    if (isChartZooming.value) return;
    isLoading.value = true;
    try {
        const [statusRes, histogramRes] = await Promise.all([axios.get(`${API_BASE_URL}/api/status`), axios.get(`${API_BASE_URL}/api/histogram`)]);

        cardStats.value.activeCameras = statusRes.data.total_streams || 0;

        let data = histogramRes.data.data;
        if (data && data.length > 0) {
            const uniqueRoads = [...new Set(data.map((item) => item.intersection_id))];
            cardStats.value.activeCameras = uniqueRoads.length;

            data.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));

            const latestRecord = data[0];

            const latestPerRoad = Object.values(
                data.reduce((acc, curr) => {
                    if (!acc[curr.intersection_id]) acc[curr.intersection_id] = curr;
                    return acc;
                }, {})
            );

            cardStats.value.jamRoads = latestPerRoad.filter((r) => r.vehicle_count > 15 || r.congestion_status === 'congested').length;

            const clearest = latestPerRoad.reduce((min, road) => (road.vehicle_count < min.vehicle_count ? road : min), latestPerRoad[0]);
            cardStats.value.clearestRoad = formatRoadName(clearest.intersection_id);

            updateTimestampLabels(latestRecord.timestamp);
        }
    } catch (error) {
        console.error('Fetch error !!!', error);
    } finally {
        isLoading.value = false;
    }
};

onMounted(() => {
    fetchDashboardStats();
});
</script>

<template>
    <div class="grid grid-cols-12 gap-8">
        <div class="col-span-12 flex justify-end mb-4">
            <Button 
                icon="pi pi-refresh" 
                label="Refresh Dashboard" 
                class="p-button-outlined p-button-sm" 
                :loading="isLoading"
                @click="fetchDashboardStats" 
            />
        </div>
        <DashboardCards :stats="cardStats" />

        <div class="col-span-12 xl:col-span-6 flex flex-col">
            <HistogramChart @data-updated="handleChartUpdate" @zoom-change="handleZoomChange" class="flex-1" />
        </div>

        <div class="col-span-12 xl:col-span-6 flex flex-col">
            <DashboardTable class="flex-1" />
        </div>
    </div>
</template>
