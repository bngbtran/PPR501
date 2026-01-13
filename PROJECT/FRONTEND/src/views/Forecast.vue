<!-- <script setup>
import { API_BASE_URL } from '@/constants';
import axios from 'axios';
import Chart from 'chart.js/auto';
import zoomPlugin from 'chartjs-plugin-zoom';
import { useToast } from 'primevue/usetoast';
import { computed, onMounted, ref, watch } from 'vue';

Chart.register(zoomPlugin);

/* ================= SERVICES ================= */
const toast = useToast();

/* ================= STATE ================= */
const roads = ref([]);
const availableDates = ref([]);
const selectedRoad = ref(null);
const selectedDate = ref(new Date()); // Mặc định chọn ngày hôm nay
const isLoading = ref(false);
const isLoadingData = ref(false);
const errorMessage = ref(null);

const weeklyCanvas = ref(null);
const dailyCanvas = ref(null);

let weeklyChart = null;
let dailyChart = null;

/* ================= HELPERS ================= */
const formatNumber = (num) => {
    if (num === null || num === undefined) return '0';
    return Math.round(num).toLocaleString();
};

const zoomOptions = {
    zoom: {
        wheel: {
            enabled: true
        },
        pinch: {
            enabled: true
        },
        mode: 'x'
    },
    pan: {
        enabled: true,
        mode: 'x'
    }
};

/* ================= COMPUTED ================= */
const dayLabel = computed(() => {
    if (!selectedDate.value) return 'Select Date';
    const date = typeof selectedDate.value === 'string' ? new Date(selectedDate.value) : selectedDate.value;
    return date.toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' });
});

const dailyData = ref([]);
const weeklyData = ref([]);

/* ================= COMPUTED STATISTICS ================= */
const mostCongestedHour = computed(() => {
    if (!dailyData.value || dailyData.value.length === 0) return { hour: 0, vehicles: 0 };
    const validData = dailyData.value.filter((d) => d.vehicles !== null && !d.isEmpty);
    if (validData.length === 0) return { hour: 0, vehicles: 0 };
    return validData.reduce((a, b) => (b.vehicles > a.vehicles ? b : a), validData[0]);
});

const averageVehicles = computed(() => {
    if (!dailyData.value || dailyData.value.length === 0) return 0;
    const validData = dailyData.value.filter((d) => d.vehicles !== null && !d.isEmpty);
    if (validData.length === 0) return 0;
    const sum = validData.reduce((acc, d) => acc + d.vehicles, 0);
    return Math.round(sum / validData.length);
});

const minVehicles = computed(() => {
    if (!dailyData.value || dailyData.value.length === 0) return 0;
    const validData = dailyData.value.filter((d) => d.vehicles !== null && !d.isEmpty);
    if (validData.length === 0) return 0;
    return Math.min(...validData.map((d) => d.vehicles));
});

const maxVehicles = computed(() => {
    if (!dailyData.value || dailyData.value.length === 0) return 0;
    const validData = dailyData.value.filter((d) => d.vehicles !== null && !d.isEmpty);
    if (validData.length === 0) return 0;
    return Math.max(...validData.map((d) => d.vehicles));
});

const dataQuality = computed(() => {
    if (!dailyData.value || dailyData.value.length === 0) return 0;
    const validData = dailyData.value.filter((d) => d.vehicles !== null && !d.isEmpty);
    return Math.round((validData.length / dailyData.value.length) * 100);
});

const hasData = computed(() => {
    return dailyData.value.length > 0 || weeklyData.value.length > 0;
});

const maxDate = computed(() => {
    const max = new Date();
    max.setDate(max.getDate() + 3);
    return max;
});

