<script setup>
import { API_BASE_URL } from '@/constants';
import { useLayout } from '@/layout/composables/layout';
import axios from 'axios';
import { Chart as ChartJS } from 'chart.js';
import zoomPlugin from 'chartjs-plugin-zoom';
import * as Hammer from 'hammerjs';
import { useToast } from 'primevue/usetoast';
import { ref, watch } from 'vue';

ChartJS.register(zoomPlugin);

if (typeof window !== 'undefined') {
    window.Hammer = Hammer.default || Hammer;
}

const { layoutConfig, isDarkTheme } = useLayout();
const toast = useToast();

const props = defineProps({
    intersectionId: { type: String, required: true },
    compareId: { type: String, default: null },
    compareName: { type: String, default: '' },
    intersectionName: { type: String, default: '' },
    viewMode: { type: String, default: 'daily' },
    date: { type: String },
    weekStart: { type: String },
    year: { type: Number },
    month: { type: Number }
});

const chartData = ref(null);
const chartOptions = ref(null);
const isLoading = ref(false);
const apiRawData = ref(null);
const apiCompareData = ref(null);
const displayPeriod = ref('');
const displayLabel = ref('');
const displayValue = ref('');
const chartRef = ref(null);

/**
 * @param {number} year
 * @param {number} month
 * @param {string} weekStr
 */

const getWeekRangeLabel = (weekData) => {
    if (!weekData) return '';
    const format = (dateStr) => {
        const [year, month, day] = dateStr.split('-');
        return `${day}/${month}`;
    };
    return `${weekData.week} (${format(weekData.start_date)} - ${format(weekData.end_date)})`;
};

const getTrafficData = async (id) => {
    let url = '';
    const params = new URLSearchParams();
    params.append('intersection_id', id);
    if (props.viewMode === 'daily') {
        url = `${API_BASE_URL}/api/traffic-charts/daily`;
        params.append('date', props.date);
    } else if (props.viewMode === 'weekly') {
        url = `${API_BASE_URL}/api/traffic-charts/weekly`;
        params.append('week_start', props.weekStart);
    } else if (props.viewMode === 'monthly') {
        url = `${API_BASE_URL}/api/traffic-charts/monthly`;
        params.append('year', props.year);
        params.append('month', props.month);
    }
    const response = await axios.get(`${url}?${params.toString()}`);
    return response.data;
};

const formatDateVN = (dateStr) => {
    if (!dateStr) return '';
    const [year, month, day] = dateStr.split('-');
    return `${day}/${month}/${year}`;
};

const fetchData = async () => {
    if (!props.intersectionId) return;
    isLoading.value = true;
    try {
        if (props.viewMode === 'daily') {
            displayLabel.value = 'Date';
            displayValue.value = formatDateVN(props.date);
        } else if (props.viewMode === 'weekly') {
            displayLabel.value = 'From Date';
            displayValue.value = formatDateVN(props.weekStart);
        } else if (props.viewMode === 'monthly') {
            displayLabel.value = 'Month';
            displayValue.value = `${String(props.month).padStart(2, '0')}/${props.year}`;
        }
        const requests = [getTrafficData(props.intersectionId)];
        if (props.compareId) {
            requests.push(getTrafficData(props.compareId));
        }
        const [mainRes, compareRes] = await Promise.all(requests);
        apiRawData.value = mainRes;
        apiCompareData.value = compareRes || null;
        setColorOptions();
    } catch (error) {
        console.error('Error:', error);
        toast.add({ severity: 'error', summary: 'Lỗi', detail: 'Không thể tải dữ liệu biểu đồ', life: 3000 });
    } finally {
        isLoading.value = false;
    }
};

const resetChartZoom = () => {
    if (chartRef.value && chartRef.value.chart) {
        chartRef.value.chart.resetZoom();
    }
};

