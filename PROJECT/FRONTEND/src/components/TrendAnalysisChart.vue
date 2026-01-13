<script setup>
import { API_BASE_URL } from '@/constants';
import { useLayout } from '@/layout/composables/layout';
import axios from 'axios';
import { Chart as ChartJS } from 'chart.js';
import zoomPlugin from 'chartjs-plugin-zoom';
import { useToast } from 'primevue/usetoast';
import { computed, ref, watch } from 'vue';

ChartJS.register(zoomPlugin);

const { isDarkTheme } = useLayout();
const toast = useToast();

const props = defineProps({
    intersectionId: { type: String, required: true },
    analysisType: { type: String, required: true, validator: (val) => ['weekly', 'monthly'].includes(val) },
    intersectionName: { type: String, default: '' },
    monthsBack: { type: Number, default: 12 },
    weeksBack: { type: Number, default: 12 }
});

const chartData = ref(null);
const chartOptions = ref(null);
const isLoading = ref(false);
const trendData = ref(null);
const trendDirection = ref('stable');
const trendPercentage = ref(0);
const peakPeriod = ref({ period: '', value: 0 });
const troughPeriod = ref({ period: '', value: 0 });
const chartRef = ref(null);
const comparisonData = ref({ currentVsPrevious: null, currentVsLastYear: null });

const chartColors = computed(() => {
    const rootStyle = getComputedStyle(document.documentElement);
    const primary = rootStyle.getPropertyValue('--primary-color').trim();

    return {
        textColor: isDarkTheme.value ? '#e5e7eb' : '#4b5563',
        surfaceBorder: isDarkTheme.value ? '#374151' : '#e5e7eb',
        primaryColor: primary,
        gridColor: isDarkTheme.value ? '#374151' : '#e5e7eb',
        trendUpColor: isDarkTheme.value ? '#10b981' : '#059669',
        trendDownColor: isDarkTheme.value ? '#ef4444' : '#dc2626',
        trendStableColor: isDarkTheme.value ? '#6b7280' : '#9ca3af'
    };
});

const fetchTrendData = async () => {
    if (!props.intersectionId) return;

    isLoading.value = true;
    try {
        const endpoint = props.analysisType === 'weekly' ? `${API_BASE_URL}/api/trends/weekly/${props.intersectionId}?weeks_back=${props.weeksBack}` : `${API_BASE_URL}/api/trends/monthly/${props.intersectionId}?months_back=${props.monthsBack}`;

        const response = await axios.get(endpoint);

        if (response.data.status === 'success') {
            processTrendData(response.data);
        } else {
            throw new Error(response.data.message || 'Failed to fetch trend data');
        }
    } catch (error) {
        console.error('Error fetching trend data:', error);
        toast.add({
            severity: 'error',
            summary: 'Error',
            detail: 'Failed to load trend data. Please try again later.',
            life: 5000
        });
    } finally {
        isLoading.value = false;
    }
};

const resetChartZoom = () => {
    if (chartRef.value) {
        const chartInstance = chartRef.value.getChart();
        if (chartInstance) {
            chartInstance.resetZoom();
        }
    }
};

