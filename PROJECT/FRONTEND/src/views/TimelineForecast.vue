<script setup>
import { API_BASE_URL, TRAFFIC_CONFIG } from '@/constants';
import axios from 'axios';
import Chart from 'chart.js/auto';
import zoomPlugin from 'chartjs-plugin-zoom';
import { computed, onMounted, ref, watch } from 'vue';

Chart.register(zoomPlugin);

/* ================= STATE ================= */

const dailyCanvas = ref(null);
const weeklyCanvas = ref(null);

let dailyChart = null;
let weeklyChart = null;

const forecasts = ref([]);
const roads = ref([]);
const availableDates = ref([]);
const selectedRoad = ref(null);
const selectedDate = ref(new Date()); // Mặc định chọn ngày hôm nay
const dailyData = ref([]);
const weeklyData = ref([]);
const peakDay = ref(null);
const isLoading = ref(true);

const maxDate = computed(() => {
    const max = new Date();
    max.setDate(max.getDate() + 3);
    return max;
});

function resetDailyZoom() {
    if (dailyChart) {
        dailyChart.resetZoom();
    }
}

function resetWeeklyZoom() {
    if (weeklyChart) {
        weeklyChart.resetZoom();
    }
}

/* ================= CHART RENDERING ================= */

function renderDailyChart() {
    if (dailyChart) dailyChart.destroy();
    if (!dailyCanvas.value || !dailyData.value || dailyData.value.length === 0) {
        console.warn('TimelineForecast: Cannot render daily chart - missing canvas or data');
        return;
    }

    const data = dailyData.value;
    const allLabels = data.map((item) => `${item.hour}h`);
    // Past Data: màu xanh (primary color)
    const primaryColor = getComputedStyle(document.documentElement).getPropertyValue('--primary-color').trim() || '#3b82f6';
    // Forecast: màu xám (#94a3b8) - cố định để đảm bảo hiển thị màu xám
    const forecastColor = '#94a3b8'; // Màu xám cố định cho forecast

    // Xử lý dữ liệu: Past Data và Forecast
    const pastData = data.map((item) => {
        if (item.isPast && !item.isEmpty && item.vehicles !== null) {
            return item.vehicles;
        }
        return null;
    });

    const forecastData = data.map((item) => {
        // Forecast data: isPast = false (dự đoán)
        if (!item.isPast && !item.isEmpty && item.vehicles !== null) {
            return item.vehicles;
        }
        return null;
    });

    console.log('TimelineForecast: Rendering daily chart with', data.length, 'data points');
    console.log('TimelineForecast: Past data points:', pastData.filter(d => d !== null).length);
    console.log('TimelineForecast: Forecast data points:', forecastData.filter(d => d !== null).length);

    dailyChart = new Chart(dailyCanvas.value, {
        type: 'line',
        data: {
            labels: allLabels,
            datasets: [
                {
                    label: 'Past Data',
                    data: pastData,
                    borderColor: primaryColor,
                    backgroundColor: primaryColor + '40',
                    tension: 0.4,
                    spanGaps: true, // Cho phép bỏ qua gaps
                    pointRadius: 3,
                    pointHoverRadius: 5,
                    pointBackgroundColor: primaryColor,
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2
                },
                {
                    label: 'Forecast',
                    data: forecastData,
                    borderColor: forecastColor, // Màu xám cho forecast
                    backgroundColor: forecastColor + '40', // Màu xám với opacity
                    tension: 0.4,
                    spanGaps: true, // Cho phép bỏ qua gaps
                    borderDash: [5, 5], // Đường nét đứt cho forecast
                    pointRadius: 3,
                    pointHoverRadius: 5,
                    pointBackgroundColor: forecastColor, // Màu xám cho điểm
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2
                }
            ]
        },
        options: {
            maintainAspectRatio: false,
            responsive: true,
            plugins: {
                zoom: {
                    pan: {
                        enabled: true,
                        mode: 'x',
                        threshold: 10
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
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    callbacks: {
                        afterLabel: (context) => {
                            const dataIndex = context.dataIndex;
                            const item = data[dataIndex];
                            if (!item.isPast && item.status) {
                                return `Status: ${item.status}`;
                            }
                            return '';
                        }
                    }
                }
            },
            scales: {
                x: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Hour'
                    }
                },
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Vehicles'
                    },
                    ticks: {
                        stepSize: 1,
                        precision: 0
                    }
                }
            },
            elements: {
                point: {
                    radius: 3,
                    hoverRadius: 5
                },
                line: {
                    borderWidth: 2
                }
            }
        }
    });
    
    console.log('TimelineForecast: Daily chart rendered successfully');
}