/* ================= CHART FUNCTIONS ================= */
function renderWeeklyChart() {
    if (weeklyChart) weeklyChart.destroy();
    if (!weeklyCanvas.value || !weeklyData.value || weeklyData.value.length === 0) return;

    const data = weeklyData.value;
    // Past Data: màu xanh (#22c55e - green-500)
    const pastDataColor = '#22c55e';
    // Forecast: màu xám (#94a3b8 - secondary)
    const forecastColor = getComputedStyle(document.documentElement).getPropertyValue('--secondary-color').trim() || '#94a3b8';

    weeklyChart = new Chart(weeklyCanvas.value, {
        type: 'bar',
        data: {
            labels: data.map((d) => d.day),
            datasets: [
                {
                    label: 'Vehicles',
                    data: data.map((d) => (d.isEmpty || d.vehicles === null ? null : Math.round(d.vehicles))),
                    backgroundColor: data.map((d) => {
                        if (d.isEmpty || d.vehicles === null) return 'transparent';
                        return d.isPast ? pastDataColor : forecastColor;
                    }),
                    borderRadius: 4
                }
            ]
        },
        options: {
            maintainAspectRatio: false,
            responsive: true,
            plugins: { 
                legend: { 
                    display: true,
                    position: 'top',
                    labels: {
                        generateLabels: function(chart) {
                            return [
                                {
                                    text: 'Past Data',
                                    fillStyle: pastDataColor,
                                    strokeStyle: pastDataColor,
                                    lineWidth: 0
                                },
                                {
                                    text: 'Forecast',
                                    fillStyle: forecastColor,
                                    strokeStyle: forecastColor,
                                    lineWidth: 0
                                }
                            ];
                        }
                    }
                }, 
                zoom: zoomOptions 
            },
            scales: {
                y: { beginAtZero: true, grid: { color: 'rgba(0,0,0,0.05)' } },
                x: { grid: { display: false } }
            }
        }
    });
}

function renderDailyChart() {
    if (dailyChart) dailyChart.destroy();
    if (!dailyCanvas.value || !dailyData.value || dailyData.value.length === 0) {
        console.warn('Daily chart: Missing canvas or data');
        return;
    }

    const data = dailyData.value;
    console.log('Daily chart data:', data);
    
    // Past Data: màu xanh (#22c55e - green-500)
    const pastDataColor = '#22c55e';
    // Forecast: màu xám (#94a3b8 - secondary)
    const forecastColor = getComputedStyle(document.documentElement).getPropertyValue('--secondary-color').trim() || '#94a3b8';

    // Tách dữ liệu past và forecast - cho phép giá trị 0
    const pastData = data.map((d) => {
        if (d.isPast) {
            // Past data: chỉ lấy nếu có giá trị thực tế
            if (d.vehicles !== null && d.vehicles !== undefined && !d.isEmpty) {
                return d.vehicles;
            }
        }
        return null;
    });
    
    const forecastData = data.map((d) => {
        if (!d.isPast) {
            // Forecast data: luôn có giá trị (có thể là 0)
            if (d.vehicles !== null && d.vehicles !== undefined) {
                return d.vehicles;
            }
            // Nếu không có giá trị, sử dụng giá trị mặc định dựa trên giờ
            const hour = d.hour || 0;
            if (hour >= 7 && hour <= 9 || hour >= 17 && hour <= 19) {
                return 12; // Giờ cao điểm
            }
            return 8; // Giờ bình thường
        }
        return null;
    });
    
    // Kiểm tra xem có dữ liệu để hiển thị không
    const hasPastData = pastData.some(v => v !== null);
    const hasForecastData = forecastData.some(v => v !== null);
    
    console.log('Daily chart - hasPastData:', hasPastData, 'hasForecastData:', hasForecastData);
    console.log('Daily chart - pastData sample:', pastData.slice(0, 5));
    console.log('Daily chart - forecastData sample:', forecastData.slice(0, 5));
    
    // Luôn hiển thị chart nếu có forecast data (ngay cả khi không có past data)
    if (!hasForecastData && !hasPastData) {
        console.warn('Daily chart: No data to display');
        return;
    }

    dailyChart = new Chart(dailyCanvas.value, {
        type: 'line',
        data: {
            labels: data.map((d) => `${d.hour}h`),
            datasets: [
                {
                    label: 'Past Data',
                    data: pastData,
                    borderColor: pastDataColor,
                    backgroundColor: pastDataColor + '40',
                    tension: 0.4,
                    spanGaps: true,
                    pointRadius: 3,
                    pointHoverRadius: 5,
                    pointBackgroundColor: pastDataColor,
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2
                },
                {
                    label: 'Forecast',
                    data: forecastData,
                    borderColor: forecastColor,
                    backgroundColor: forecastColor + '40',
                    tension: 0.4,
                    spanGaps: true,
                    borderDash: [5, 5],
                    pointRadius: 3,
                    pointHoverRadius: 5,
                    pointBackgroundColor: forecastColor,
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2
                }
            ]
        },
        options: {
            maintainAspectRatio: false,
            responsive: true,
            plugins: { 
                legend: { 
                    display: true,
                    position: 'top'
                }, 
                zoom: zoomOptions 
            },
            scales: {
                y: { beginAtZero: true, grid: { color: 'rgba(0,0,0,0.05)' } },
                x: { grid: { display: false } }
            }
        }
    });
}