function setColorOptions() {
    const documentStyle = getComputedStyle(document.documentElement);
    const textColor = documentStyle.getPropertyValue('--text-color');
    const textColorSecondary = documentStyle.getPropertyValue('--text-color-secondary');
    const surfaceBorder = documentStyle.getPropertyValue('--surface-border');
    const mainLabel = apiCompareData.value ? props.intersectionName : 'Average vehicle volumn';

    if (!apiRawData.value) return;

    let labels = [];
    let mainDataset = [];
    let compareDataset = [];
    const key = props.viewMode === 'daily' ? 'hourly' : props.viewMode === 'weekly' ? 'daily' : 'weeks';

    apiRawData.value[key].forEach((item, index) => {
        if (props.viewMode === 'daily') labels.push(`${String(item.hour).padStart(2, '0')}:00`);
        else if (props.viewMode === 'weekly') labels.push(item.date.split('-').reverse().slice(0, 2).join('/'));
        else labels.push(getWeekRangeLabel(item));
        mainDataset.push(item.avg_vehicles);
        if (apiCompareData.value && apiCompareData.value[key] && apiCompareData.value[key][index]) {
            compareDataset.push(apiCompareData.value[key][index].avg_vehicles);
        }
    });

    const datasets = [
        {
            label: mainLabel,
            data: mainDataset,
            backgroundColor: documentStyle.getPropertyValue('--p-primary-500'),
            borderColor: documentStyle.getPropertyValue('--p-primary-500'),
            tension: 0.4
        }
    ];

    if (apiCompareData.value) {
        datasets.push({
            label: props.compareName,
            data: compareDataset,
            backgroundColor: documentStyle.getPropertyValue('--p-yellow-500'),
            borderColor: documentStyle.getPropertyValue('--p-yellow-500'),
            tension: 0.4
        });
    }

    chartData.value = { labels, datasets };

    chartOptions.value = {
        maintainAspectRatio: false,
        plugins: {
            zoom: {
                pan: {
                    enabled: true,
                    mode: 'x',
                    threshold: 10
                },
                zoom: {
                    wheel: { enabled: true },
                    pinch: { enabled: true },
                    mode: 'x'
                }
            },
            legend: {
                display: true,
                labels: { color: textColor }
            },
            tooltip: { mode: 'index', intersect: false }
        },
        scales: {
            x: {
                ticks: { color: textColorSecondary },
                grid: { color: surfaceBorder, drawBorder: false }
            },
            y: {
                ticks: { color: textColorSecondary },
                grid: { color: surfaceBorder, drawBorder: false },
                title: { display: true, text: 'Vehicle / Hour', color: textColorSecondary }
            }
        }
    };
}

watch(() => [props.intersectionId, props.compareId, props.viewMode, props.date, props.weekStart, props.year, props.month], fetchData, { immediate: true });
watch([() => layoutConfig.primary, () => layoutConfig.surface, isDarkTheme], setColorOptions);
</script>

<template>
    <div class="card shadow-none border-none bg-transparent p-0">
        <div class="flex align-items-center mb-4">
            <span class="block text-muted-color font-bold flex-shrink-0">
                {{ displayLabel }}:
                <span class="text-black dark:text-surface-0 font-bold text-2xl ml-2">
                    {{ displayValue }}
                </span>
            </span>

            <Button v-if="chartData" icon="pi pi-search-minus" label="Reset Zoom" class="p-button-outlined p-button-sm ml-auto h-2rem custom-btn-reset" @click="resetChartZoom" />
        </div>

        <div class="chart-wrapper">
            <div v-if="isLoading" class="loading-overlay">
                <ProgressSpinner style="width: 40px; height: 40px" strokeWidth="4" />
            </div>
            <Chart ref="chartRef" type="line" :data="chartData" :options="chartOptions" class="h-full" />
        </div>
    </div>
</template>

<style scoped>
.chart-wrapper {
    position: relative;
    height: 400px;
}

.loading-overlay {
    position: absolute;
    inset: 0;
    display: flex;
    justify-content: center;
    align-items: center;
    background: rgba(var(--p-surface-0-rgb), 0.5);
    z-index: 5;
    border-radius: 8px;
}

.h-30rem {
    height: 30rem;
}

.h-2rem {
    height: 2rem !important;
    width: auto !important;
    min-width: 0 !important;
    padding-left: 0.5rem !important;
    padding-right: 0.5rem !important;
    flex-shrink: 0;
}

.custom-btn-reset {
    height: 2rem !important;
    min-width: 7rem !important;
    padding: 0 0.75rem !important;
    white-space: nowrap !important;
    display: inline-flex !important;
    justify-content: center;
    align-items: center;
}
</style>