const processTrendData = (data) => {
    const processedData = JSON.parse(JSON.stringify(data));

    if (props.analysisType === 'monthly' && processedData.data?.months?.length > 0) {
        const indices = Array.from({ length: processedData.data.months.length }, (_, i) => i);

        indices.sort((a, b) => {
            const [monthA, yearA] = processedData.data.months[a].split('-').map(Number);
            const [monthB, yearB] = processedData.data.months[b].split('-').map(Number);

            if (yearA !== yearB) return yearA - yearB;
            return monthA - monthB;
        });

        processedData.data.months = indices.map((i) => processedData.data.months[i]);
        processedData.data.average_vehicles = indices.map((i) => processedData.data.average_vehicles[i]);

        if (processedData.data.peak_month) {
            const peakIndex = processedData.data.months.indexOf(processedData.data.peak_month.month);
            if (peakIndex !== -1) {
                processedData.data.peak_month.value = processedData.data.average_vehicles[peakIndex];
            }
        }

        if (processedData.data.trough_month) {
            const troughIndex = processedData.data.months.indexOf(processedData.data.trough_month.month);
            if (troughIndex !== -1) {
                processedData.data.trough_month.value = processedData.data.average_vehicles[troughIndex];
            }
        }
    } else if (props.analysisType === 'weekly' && processedData.data?.weeks?.length > 0) {
        const weeks = [...processedData.data.weeks];
        const values = [...processedData.data.average_vehicles];

        const sortedIndices = weeks
            .map((week, index) => ({ week, index }))
            .sort((a, b) => {
                const [yearA, weekA] = a.week.replace('W', '').split('-').map(Number);
                const [yearB, weekB] = b.week.replace('W', '').split('-').map(Number);
                return yearA !== yearB ? yearA - yearB : weekA - weekB;
            });

        processedData.data.weeks = sortedIndices.map((item) => weeks[item.index]);
        processedData.data.average_vehicles = sortedIndices.map((item) => values[item.index]);

        if (processedData.data.peak_week) {
            const peakIndex = processedData.data.weeks.indexOf(processedData.data.peak_week.week);
            if (peakIndex !== -1) {
                processedData.data.peak_week.value = processedData.data.average_vehicles[peakIndex];
            }
        }

        if (processedData.data.trough_week) {
            const troughIndex = processedData.data.weeks.indexOf(processedData.data.trough_week.week);
            if (troughIndex !== -1) {
                processedData.data.trough_week.value = processedData.data.average_vehicles[troughIndex];
            }
        }
    }

    trendData.value = processedData;

    trendDirection.value = processedData.data?.trend || 'stable';

    if (props.analysisType === 'weekly') {
        peakPeriod.value = processedData.data?.peak_week || { week: 'N/A', value: 0 };
        troughPeriod.value = processedData.data?.trough_week || { week: 'N/A', value: 0 };

        const values = processedData.data?.average_vehicles || [];
        if (values.length >= 2) {
            const first = values[0];
            const last = values[values.length - 1];
            trendPercentage.value = first ? ((last - first) / first) * 100 : 0;
        }
    } else {
        peakPeriod.value = processedData.data?.peak_month || { month: 'N/A', value: 0 };
        troughPeriod.value = processedData.data?.trough_month || { month: 'N/A', value: 0 };

        const monthlyComparison = processedData.data?.monthly_comparison || {};
        comparisonData.value = {
            currentVsPrevious: monthlyComparison.current_vs_previous || null,
            currentVsLastYear: monthlyComparison.current_vs_last_year || null
        };

        if (comparisonData.value.currentVsPrevious?.change_pct !== null && comparisonData.value.currentVsPrevious?.change_pct !== undefined) {
            trendPercentage.value = comparisonData.value.currentVsPrevious.change_pct;
        } else {
            const values = processedData.data?.average_vehicles || [];
            if (values.length >= 2) {
                const first = values[0];
                const last = values[values.length - 1];
                trendPercentage.value = first ? ((last - first) / first) * 100 : 0;
            }
        }
    }

    updateChart();
};

const updateChart = () => {
    if (!trendData.value?.data) return;

    const rootStyle = getComputedStyle(document.documentElement);
    const primaryColor = rootStyle.getPropertyValue('--primary-color').trim();

    const labels = props.analysisType === 'weekly' ? trendData.value.data.weeks : trendData.value.data.months;
    const values = trendData.value.data.average_vehicles || [];

    chartData.value = {
        labels: labels,
        datasets: [
            {
                label: 'Average Vehicles',
                data: values,
                tension: 0.4,
                borderColor: primaryColor,
                backgroundColor: primaryColor + '33',
                pointBackgroundColor: primaryColor,
                pointBorderColor: isDarkTheme.value ? '#1f2937' : '#ffffff',
                pointHoverBackgroundColor: '#ffffff',
                pointHoverBorderColor: primaryColor,
                pointBorderWidth: 2,
                pointRadius: 4
            }
        ]
    };

    setChartOptions();
};