function renderWeeklyChart() {
    if (weeklyChart) weeklyChart.destroy();
    if (!weeklyCanvas.value || !weeklyData.value || weeklyData.value.length === 0) {
        console.warn('TimelineForecast: Cannot render weekly chart - missing canvas or data');
        return;
    }

    // Past Data: màu xanh (primary color)
    const primaryColor = getComputedStyle(document.documentElement).getPropertyValue('--primary-color').trim() || '#3b82f6';
    // Forecast: màu xám (#94a3b8) - cố định để đảm bảo hiển thị màu xám
    const forecastColor = '#94a3b8'; // Màu xám cố định cho forecast
    const data = weeklyData.value;

    // Xử lý dữ liệu cho weekly chart
    const chartData = data.map((d) => {
        if (d.isEmpty || d.vehicles === null) return null;
        return Math.round(d.vehicles * 100) / 100; // Làm tròn 2 chữ số
    });

    const chartColors = data.map((d) => {
        if (d.isEmpty || d.vehicles === null) return 'rgba(0,0,0,0.1)';
        // Past data (isPast = true): màu xanh
        // Forecast (isPast = false và isForecast = true): màu xám
        if (d.isPast) {
            return primaryColor; // Dữ liệu thật - màu xanh
        } else if (d.isForecast) {
            return forecastColor; // Dự đoán - màu xám
        } else {
            return primaryColor; // Mặc định - màu xanh
        }
    });

    console.log('TimelineForecast: Rendering weekly chart with', data.length, 'data points');
    console.log('TimelineForecast: Weekly data:', chartData);

    weeklyChart = new Chart(weeklyCanvas.value, {
        type: 'bar',
        data: {
            labels: data.map((d) => d.day),
            datasets: [
                {
                    label: 'Vehicles',
                    data: chartData,
                    backgroundColor: chartColors,
                    borderColor: chartColors,
                    borderWidth: 1,
                    borderRadius: 6
                }
            ]
        },
        options: {
            maintainAspectRatio: false,
            responsive: true,
            plugins: {
                zoom: {
                    pan: {
                        enabled: true,
                        mode: 'x',
                        threshold: 10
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
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false
                }
            },
            scales: {
                x: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Day'
                    }
                },
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Vehicles'
                    },
                    ticks: {
                        stepSize: 1,
                        precision: 0
                    }
                }
            }
        }
    });
    
    console.log('TimelineForecast: Weekly chart rendered successfully');
}

/* ================= LIFECYCLE ================= */

onMounted(async () => {
    isLoading.value = true;
    try {
        console.log('TimelineForecast: Loading data from API...');
        
        // Fetch intersections và dates từ API
        const [intersectionsRes, datesRes] = await Promise.all([
            axios.get(`${API_BASE_URL}/api/intersections?filter_test_streams=false&include_names=false`),
            axios.get(`${API_BASE_URL}/api/forecast/dates`)
        ]);
        
        // Lấy tất cả intersection_id từ API
        const intersectionsData = intersectionsRes.data.data || [];
        // Nếu response là array of objects, lấy intersection_id, nếu là array of strings thì dùng trực tiếp
        roads.value = intersectionsData.map(item => 
            typeof item === 'string' ? item : item.intersection_id || item
        );
        console.log('TimelineForecast: Intersections loaded:', roads.value);
        
        if (roads.value.length > 0) {
            selectedRoad.value = roads.value[0];
        } else {
            console.warn('TimelineForecast: No intersections available');
            isLoading.value = false;
            return;
        }

        const dateStrings = datesRes.data.dates || [];
        console.log('TimelineForecast: Dates loaded:', dateStrings);
        
        // Mặc định chọn ngày hôm nay
        selectedDate.value = new Date();
        
        if (dateStrings.length > 0) {
            availableDates.value = dateStrings.map((d) => new Date(d)).sort((a, b) => a - b);
            // Giữ nguyên selectedDate (đã là ngày hôm nay)
        } else {
            // Nếu không có dates, vẫn sử dụng ngày hiện tại (đã set ở trên)
            console.warn('TimelineForecast: No dates available, using current date');
        }

        await loadDataForDate(selectedDate.value);
    } catch (error) {
        console.error('TimelineForecast: Error loading traffic data:', error);
    } finally {
        isLoading.value = false;
    }
});

