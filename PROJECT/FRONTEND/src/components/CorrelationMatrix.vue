<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import { API_BASE_URL } from '@/constants';
import axios from 'axios';

const props = defineProps({
    cameraId: {
        type: String,
        required: true
    }
});

const correlationData = ref(null);
const isLoading = ref(true);
const error = ref(null);
let refreshInterval = null;

const matrix = computed(() => correlationData.value?.correlation_matrix || []);
const features = computed(() => correlationData.value?.features || []);
const topCorrelations = ref([]);

const getCorrelationColor = (value) => {
    if (value === null || value === undefined) return 'bg-gray-200';
    
    const absValue = Math.abs(value);
    if (value > 0.7) return 'bg-red-500 text-white';
    if (value > 0.4) return 'bg-orange-400 text-white';
    if (value > 0) return 'bg-yellow-300';
    if (value > -0.4) return 'bg-blue-300';
    if (value > -0.7) return 'bg-blue-500 text-white';
    return 'bg-blue-700 text-white';
};

const getCorrelationIntensity = (value) => {
    if (value === null || value === undefined) return 0;
    const absValue = Math.abs(value);
    return Math.min(100, absValue * 100);
};

const fetchCorrelation = async () => {
    if (!props.cameraId) return;
    
    try {
        isLoading.value = true;
        error.value = null;
        
        const response = await axios.get(
            `${API_BASE_URL}/api/correlation/${props.cameraId}?hours_back=24`
        );
        
        if (response.data.status === 'success') {
            correlationData.value = response.data.data;
            topCorrelations.value = response.data.top_correlations || [];
        }
    } catch (err) {
        console.error('Failed to fetch correlation data:', err);
        if (err.response) {
            // Server responded with error
            if (err.response.status === 404) {
                error.value = err.response.data.detail || 'Insufficient data to calculate correlation. Please wait for camera to collect more data.';
            } else {
                error.value = `Error ${err.response.status}: ${err.response.data.detail || 'Unable to load data'}`;
            }
        } else {
            error.value = 'Unable to connect to server';
        }
    } finally {
        isLoading.value = false;
    }
};

const getCorrelationLabel = (corr) => {
    if (corr > 0.7) return 'Strong Positive Correlation';
    if (corr > 0.4) return 'Moderate Positive Correlation';
    if (corr > 0) return 'Weak Positive Correlation';
    if (corr > -0.4) return 'Weak Negative Correlation';
    if (corr > -0.7) return 'Moderate Negative Correlation';
    return 'Strong Negative Correlation';
};

watch(() => props.cameraId, () => {
    fetchCorrelation();
});

onMounted(() => {
    fetchCorrelation();
    // Refresh every 5 minutes
    refreshInterval = setInterval(fetchCorrelation, 5 * 60 * 1000);
});

onUnmounted(() => {
    if (refreshInterval) {
        clearInterval(refreshInterval);
    }
});
</script>