const setChartOptions = () => {
    const isDark = isDarkTheme.value;
    const colors = chartColors.value;

    chartOptions.value = {
        responsive: true,
        maintainAspectRatio: false,

        layout: {
            padding: {
                top: 10,
                bottom: 30,
                left: 10,
                right: 20
            }
        },
        plugins: {
            zoom: {
                pan: {
                    enabled: true,
                    mode: 'x'
                },
                zoom: {
                    wheel: {
                        enabled: true
                    },
                    pinch: {
                        enabled: true
                    },
                    mode: 'x'
                }
            },
            legend: {
                display: true,
                position: 'top',
                align: 'end',
                labels: {
                    color: colors.textColor,
                    usePointStyle: true,
                    boxWidth: 8
                }
            },
            title: {
                display: false
            },
            tooltip: {
                mode: 'index',
                intersect: false,
                backgroundColor: isDark ? '#1f2937' : '#ffffff',
                titleColor: isDark ? '#f3f4f6' : '#111827',
                bodyColor: isDark ? '#e5e7eb' : '#4b5563',
                borderColor: colors.surfaceBorder,
                borderWidth: 1,
                padding: 12
            },
            annotation: {
                annotations: {
                    line1: {
                        type: 'line',
                        yMin: 0,
                        yMax: 0,
                        borderColor: 'rgba(255, 99, 132, 0.5)',
                        borderWidth: 2,
                        borderDash: [6, 6],
                        display: trendDirection.value !== 'stable'
                    }
                }
            }
        },
        scales: {
            x: {
                grid: {
                    display: false,
                    drawBorder: false
                },
                ticks: {
                    color: colors.textColor,
                    autoSkip: true,
                    maxTicksLimit: 12,
                    maxRotation: 45,
                    minRotation: 0,
                    padding: 5
                }
            },
            y: {
                grid: {
                    color: colors.gridColor,
                    drawBorder: false,
                    borderDash: [3, 3]
                },
                ticks: {
                    color: colors.textColor,
                    padding: 10
                },
                title: {
                    display: false
                },
                beginAtZero: true
            }
        },
        clip: false,
        interaction: {
            mode: 'nearest',
            axis: 'x',
            intersect: false
        },
        elements: {
            point: {
                radius: 3,
                hoverRadius: 6,
                hoverBorderWidth: 2
            },
            line: {
                borderWidth: 3,
                tension: 0.4
            }
        }
    };
};

const getTrendIcon = () => {
    switch (trendDirection.value) {
        case 'increasing':
            return 'pi pi-arrow-up';
        case 'decreasing':
            return 'pi pi-arrow-down';
        default:
            return 'pi pi-minus';
    }
};

const getTrendColor = () => {
    switch (trendDirection.value) {
        case 'increasing':
            return 'text-green-500';
        case 'decreasing':
            return 'text-red-500';
        default:
            return 'text-gray-500';
    }
};

const formatNumber = (num) => {
    return num ? Math.round(num).toLocaleString() : 'N/A';
};

watch(isDarkTheme, () => {
    if (trendData.value) {
        updateChart();
    }
});

watch(
    [() => props.intersectionId, () => props.analysisType, () => props.monthsBack, () => props.weeksBack],
    () => {
        fetchTrendData();
    },
    { immediate: true }
);
</script>