async function loadDataForDate(date) {
    if (!date || !selectedRoad.value) {
        console.warn('TimelineForecast: Cannot load data - missing date or road');
        return;
    }

    try {
        isLoading.value = true;
        const dateStr = typeof date === 'string' ? date : date.toISOString().split('T')[0];
        
        console.log(`TimelineForecast: Fetching data for road: ${selectedRoad.value}, date: ${dateStr}`);

        // Fetch từ API sử dụng axios như Dashboard.vue
        const [dailyRes, weeklyRes] = await Promise.all([
            axios.get(`${API_BASE_URL}/api/forecast/daily-timeline`, {
                params: {
                    road: selectedRoad.value,
                    date: dateStr
                }
            }),
            axios.get(`${API_BASE_URL}/api/forecast/weekly-timeline`, {
                params: {
                    road: selectedRoad.value,
                    base_date: dateStr
                }
            })
        ]);

        const daily = dailyRes.data.timeline || [];
        const weekly = weeklyRes.data.timeline || [];

        console.log('TimelineForecast: Daily data:', daily);
        console.log('TimelineForecast: Weekly data:', weekly);

        dailyData.value = daily;
        weeklyData.value = weekly;

        // Tính peak day từ weekly data (sử dụng status từ API nếu có)
        const forecastDays = weeklyData.value.filter((d) => !d.isPast && !d.isEmpty && d.vehicles !== null);
        if (forecastDays.length > 0) {
            const peak = forecastDays.reduce((max, day) => {
                return day.vehicles > max.vehicles ? day : max;
            }, forecastDays[0]);

            peakDay.value = {
                day: peak.day,
                vehicles: Math.round(peak.vehicles),
                congestion: peak.status || (peak.vehicles >= 15 ? 'JAM' : peak.vehicles >= 10 ? 'CROWDED' : 'CLEAR')
            };
        } else {
            peakDay.value = null;
        }

        // Render charts sau khi data đã load
        // Đợi một chút để đảm bảo DOM đã sẵn sàng
        await new Promise(resolve => setTimeout(resolve, 300));
        
        // Kiểm tra canvas elements trước khi render
        if (dailyCanvas.value && weeklyCanvas.value) {
            renderDailyChart();
            renderWeeklyChart();
            console.log('TimelineForecast: Data loaded and charts rendered');
        } else {
            console.warn('TimelineForecast: Canvas elements not ready, retrying...');
            await new Promise(resolve => setTimeout(resolve, 200));
            if (dailyCanvas.value && weeklyCanvas.value) {
                renderDailyChart();
                renderWeeklyChart();
            }
        }
    } catch (error) {
        console.error('TimelineForecast: Error loading data for date:', error);
        dailyData.value = [];
        weeklyData.value = [];
    } finally {
        isLoading.value = false;
    }
}

function getTrafficStatus(vehicles) {
    if (vehicles >= TRAFFIC_CONFIG.THRESHOLD.HIGH) {
        return TRAFFIC_CONFIG.STATUS.JAM;
    }
    if (vehicles >= TRAFFIC_CONFIG.THRESHOLD.LOW) {
        return TRAFFIC_CONFIG.STATUS.CROWDED;
    }
    return TRAFFIC_CONFIG.STATUS.CLEAR;
}

watch([selectedDate, selectedRoad], async () => {
    if (selectedDate.value && selectedRoad.value) {
        console.log('TimelineForecast: Road or Date changed, reloading...');
        await loadDataForDate(selectedDate.value);
    }
});