const resetZoom = (chartInstance) => {
    if (chartInstance) chartInstance.resetZoom();
};

/* ================= VALIDATION ================= */
const validateInputs = () => {
    if (!selectedRoad.value) {
        toast.add({
            severity: 'warn',
            summary: 'Cảnh báo',
            detail: 'Vui lòng chọn tuyến đường',
            life: 3000
        });
        return false;
    }
    
    if (!selectedDate.value) {
        toast.add({
            severity: 'warn',
            summary: 'Cảnh báo',
            detail: 'Vui lòng chọn ngày forecast',
            life: 3000
        });
        return false;
    }
    
    // Check date không quá 3 ngày trong tương lai
    const maxAllowedDate = new Date();
    maxAllowedDate.setDate(maxAllowedDate.getDate() + 3);
    const selected = typeof selectedDate.value === 'string' 
        ? new Date(selectedDate.value) 
        : selectedDate.value;
    
    if (selected > maxAllowedDate) {
        toast.add({
            severity: 'warn',
            summary: 'Cảnh báo',
            detail: 'Chỉ có thể forecast tối đa 3 ngày trong tương lai',
            life: 3000
        });
        return false;
    }
    
    return true;
};

/* ================= API FUNCTIONS ================= */
const fetchRoadsAndDates = async () => {
    try {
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
        
        const dateStrings = datesRes.data.dates || [];
        
        if (roads.value.length > 0) {
            selectedRoad.value = roads.value[0];
        } else {
            toast.add({
                severity: 'warn',
                summary: 'Cảnh báo',
                detail: 'Không có intersection nào khả dụng',
                life: 5000
            });
            return false;
        }

        if (dateStrings.length > 0) {
            availableDates.value = dateStrings.map((d) => new Date(d)).sort((a, b) => a - b);
            // Mặc định chọn ngày hôm nay (selectedDate đã được khởi tạo là new Date())
            // Không cần thay đổi selectedDate, giữ nguyên ngày hôm nay
        } else {
            // Không có dữ liệu lịch sử, giữ nguyên selectedDate (đã là ngày hôm nay)
            toast.add({
                severity: 'info',
                summary: 'Thông tin',
                detail: 'Sử dụng ngày hiện tại vì không có dữ liệu lịch sử',
                life: 3000
            });
        }
        
        return true;
    } catch (error) {
        console.error('Error fetching roads and dates:', error);
        toast.add({
            severity: 'error',
            summary: 'Lỗi',
            detail: 'Không thể tải danh sách tuyến đường và ngày. Vui lòng thử lại.',
            life: 5000
        });
        return false;
    }
};

/* ================= LIFECYCLE & WATCHERS ================= */
onMounted(async () => {
    isLoading.value = true;
    errorMessage.value = null;
    
    try {
        const success = await fetchRoadsAndDates();
        if (success) {
            await loadForecastData();
        }
    } catch (error) {
        console.error('Error initializing forecast:', error);
        errorMessage.value = 'Không thể khởi tạo dữ liệu forecast. Vui lòng làm mới trang.';
        toast.add({
            severity: 'error',
            summary: 'Lỗi',
            detail: errorMessage.value,
            life: 5000
        });
    } finally {
        isLoading.value = false;
    }
});

