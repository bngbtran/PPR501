<script setup>
import { API_BASE_URL, TRAFFIC_CONFIG } from '@/constants';
import { useLayout } from '@/layout/composables/layout';
import axios from 'axios';
import { Chart as ChartJS } from 'chart.js';
import zoomPlugin from 'chartjs-plugin-zoom';
import * as Hammer from 'hammerjs';
import { onMounted, ref, watch } from 'vue';

ChartJS.register(zoomPlugin);

if (typeof window !== 'undefined') {
    window.Hammer = Hammer.default || Hammer;
}

const { layoutConfig, isDarkTheme } = useLayout();

const emit = defineEmits(['data-updated', 'zoom-change']);
const isZoomed = ref(false);
const barData = ref(null);
const barOptions = ref(null);
const rawData = ref([]);
const chartRef = ref(null);
const isLoading = ref(false);

const resetChartZoom = () => {
    if (chartRef.value && chartRef.value.chart) {
        chartRef.value.chart.resetZoom();
        isZoomed.value = false;
        emit('zoom-change', false);
    }
};

function setColorOptions() {
    const documentStyle = getComputedStyle(document.documentElement);
    const textColorSecondary = documentStyle.getPropertyValue('--text-color-secondary');
    const surfaceBorder = documentStyle.getPropertyValue('--surface-border');

    const dynamicColors = rawData.value.map((d) => {
        const count = d.vehicle_count;
        let colorVar;
        if (count > TRAFFIC_CONFIG.THRESHOLD.HIGH) colorVar = TRAFFIC_CONFIG.STATUS.JAM.colorVar;
        else if (count > TRAFFIC_CONFIG.THRESHOLD.LOW) colorVar = TRAFFIC_CONFIG.STATUS.CROWDED.colorVar;
        else colorVar = TRAFFIC_CONFIG.STATUS.CLEAR.colorVar;

        return documentStyle.getPropertyValue(colorVar).trim() || documentStyle.getPropertyValue('--p-primary-500').trim();
    });

    barData.value = {
        labels: rawData.value.map((d) => formatRoadName(d.intersection_id)),
        datasets: [
            {
                label: 'Vehicle Count',
                backgroundColor: dynamicColors,
                borderColor: dynamicColors,
                data: rawData.value.map((d) => d.vehicle_count),
                categoryPercentage: 0.95,
                barPercentage: 1.0,
                maxBarThickness: 150,
                borderRadius: 6
            }
        ]
    };

    barOptions.value = {
        maintainAspectRatio: false,
        aspectRatio: 0.8,
        plugins: {
            zoom: {
                pan: {
                    enabled: true,
                    mode: 'x',
                    onPanStart: () => {
                        isZoomed.value = true;
                        emit('zoom-change', true);
                    }
                },
                zoom: {
                    wheel: { enabled: true },
                    pinch: { enabled: true },
                    mode: 'x',
                    onZoomStart: () => {
                        isZoomed.value = true;
                        emit('zoom-change', true);
                    }
                }
            }
        },
        scales: {
            x: {
                ticks: { color: textColorSecondary },
                grid: { display: false, drawBorder: false }
            },
            y: {
                beginAtZero: true,
                ticks: { color: textColorSecondary },
                grid: { color: surfaceBorder, drawBorder: false }
            }
        }
    };
}

async function fetchHistogram() {
    if (isZoomed.value) return;
    isLoading.value = true;
    try {
        const res = await axios.get(`${API_BASE_URL}/api/histogram`);
        let data = res.data.data || [];

        if (data.length > 0) {
            const sortedData = [...data].sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
            rawData.value = data;
            setColorOptions();

            emit('data-updated', sortedData[0].timestamp);
        }
    } catch (err) {
        console.error('Histogram API error:', err);
    } finally {
        isLoading.value = false;
    }
}

const formatRoadName = (id) => {
    if (!id) return '';
    return id
        .replace(/_/g, ' ')
        .toLowerCase()
        .split(' ')
        .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
        .join(' ');
};

onMounted(() => {
    fetchHistogram();
});

watch(
    [() => layoutConfig.primary, () => layoutConfig.surface, isDarkTheme],
    () => {
        setColorOptions();
    },
    { immediate: true }
);
</script>

<template>
    <div class="card">
        <div class="flex items-center mb-4">
            <div class="font-semibold text-xl">Traffic Histogram</div>

            <div class="flex gap-2 ml-auto">
                <Button 
                    icon="pi pi-refresh" 
                    label="Refresh" 
                    class="p-button-outlined p-button-sm" 
                    :loading="isLoading"
                    @click="fetchHistogram" 
                />
                <Button v-if="barData" icon="pi pi-search-minus" label="Reset Zoom" class="p-button-outlined p-button-sm" @click="resetChartZoom" />
            </div>
        </div>

        <Chart ref="chartRef" v-if="barData" type="bar" :data="barData" :options="barOptions" :key="isDarkTheme" style="height: 400px" />

        <div v-if="barData" class="flex flex-wrap justify-center gap-6 mt-6">
            <div v-for="(status, key) in TRAFFIC_CONFIG.STATUS" :key="key" class="flex items-center gap-2">
                <div class="w-4 h-4 rounded-sm shadow-sm" :style="{ backgroundColor: `var(${status.colorVar})` }"></div>

                <span class="text-sm font-medium text-color">
                    {{ status.label }}
                    <span class="text-xs font-normal text-muted-color ml-1"> ({{ key === 'JAM' ? '>' + TRAFFIC_CONFIG.THRESHOLD.HIGH : key === 'CROWDED' ? '>' + TRAFFIC_CONFIG.THRESHOLD.LOW : '≤' + TRAFFIC_CONFIG.THRESHOLD.LOW }} cars) </span>
                </span>
            </div>
        </div>

        <div v-else class="text-center p-8 text-muted-color"><i class="pi pi-spin pi-spinner mr-2"></i> Loading...</div>
    </div>
</template>