watch([dailyData, weeklyData], () => {
    if (dailyData.value && dailyData.value.length > 0) {
        setTimeout(() => {
            if (dailyCanvas.value) {
                renderDailyChart();
            }
        }, 150);
    }
    if (weeklyData.value && weeklyData.value.length > 0) {
        setTimeout(() => {
            if (weeklyCanvas.value) {
                renderWeeklyChart();
            }
        }, 150);
    }
});
</script>
<template>
    <div class="grid grid-cols-12 gap-4 mt-6">
        <div class="col-span-12 lg:col-span-6">
            <div class="card mb-0 h-full border-t-4 border-primary">
                <div class="flex justify-between mb-4">
                    <div class="w-full mr-3">
                        <span class="block text-muted-color font-bold mb-4">Analysis Settings</span>

                        <div class="grid grid-cols-2 gap-4">
                            <div class="col-span-1">
                                <label class="block font-medium text-muted-color mb-2">Intersection:</label>
                                <Select v-model="selectedRoad" :options="roads" class="w-full">
                                    <template #value="slotProps">
                                        <div v-if="slotProps.value" class="flex items-center">
                                            <span class="truncate">{{ slotProps.value.replace(/_/g, ' ') }}</span>
                                        </div>
                                    </template>
                                    <template #option="slotProps">
                                        <div class="flex items-center">
                                            <i class="pi pi-map-marker mr-2 text-primary"></i>
                                            <span>{{ slotProps.option.replace(/_/g, ' ') }}</span>
                                        </div>
                                    </template>
                                </Select>
                            </div>

                            <div class="col-span-1">
                                <label class="block font-medium text-muted-color mb-2">Select Date:</label>
                                <DatePicker v-model="selectedDate" :maxDate="maxDate" dateFormat="yy-mm-dd" showIcon fluid class="w-full" />
                            </div>
                        </div>
                    </div>

                    <div class="flex items-center justify-center bg-primary-100 dark:bg-blue-400/10 rounded-border flex-shrink-0 mt-1" style="width: 2.5rem; height: 2.5rem">
                        <i class="pi pi-sliders-h text-primary text-xl!"></i>
                    </div>
                </div>
                <div class="mt-2">
                    <span class="text-primary font-bold">Active </span>
                    <span class="text-muted-color">monitoring traffic data</span>
                </div>
            </div>
        </div>

        <div class="col-span-12 lg:col-span-6">
            <div class="card mb-0 h-full border-t-4 border-yellow-500">
                <div class="flex justify-between mb-4">
                    <div>
                        <span class="block text-muted-color font-bold mb-4">Peak Prediction</span>
                        <div v-if="peakDay">
                            <div class="text-black dark:text-surface-0 font-bold text-2xl mb-1">{{ peakDay.day }}</div>
                            <div class="mt-2">
                                <span class="text-primary font-bold text-3xl">{{ peakDay.vehicles }}</span>
                                <span class="text-muted-color font-bold text-lg ml-2">Vehicles</span>
                            </div>
                        </div>
                        <div v-else class="py-3 text-muted-color italic">No peak data available</div>
                    </div>

                    <div v-if="peakDay" class="flex items-center justify-center bg-yellow-100 dark:bg-red-400/10 rounded-border flex-shrink-0" style="width: 2.5rem; height: 2.5rem">
                        <i class="pi pi-bolt text-yellow-500 text-xl!"></i>
                    </div>
                    <div v-else class="flex items-center justify-center bg-purple-100 dark:bg-purple-400/10 rounded-border flex-shrink-0" style="width: 2.5rem; height: 2.5rem">
                        <i class="pi pi-info-circle text-purple-500 text-xl!"></i>
                    </div>
                </div>
                <div v-if="peakDay">
                    <span class="font-bold">Status: </span>
                    <span class="text-muted-color font-bold" :style="{ color: `var(${getTrafficStatus(peakDay.vehicles).colorVar})` }">
                        {{ peakDay.congestion }}
                    </span>
                </div>
            </div>
        </div>

        <div class="col-span-12 lg:col-span-6 mt-2">
            <div class="card mb-0 border-t-4 border-green-500">
                <div class="flex items-center justify-between mb-4">
                    <span class="block text-muted-color font-bold">Weekly Trend</span>
                    <Button v-if="weeklyData.length > 0" icon="pi pi-search-minus" label="Reset Zoom" class="p-button-outlined p-button-sm ml-auto" @click="resetWeeklyZoom" />
                </div>
                <div style="height: 350px">
                    <canvas ref="weeklyCanvas"></canvas>
                </div>
            </div>
        </div>

        <div class="col-span-12 lg:col-span-6 mt-2">
            <div class="card mb-0 h-full border-t-4 border-purple-500">
                <div class="flex items-center justify-between mb-4">
                    <span class="block text-muted-color font-bold">Daily Forecast (0h – 23h)</span>
                    <Button v-if="dailyData.length > 0" icon="pi pi-search-minus" label="Reset Zoom" class="p-button-outlined p-button-sm ml-auto" @click="resetDailyZoom" />
                </div>
                <div style="height: 350px">
                    <canvas ref="dailyCanvas"></canvas>
                </div>
            </div>
        </div>
    </div>
</template>

<style scoped>
.timeline-forecast-container {
    padding: 0;
    margin: 0;
    height: 100%;
    max-height: calc(100vh - 10rem);
    overflow: hidden;
}

.forecast-card {
    background: var(--surface-card);
    padding: 1.25rem;
    margin-bottom: 0;
    border-radius: var(--content-border-radius);
}

.forecast-select {
    appearance: none;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath fill='%23666' d='M6 9L1 4h10z'/%3E%3C/svg%3E");
    background-repeat: no-repeat;
    background-position: right 0.75rem center;
    padding-right: 2rem;
    cursor: pointer;
    transition: all 0.2s;
}

.forecast-select:hover {
    border-color: var(--primary-color);
}

.forecast-select:focus {
    outline: none;
    border-color: var(--primary-color);
    box-shadow: 0 0 0 0.2rem rgba(var(--primary-color-rgb), 0.2);
}

@media (max-width: 768px) {
    .forecast-card {
        padding: 1rem;
    }

    .timeline-forecast-container {
        gap: 0.75rem;
    }
}
</style>