async function loadForecastData() {
    if (!validateInputs()) {
        return;
    }
    
    isLoadingData.value = true;
    errorMessage.value = null;
    
    try {
        const dateStr = typeof selectedDate.value === 'string' 
            ? selectedDate.value 
            : selectedDate.value.toISOString().split('T')[0];
        
        await loadTimelineData(dateStr);
        
        toast.add({
            severity: 'success',
            summary: 'Thành công',
            detail: 'Dữ liệu forecast đã được tải thành công',
            life: 2000
        });
    } catch (error) {
        console.error('Error loading forecast data:', error);
        errorMessage.value = 'Không thể tải dữ liệu forecast. Vui lòng thử lại.';
        toast.add({
            severity: 'error',
            summary: 'Lỗi',
            detail: errorMessage.value,
            life: 5000
        });
        dailyData.value = [];
        weeklyData.value = [];
    } finally {
        isLoadingData.value = false;
    }
}

async function loadTimelineData(dateStr) {
    try {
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
        
        dailyData.value = daily;
        weeklyData.value = weekly;
        
        // Render charts sau khi data đã load
        await new Promise(resolve => setTimeout(resolve, 200));
        renderWeeklyChart();
        renderDailyChart();
    } catch (error) {
        console.error('Error loading timeline data:', error);
        const errorMsg = error.response?.data?.detail || error.message || 'Lỗi không xác định';
        throw new Error(`Không thể tải timeline: ${errorMsg}`);
    }
}

watch([selectedRoad, selectedDate], async () => {
    if (selectedRoad.value && selectedDate.value && !isLoading.value) {
        await loadForecastData();
    }
});
</script>