<template>
    <div class="trend-analysis-container p-2">
        <div v-if="isLoading" class="flex justify-center items-center" style="height: 400px">
            <i class="pi pi-spin pi-spinner" style="font-size: 2rem"></i>
        </div>

        <div v-else-if="!trendData" class="flex justify-center items-center" style="height: 400px">
            <div class="text-center">
                <i class="pi pi-chart-line" style="font-size: 3rem; color: var(--surface-400)"></i>
                <p class="mt-3 text-600">No trend data available</p>
            </div>
        </div>

        <div v-else>
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-4 mb-6">
                <div class="col-span-1">
                    <div :class="['card shadow-sm border-round p-3 h-full border-t-4 transition-all duration-300', trendDirection === 'increasing' ? 'border-green-600' : trendDirection === 'decreasing' ? 'border-red-600' : 'border-gray-400']">
                        <div class="flex justify-between mb-3">
                            <div>
                                <span class="block text-muted-color font-bold mb-2 text-sm">Current Trend</span>
                                <div class="text-900 dark:text-surface-0 font-bold text-xl">
                                    {{ trendDirection === 'increasing' ? 'Up' : trendDirection === 'decreasing' ? 'Down' : 'Stable' }}
                                    <span v-if="trendData?.data?.trend_percentage !== null" class="text-sm ml-1" :class="trendDirection === 'increasing' ? 'text-green-500' : 'text-red-500'">
                                        {{ Math.abs(trendData.data.trend_percentage).toFixed(1) }}%
                                    </span>
                                </div>
                            </div>
                            <div :class="['flex items-center justify-center rounded-lg w-8 h-8', trendDirection === 'increasing' ? 'bg-green-200' : trendDirection === 'decreasing' ? 'bg-red-200' : 'bg-gray-200']">
                                <i :class="['pi text-sm', getTrendIcon(), trendDirection === 'increasing' ? 'text-green-600' : trendDirection === 'decreasing' ? 'text-red-600' : 'text-gray-600']"></i>
                            </div>
                        </div>
                        <span :class="['font-bold text', trendDirection === 'increasing' ? 'text-green-500' : 'text-red-500']">
                            {{ trendDirection === 'increasing' ? 'Growth' : 'Decline' }}
                        </span>
                        <span class="text-muted-color ml-1 text-sm text-gray-500">vs. start</span>
                    </div>
                </div>

                <div class="col-span-1">
                    <div class="card shadow-sm border-round p-3 h-full border-t-4 border-blue-500">
                        <div class="flex justify-between mb-3">
                            <div>
                                <span class="block text-muted-color font-bold mb-2 text-sm">Peak {{ analysisType === 'weekly' ? 'Week' : 'Month' }}</span>
                                <div class="text-900 dark:text-surface-0 font-bold text-xl">
                                    {{ analysisType === 'weekly' ? peakPeriod.week : peakPeriod.month }}
                                </div>
                            </div>
                            <div class="flex items-center justify-center bg-blue-100 rounded-lg w-8 h-8">
                                <i class="pi pi-arrow-up text-blue-600 text-sm"></i>
                            </div>
                        </div>
                        <span class="text-blue-500 font-bold text">{{ formatNumber(peakPeriod.value) }}</span>
                        <span class="text-muted-color ml-1 text-sm text-gray-500">vehicles</span>
                    </div>
                </div>

                <div class="col-span-1">
                    <div class="card shadow-sm border-round p-3 h-full border-t-4 border-orange-500">
                        <div class="flex justify-between mb-3">
                            <div>
                                <span class="block text-muted-color font-bold mb-2 text-sm">Lowest {{ analysisType === 'weekly' ? 'Week' : 'Month' }}</span>
                                <div class="text-900 dark:text-surface-0 font-bold text-xl">
                                    {{ analysisType === 'weekly' ? troughPeriod.week : troughPeriod.month }}
                                </div>
                            </div>
                            <div class="flex items-center justify-center bg-orange-100 rounded-lg w-8 h-8">
                                <i class="pi pi-arrow-down text-orange-600 text-sm"></i>
                            </div>
                        </div>
                        <span class="text-orange-500 font-bold text">{{ formatNumber(troughPeriod.value) }}</span>
                        <span class="text-muted-color ml-1 text-sm text-gray-500">vehicles</span>
                    </div>
                </div>

                <div class="col-span-1">
                    <div class="card shadow-sm border-round p-3 h-full border-t-4 border-purple-500">
                        <div class="flex justify-between mb-3">
                            <div>
                                <span class="block text-muted-color font-bold mb-2 text-sm">Average Vehicles</span>
                                <div v-if="trendData?.data?.average_vehicles?.length > 0" class="text-900 dark:text-surface-0 font-bold text-xl">
                                    {{ Math.round(trendData.data.average_vehicles.reduce((a, b) => a + b, 0) / trendData.data.average_vehicles.length).toLocaleString() }}
                                </div>
                                <div v-else class="text-900 dark:text-surface-0 font-bold text-xl">N/A</div>
                            </div>
                            <div class="flex items-center justify-center bg-purple-100 rounded-lg w-8 h-8">
                                <i class="pi pi-chart-line text-purple-600 text-sm"></i>
                            </div>
                        </div>
                        <span class="text-purple-500 font-bold text">Average</span>
                        <span class="text-muted-color ml-1 text-sm text-gray-500">per {{ analysisType === 'weekly' ? 'week' : 'month' }}</span>
                    </div>
                </div>

                <div class="col-span-1">
                    <div class="card shadow-sm border-round p-3 h-full border-t-4 border-cyan-500">
                        <div class="flex justify-between mb-3">
                            <div>
                                <span class="block text-muted-color font-bold mb-2 text-sm">Data Span</span>
                                <div class="text-900 dark:text-surface-0 font-bold text-xl">
                                    {{ analysisType === 'weekly' ? trendData?.time_period?.weeks_analyzed : trendData?.time_period?.months_analyzed }}
                                    <span class="text-sm font-normal text-gray-500">{{ analysisType === 'weekly' ? 'Wks' : 'Mos' }}</span>
                                </div>
                            </div>
                            <div class="flex items-center justify-center bg-cyan-100 rounded-lg w-8 h-8">
                                <i class="pi pi-calendar text-cyan-600 text-sm"></i>
                            </div>
                        </div>
                        <span class="text-cyan-500 font-bold text">History</span>
                        <span class="text-muted-color ml-1 text-sm text-gray-500">records</span>
                    </div>
                </div>
            </div>

            <div class="shadow-none border-none bg-transparent p-0 mb-6">
                <div class="flex align-items-center mb-7">
                    <span class="block text-muted-color font-bold flex-shrink-0">
                        {{ analysisType === 'weekly' ? 'Weekly' : 'Monthly' }} analysis at intersection:
                        <span class="text-black dark:text-surface-0 font-bold text-2xl ml-2">
                            {{ intersectionName || 'Selected Intersection' }}
                        </span>
                    </span>

                    <Button v-if="chartData" icon="pi pi-search-minus" label="Reset Zoom" class="p-button-outlined p-button-sm ml-auto h-2rem custom-btn-reset" @click="resetChartZoom" />
                </div>

                <div class="chart-wrapper relative shadow-md border-round p-5 surface-card">
                    <div v-if="isLoading" class="loading-overlay absolute inset-0 flex items-center justify-center bg-white/50 z-10">
                        <ProgressSpinner style="width: 40px; height: 40px" strokeWidth="4" />
                    </div>

                    <div class="relative" style="height: 500px"><Chart ref="chartRef" type="line" :data="chartData" :options="chartOptions" class="h-full" /></div>
                </div>
            </div>

            <div v-if="analysisType === 'monthly' && comparisonData" class="grid grid-cols-1 md:grid-cols-2 gap-4 mt-6">
                <div class="col-span-1">
                    <div
                        v-if="comparisonData.currentVsPrevious"
                        :class="[
                            'card shadow-sm border-round p-3 h-full border-t-4 transition-all duration-300',
                            comparisonData.currentVsPrevious.direction === 'up' ? 'border-green-600' : comparisonData.currentVsPrevious.direction === 'down' ? 'border-red-600' : 'border-gray-400'
                        ]"
                    >
                        <div class="flex justify-between mb-3">
                            <div>
                                <span class="block text-muted-color font-bold mb-2 text-sm">Month-over-Month</span>
                                <div class="text-900 dark:text-surface-0 font-bold text-xl">
                                    {{ comparisonData.currentVsPrevious.change_pct !== null ? Math.abs(comparisonData.currentVsPrevious.change_pct).toFixed(1) + '%' : 'N/A' }}
                                </div>
                            </div>
                            <div
                                :class="[
                                    'flex items-center justify-center rounded-lg w-8 h-8',
                                    comparisonData.currentVsPrevious.direction === 'up' ? 'bg-green-100' : comparisonData.currentVsPrevious.direction === 'down' ? 'bg-red-100' : 'bg-gray-100'
                                ]"
                            >
                                <i
                                    :class="[
                                        'pi text-sm',
                                        comparisonData.currentVsPrevious.direction === 'up' ? 'pi-arrow-up text-green-600' : comparisonData.currentVsPrevious.direction === 'down' ? 'pi-arrow-down text-red-600' : 'pi-minus text-gray-600'
                                    ]"
                                ></i>
                            </div>
                        </div>
                        <span :class="['font-bold text-sm', comparisonData.currentVsPrevious.direction === 'up' ? 'text-green-500' : comparisonData.currentVsPrevious.direction === 'down' ? 'text-red-500' : 'text-gray-500']">
                            {{ comparisonData.currentVsPrevious.direction === 'up' ? 'Increase' : comparisonData.currentVsPrevious.direction === 'down' ? 'Decrease' : 'Stable' }}
                        </span>
                        <span class="text-muted-color ml-1 text-sm text-gray-500">vs. last month</span>
                    </div>
                    <div v-else class="card shadow-sm border-round p-3 h-full border-t-4 border-gray-300 flex items-center justify-center text-gray-400">No MoM comparison available</div>
                </div>

                <div class="col-span-1">
                    <div
                        v-if="comparisonData.currentVsLastYear"
                        :class="[
                            'card shadow-sm border-round p-3 h-full border-t-4 transition-all duration-300',
                            comparisonData.currentVsLastYear.direction === 'up' ? 'border-green-600' : comparisonData.currentVsLastYear.direction === 'down' ? 'border-red-600' : 'border-gray-400'
                        ]"
                    >
                        <div class="flex justify-between mb-3">
                            <div>
                                <span class="block text-muted-color font-bold mb-2 text-sm">Year-over-Year</span>
                                <div class="text-900 dark:text-surface-0 font-bold text-xl">
                                    {{ comparisonData.currentVsLastYear.change_pct !== null ? Math.abs(comparisonData.currentVsLastYear.change_pct).toFixed(1) + '%' : 'N/A' }}
                                </div>
                            </div>
                            <div
                                :class="[
                                    'flex items-center justify-center rounded-lg w-8 h-8',
                                    comparisonData.currentVsLastYear.direction === 'up' ? 'bg-green-100' : comparisonData.currentVsLastYear.direction === 'down' ? 'bg-red-100' : 'bg-gray-100'
                                ]"
                            >
                                <i
                                    :class="[
                                        'pi text-sm',
                                        comparisonData.currentVsLastYear.direction === 'up' ? 'pi-arrow-up text-green-600' : comparisonData.currentVsLastYear.direction === 'down' ? 'pi-arrow-down text-red-600' : 'pi-minus text-gray-600'
                                    ]"
                                ></i>
                            </div>
                        </div>
                        <span :class="['font-bold text-sm', comparisonData.currentVsLastYear.direction === 'up' ? 'text-green-500' : comparisonData.currentVsLastYear.direction === 'down' ? 'text-red-500' : 'text-gray-500']">
                            {{ comparisonData.currentVsLastYear.direction === 'up' ? 'Increase' : comparisonData.currentVsLastYear.direction === 'down' ? 'Decrease' : 'Stable' }}
                        </span>
                        <span class="text-muted-color ml-1 text-sm text-gray-500">vs. last year</span>
                    </div>
                    <div v-else class="card shadow-sm border-round p-3 h-full border-t-4 border-gray-300 flex items-center justify-center text-gray-400">No YoY comparison available</div>
                </div>
            </div>
        </div>
    </div>
</template>

<style scoped>
.trend-analysis-container {
    height: 100%;
}

.surface-card {
    transition:
        transform 0.2s,
        box-shadow 0.2s;
}

.chart-wrapper {
    position: relative;
    background-color: var(--surface-card);
    border: 1px solid var(--surface-border);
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

:deep(.p-chart) {
    height: 100%;
}

.loading-overlay {
    position: absolute;
    inset: 0;
    display: flex;
    justify-content: center;
    align-items: center;
    background: rgba(255, 255, 255, 0.6);
    z-index: 5;
    border-radius: inherit;
}

@media screen and (max-width: 768px) {
    .surface-card {
        margin-bottom: 1rem;
    }
    .custom-btn-reset :deep(.p-button-label) {
        display: none;
    }
    .h-2rem {
        width: 2rem !important;
    }
}
</style>