<template>
    <div class="card">
        <div class="font-semibold text-xl mb-4 flex items-center justify-between">
            <span>
                <i class="pi pi-chart-bar mr-2"></i>
                Correlation Matrix (Traffic Patterns)
            </span>
            <button 
                @click="fetchCorrelation" 
                class="px-3 py-1 bg-primary text-white rounded-lg text-sm hover:bg-primary-600 transition"
                :disabled="isLoading"
            >
                <i :class="['pi', isLoading ? 'pi-spin pi-spinner' : 'pi-refresh', 'mr-1']"></i>
                Refresh
            </button>
        </div>

        <!-- Loading State -->
        <div v-if="isLoading && !correlationData" class="flex items-center justify-center py-12">
            <div class="text-center">
                <i class="pi pi-spin pi-spinner text-3xl text-primary mb-3"></i>
                <p class="text-gray-600 dark:text-gray-400">Loading data...</p>
            </div>
        </div>

        <!-- Error State -->
        <div v-else-if="error" class="p-4 bg-red-50 dark:bg-red-900/20 rounded-lg">
            <div class="flex items-start gap-3">
                <i class="pi pi-exclamation-circle text-red-500 text-xl"></i>
                <div>
                    <h4 class="font-semibold text-red-800 dark:text-red-300 mb-1">Error</h4>
                    <p class="text-red-700 dark:text-red-400 text-sm">{{ error }}</p>
                </div>
            </div>
        </div>

        <!-- Correlation Matrix -->
        <div v-else-if="correlationData" class="space-y-6">
            <!-- Info -->
            <div class="p-3 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
                <div class="flex items-center gap-2 text-sm text-blue-700 dark:text-blue-300">
                    <i class="pi pi-info-circle"></i>
                    <span>
                        Analyzing {{ correlationData.data_points }} data points from the last {{ correlationData.hours_analyzed }} hours
                    </span>
                </div>
            </div>

            <!-- Matrix Heatmap -->
            <div class="overflow-x-auto">
                <div class="inline-block min-w-full">
                    <table class="w-full border-collapse">
                        <thead>
                            <tr>
                                <th class="p-2 text-xs font-semibold text-left bg-gray-100 dark:bg-gray-800"></th>
                                <th 
                                    v-for="(feature, i) in features" 
                                    :key="`header-${i}`"
                                    class="p-2 text-xs font-semibold text-center bg-gray-100 dark:bg-gray-800 border-l border-gray-300 dark:border-gray-600"
                                >
                                    <div class="transform -rotate-45 origin-left whitespace-nowrap">
                                        {{ feature }}
                                    </div>
                                </th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="(row, i) in matrix" :key="`row-${i}`">
                                <td class="p-2 text-xs font-semibold text-right bg-gray-100 dark:bg-gray-800 border-t border-gray-300 dark:border-gray-600 whitespace-nowrap">
                                    {{ features[i] }}
                                </td>
                                <td 
                                    v-for="(value, j) in row" 
                                    :key="`cell-${i}-${j}`"
                                    class="p-0 border border-gray-300 dark:border-gray-600 relative group"
                                    :title="`${features[i]} vs ${features[j]}: ${value?.toFixed(3) || 'N/A'}`"
                                >
                                    <div 
                                        class="w-full h-12 flex items-center justify-center text-xs font-semibold transition-all hover:scale-105 cursor-pointer"
                                        :class="getCorrelationColor(value)"
                                        :style="{ opacity: i === j ? 0.3 : Math.max(0.4, getCorrelationIntensity(value) / 100) }"
                                    >
                                        {{ value !== null && value !== undefined ? value.toFixed(2) : '-' }}
                                    </div>
                                    <!-- Tooltip -->
                                    <div class="absolute hidden group-hover:block z-10 bg-black text-white text-xs rounded px-2 py-1 -top-10 left-1/2 transform -translate-x-1/2 whitespace-nowrap">
                                        {{ getCorrelationLabel(value) }}
                                    </div>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>

            <!-- Color Legend -->
            <div class="flex items-center justify-center gap-4 text-xs flex-wrap">
                <div class="flex items-center gap-2">
                    <div class="w-6 h-6 bg-blue-700 rounded"></div>
                    <span>-1.0</span>
                </div>
                <div class="flex items-center gap-2">
                    <div class="w-6 h-6 bg-blue-500 rounded"></div>
                    <span>-0.7</span>
                </div>
                <div class="flex items-center gap-2">
                    <div class="w-6 h-6 bg-blue-300 rounded"></div>
                    <span>-0.4</span>
                </div>
                <div class="flex items-center gap-2">
                    <div class="w-6 h-6 bg-yellow-300 rounded"></div>
                    <span>0</span>
                </div>
                <div class="flex items-center gap-2">
                    <div class="w-6 h-6 bg-orange-400 rounded"></div>
                    <span>+0.4</span>
                </div>
                <div class="flex items-center gap-2">
                    <div class="w-6 h-6 bg-red-500 rounded"></div>
                    <span>+0.7</span>
                </div>
            </div>

            <!-- Top Correlations -->
            <div v-if="topCorrelations.length > 0" class="space-y-3">
                <h4 class="font-semibold text-lg">Notable Correlations</h4>
                <div class="space-y-2">
                    <div 
                        v-for="(corr, index) in topCorrelations.slice(0, 5)" 
                        :key="index"
                        class="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg"
                    >
                        <div class="flex items-center justify-between">
                            <div class="flex-1">
                                <div class="font-semibold text-sm">
                                    {{ corr.feature1 }} ↔ {{ corr.feature2 }}
                                </div>
                                <div class="text-xs text-gray-600 dark:text-gray-400 mt-1">
                                    {{ getCorrelationLabel(corr.correlation) }}
                                </div>
                            </div>
                            <div class="text-right">
                                <div 
                                    class="text-lg font-bold"
                                    :class="corr.correlation > 0 ? 'text-red-600' : 'text-blue-600'"
                                >
                                    {{ corr.correlation > 0 ? '+' : '' }}{{ corr.correlation }}
                                </div>
                                <div class="text-xs text-gray-500">
                                    {{ corr.strength }}
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Statistics -->
            <div v-if="correlationData.statistics" class="grid grid-cols-2 gap-4">
                <div class="p-3 bg-purple-50 dark:bg-purple-900/20 rounded-lg">
                    <div class="text-xs text-purple-600 dark:text-purple-400 mb-2">Vehicle Count Stats</div>
                    <div class="space-y-1">
                        <div class="flex justify-between text-sm">
                            <span>Average:</span>
                            <span class="font-semibold">{{ correlationData.statistics.vehicle_count.mean.toFixed(1) }}</span>
                        </div>
                        <div class="flex justify-between text-sm">
                            <span>Min - Max:</span>
                            <span class="font-semibold">
                                {{ correlationData.statistics.vehicle_count.min }} - {{ correlationData.statistics.vehicle_count.max }}
                            </span>
                        </div>
                    </div>
                </div>
                <div class="p-3 bg-green-50 dark:bg-green-900/20 rounded-lg">
                    <div class="text-xs text-green-600 dark:text-green-400 mb-2">Density Value Stats</div>
                    <div class="space-y-1">
                        <div class="flex justify-between text-sm">
                            <span>Average:</span>
                            <span class="font-semibold">{{ correlationData.statistics.density_value.mean.toFixed(4) }}</span>
                        </div>
                        <div class="flex justify-between text-sm">
                            <span>Std Dev:</span>
                            <span class="font-semibold">{{ correlationData.statistics.density_value.std.toFixed(4) }}</span>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Last Update -->
            <div class="text-xs text-gray-500 dark:text-gray-400 text-center">
                Last updated: {{ new Date(correlationData.timestamp).toLocaleString('en-US') }}
                <br>
                Auto-refresh every 5 minutes
            </div>
        </div>
    </div>
</template>

<style scoped>
.card {
    background: var(--surface-card);
    padding: 1.5rem;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

table {
    border-spacing: 0;
}

th {
    height: 80px;
}
</style>