<template>
    <div class="grid grid-cols-12 gap-4 mt-6">
        <!-- Error Message -->
        <div v-if="errorMessage" class="col-span-12">
            <Message severity="error" :closable="true" @close="errorMessage = null">
                {{ errorMessage }}
            </Message>
        </div>

        <!-- Loading Overlay -->
        <div v-if="isLoading" class="col-span-12">
            <div class="card">
                <div class="flex flex-col items-center justify-center p-8">
                    <ProgressSpinner />
                    <p class="mt-4 text-muted-color">Đang tải dữ liệu...</p>
                </div>
            </div>
        </div>

        <!-- Main Content -->
        <template v-else>
            <!-- Analysis Settings -->
            <div class="col-span-12 lg:col-span-6">
                <div class="card mb-0 h-full border-t-4 border-primary">
                    <div class="flex justify-between mb-4">
                        <div class="w-full mr-3">
                            <span class="block text-muted-color font-bold mb-4">Analysis Settings</span>

                            <div class="grid grid-cols-2 gap-4">
                                <div class="col-span-1">
                                    <label class="block font-medium text-muted-color mb-2">Intersection:</label>
                                    <Select 
                                        v-model="selectedRoad" 
                                        :options="roads" 
                                        :placeholder="selectedRoad ? '' : 'Choose...'" 
                                        :disabled="isLoadingData"
                                        class="w-full"
                                    >
                                        <template #value="slotProps">
                                            <div v-if="slotProps.value" class="flex items-center text">
                                                <span class="truncate">{{ slotProps.value.replace(/_/g, ' ') }}</span>
                                            </div>
                                            <span v-else class="text">{{ slotProps.placeholder }}</span>
                                        </template>
                                        <template #option="slotProps">
                                            <div class="flex items-center text">
                                                <i class="pi pi-map-marker mr-2 text-primary text"></i>
                                                <span>{{ slotProps.option.replace(/_/g, ' ') }}</span>
                                            </div>
                                        </template>
                                    </Select>
                                </div>

                                <div class="col-span-1">
                                    <label class="block font-medium text-muted-color mb-2 text">Forecast Date:</label>
                                    <DatePicker 
                                        v-model="selectedDate" 
                                        :maxDate="maxDate" 
                                        dateFormat="yy-mm-dd" 
                                        showIcon 
                                        fluid 
                                        :disabled="isLoadingData"
                                        class="w-full" 
                                        inputClass="text py-[0.54rem] w-full" 
                                    />
                                </div>
                            </div>
                        </div>

                        <div class="flex items-center justify-center bg-primary-100 dark:bg-blue-400/10 rounded-border shrink-0 mt-1" style="width: 2.5rem; height: 2.5rem">
                            <i class="pi pi-sliders-h text-primary text-xl!"></i>
                        </div>
                    </div>
                    <div class="mt-2">
                        <span class="text-primary font-bold">Active </span>
                        <span class="text-muted-color">monitoring selected route</span>
                    </div>
                </div>
            </div>

            <!-- Forecast Highlight -->
            <div class="col-span-12 lg:col-span-6">
                <div class="card mb-0 h-full border-t-4 border-yellow-500">
                    <div class="flex justify-between mb-4">
                        <div>
                            <span class="block text-muted-color font-bold mb-4">Forecast Highlight</span>
                            <div class="text-black dark:text-surface-0 font-bold text-2xl mb-1">{{ dayLabel }}</div>

                            <div v-if="mostCongestedHour.vehicles > 0" class="mt-2">
                                <span class="text-primary font-bold text-3xl">{{ mostCongestedHour.hour }}h</span>
                                <span class="mx-2 text-muted-color text-xl">-</span>
                                <span class="text-primary font-bold text-3xl">{{ formatNumber(mostCongestedHour.vehicles) }}</span>
                                <span class="text-muted-color font-bold text-lg ml-1">Vehicles</span>
                            </div>
                            <div v-else class="py-3 text-muted-color italic">No prediction available</div>
                        </div>
                        <div v-if="mostCongestedHour.vehicles > 0" class="flex items-center justify-center bg-yellow-100 dark:bg-red-400/10 rounded-border shrink-0" style="width: 2.5rem; height: 2.5rem">
                            <i class="pi pi-exclamation-triangle text-yellow-500 text-xl!"></i>
                        </div>
                        <div v-else class="flex items-center justify-center bg-purple-100 dark:bg-purple-400/10 rounded-border shrink-0" style="width: 2.5rem; height: 2.5rem">
                            <i class="pi pi-info-circle text-purple-500 text-xl!"></i>
                        </div>
                    </div>
                    <span :class="mostCongestedHour.vehicles > 1000 ? 'text-red-500' : 'text-primary'" class="font-bold">Advice: </span>
                    <span class="text-muted-color">{{ mostCongestedHour.vehicles > 1000 ? 'Heavy congestion expected' : 'Normal flow predicted' }}</span>
                </div>
            </div>

            <!-- Statistics Cards -->
            <div v-if="hasData" class="col-span-12 grid grid-cols-1 md:grid-cols-4 gap-4 mt-2">
                <div class="card">
                    <div class="flex justify-between items-center mb-2">
                        <span class="text-sm text-muted-color font-medium">Peak Hour</span>
                        <i class="pi pi-clock text-primary"></i>
                    </div>
                    <div class="text-2xl font-bold">{{ mostCongestedHour.hour }}h</div>
                    <div class="text-sm text-muted-color mt-1">{{ formatNumber(mostCongestedHour.vehicles) }} vehicles</div>
                </div>

                <div class="card">
                    <div class="flex justify-between items-center mb-2">
                        <span class="text-sm text-muted-color font-medium">Average</span>
                        <i class="pi pi-chart-line text-green-500"></i>
                    </div>
                    <div class="text-2xl font-bold">{{ formatNumber(averageVehicles) }}</div>
                    <div class="text-sm text-muted-color mt-1">vehicles/hour</div>
                </div>

                <div class="card">
                    <div class="flex justify-between items-center mb-2">
                        <span class="text-sm text-muted-color font-medium">Range</span>
                        <i class="pi pi-arrows-h text-orange-500"></i>
                    </div>
                    <div class="text-2xl font-bold">{{ formatNumber(minVehicles) }} - {{ formatNumber(maxVehicles) }}</div>
                    <div class="text-sm text-muted-color mt-1">vehicles</div>
                </div>

                <div class="card">
                    <div class="flex justify-between items-center mb-2">
                        <span class="text-sm text-muted-color font-medium">Data Quality</span>
                        <i class="pi pi-check-circle text-blue-500"></i>
                    </div>
                    <div class="text-2xl font-bold">{{ dataQuality }}%</div>
                    <div class="text-sm text-muted-color mt-1">completeness</div>
                </div>
            </div>

            <!-- Charts -->
            <div class="col-span-12 lg:col-span-6 mt-2">
                <div class="card mb-0 border-t-4 border-green-500 relative">
                    <div class="flex items-center mb-4">
                        <span class="block text-muted-color font-bold">Weekly Trend</span>
                        <Button 
                            v-if="weeklyData.length > 0" 
                            icon="pi pi-search-minus" 
                            label="Reset Zoom" 
                            class="p-button-outlined p-button-sm ml-auto" 
                            @click="resetZoom(weeklyChart)" 
                        />
                    </div>
                    <div v-if="isLoadingData" class="loading-overlay">
                        <ProgressSpinner />
                    </div>
                    <div v-else-if="weeklyData.length === 0" class="empty-state">
                        <i class="pi pi-chart-bar text-4xl text-muted-color mb-3"></i>
                        <p class="text-muted-color">Không có dữ liệu weekly trend</p>
                    </div>
                    <div v-else style="height: 350px; position: relative;">
                        <canvas ref="weeklyCanvas"></canvas>
                    </div>
                    <div v-if="weeklyData.length > 0" class="flex justify-center gap-6 mt-4">
                        <div class="flex items-center gap-2">
                            <div class="w-3 h-3 rounded-sm" style="background-color: #22c55e"></div>
                            <span class="text-sm font-medium text-color">Past Data</span>
                        </div>
                        <div class="flex items-center gap-2">
                            <div class="w-3 h-3 rounded-sm" style="background-color: var(--secondary-color, #94a3b8)"></div>
                            <span class="text-sm font-medium text-color">Forecast</span>
                        </div>
                    </div>
                </div>
            </div>

            <div class="col-span-12 lg:col-span-6 mt-2">
                <div class="card mb-0 h-full border-t-4 border-purple-500 relative">
                    <div class="flex items-center mb-4">
                        <span class="block text-muted-color font-bold">Daily Forecast (0h – 23h)</span>
                        <Button 
                            v-if="dailyData.length > 0" 
                            icon="pi pi-search-minus" 
                            label="Reset Zoom" 
                            class="p-button-outlined p-button-sm ml-auto" 
                            @click="resetZoom(dailyChart)" 
                        />
                    </div>
                    <div v-if="isLoadingData" class="loading-overlay">
                        <ProgressSpinner />
                    </div>
                    <div v-else-if="dailyData.length === 0" class="empty-state">
                        <i class="pi pi-chart-line text-4xl text-muted-color mb-3"></i>
                        <p class="text-muted-color">Không có dữ liệu daily forecast</p>
                    </div>
                    <div v-else class="h-[350px] relative">
                        <canvas ref="dailyCanvas"></canvas>
                    </div>
                    <div v-if="dailyData.length > 0" class="flex flex-col items-center gap-2 mt-4">
                        <div class="flex justify-center gap-6">
                            <div class="flex items-center gap-2">
                                <div class="w-3 h-3 rounded-sm" style="background-color: #22c55e"></div>
                                <span class="text-sm font-medium text-color">Past Data</span>
                            </div>
                            <div class="flex items-center gap-2">
                                <div class="w-3 h-3 rounded-sm border-dashed" style="border: 2px dashed var(--secondary-color, #94a3b8); background-color: transparent"></div>
                                <span class="text-sm font-medium text-color">Forecast</span>
                            </div>
                        </div>
                        <span class="text-xs italic text-surface-500"> * Scroll to zoom in/out • Drag to pan </span>
                    </div>
                </div>
            </div>
        </template>
    </div>
</template>

<style scoped>
.loading-overlay {
    position: absolute;
    inset: 0;
    display: flex;
    justify-content: center;
    align-items: center;
    background: rgba(255, 255, 255, 0.9);
    z-index: 10;
    border-radius: 8px;
}

.empty-state {
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    height: 350px;
    text-align: center;
}

.forecast-select {
    appearance: none;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath fill='%23666' d='M6 9L1 4h10z'/%3E%3C/svg%3E");
    background-repeat: no-repeat;
    background-position: right 0.75rem center;
    cursor: pointer;
    transition: all 0.2s;
}

.forecast-select:hover {
    border-color: var(--primary-color);
}

.forecast-select:focus {
    box-shadow: 0 0 0 0.2rem rgba(var(--primary-color-rgb), 0.1);
}
</style> -->
