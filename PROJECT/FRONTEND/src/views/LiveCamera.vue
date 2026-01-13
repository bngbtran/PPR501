<script setup>
import CorrelationMatrix from '@/components/CorrelationMatrix.vue';
import { API_BASE_URL } from '@/constants';
import axios from 'axios';
import { computed, onMounted, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';

const route = useRoute();
const router = useRouter();

const cameraId = computed(() => route.params.cameraId);
const cameraInfo = ref(null);
const streamUrl = ref('');
const isLoading = ref(true);
const streamStats = ref({
    intersection_id: 'Loading...',
    vehicle_count: 0,
    congestion_status: 'Unknown',
    density_value: 0,
    last_update: '--:--'
});
const isStatsLoading = ref(false);

const fetchCameraInfo = async () => {
    try {
        const response = await axios.get(`${API_BASE_URL}/api/cameras`);
        if (response.data.status === 'success') {
            const camera = response.data.data.find(c => c.id === cameraId.value);
            if (camera) {
                cameraInfo.value = camera;
            } else {
                console.error('Camera not found');
                router.push('/cameras');
            }
        }
    } catch (error) {
        console.error('Failed to fetch camera info:', error);
    }
};

const fetchStreamStats = async () => {
    if (!cameraId.value) return;
    
    isStatsLoading.value = true;
    try {
        // Sử dụng API mới: lấy stats từ YOLO worker cache
        const response = await axios.get(`${API_BASE_URL}/api/live-stats/${cameraId.value}`);
        
        if (response.data.status === 'success' && response.data.data) {
            const stats = response.data.data;
            
            streamStats.value = {
                intersection_id: stats.intersection_id.replace('DANANG_', '').replace(/_/g, ' '),
                vehicle_count: stats.vehicle_count || 0,
                congestion_status: stats.congestion_status || 'Unknown',
                density_value: stats.density || 0,
                last_update: new Date(stats.timestamp).toLocaleTimeString('vi-VN')
            };
        }
    } catch (error) {
        console.error('Failed to fetch stream stats:', error);
        // Keep old values if fetch fails
    } finally {
        isStatsLoading.value = false;
    }
};

const getStatusColor = (status) => {
    const statusLower = status.toLowerCase();
    if (statusLower === 'clear') return 'bg-green-500';
    if (statusLower === 'crowded') return 'bg-yellow-500';
    if (statusLower === 'jam') return 'bg-red-500';
    return 'bg-gray-500';
};

const goBack = () => {
    router.push('/cameras');
};

let statsInterval = null;

onMounted(async () => {
    if (!cameraId.value) {
        router.push('/cameras');
        return;
    }
    
    // Fetch camera info
    await fetchCameraInfo();
    
    // Set video feed URL for this specific camera with cache-bypass
    streamUrl.value = `${API_BASE_URL}/video_feed/${cameraId.value}?t=${Date.now()}`;
    isLoading.value = false;
    
    // Fetch stats initially
    fetchStreamStats();
    
    // Auto-refresh stats every 2 seconds
    statsInterval = setInterval(() => {
        fetchStreamStats();
    }, 2000);
});

// Cleanup interval on unmount
import { onUnmounted } from 'vue';
onUnmounted(() => {
    if (statsInterval) {
        clearInterval(statsInterval);
    }
});
</script>

<template>
    <div class="grid grid-cols-12 gap-6">
        <!-- Back Button -->
        <div class="col-span-12">
            <button 
                @click="goBack"
                class="px-4 py-2 bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 rounded-lg transition-colors flex items-center gap-2"
            >
                <i class="pi pi-arrow-left"></i>
                <span>Back to list</span>
            </button>
        </div>

        <!-- Live Stream Video -->
        <div class="col-span-12 xl:col-span-8">
            <div class="card">
                <div class="font-semibold text-xl mb-4 flex items-center justify-between">
                    <span>
                        <i class="pi pi-video mr-2"></i>
                        {{ cameraInfo?.name || 'Live Detection Stream' }}
                    </span>
                    <span class="flex items-center gap-2">
                        <span class="relative flex h-3 w-3">
                            <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
                            <span class="relative inline-flex rounded-full h-3 w-3 bg-red-500"></span>
                        </span>
                        <span class="text-sm font-normal text-red-500">LIVE</span>
                    </span>
                </div>

                <div class="relative bg-gray-900 rounded-lg overflow-hidden" style="aspect-ratio: 16/9;">
                    <img 
                        v-if="!isLoading"
                        :src="streamUrl" 
                        alt="Live Stream" 
                        class="w-full h-full object-contain"
                        @error="isLoading = true"
                        @load="isLoading = false"
                    />
                    
                    <!-- Loading Overlay -->
                    <div v-if="isLoading" class="absolute inset-0 flex items-center justify-center bg-gray-900">
                        <div class="text-center">
                            <i class="pi pi-spin pi-spinner text-4xl text-white mb-4"></i>
                            <p class="text-white">Loading live stream...</p>
                        </div>
                    </div>

                    <!-- Stream Info Overlay -->
                    <div class="absolute bottom-4 left-4 right-4 bg-black/70 backdrop-blur-sm rounded-lg p-4">
                        <div class="grid grid-cols-4 gap-4 text-white">
                            <div>
                                <div class="text-xs text-gray-400 mb-1">Vehicles Detected</div>
                                <div class="text-2xl font-bold">{{ streamStats.vehicle_count }}</div>
                            </div>
                            <div>
                                <div class="text-xs text-gray-400 mb-1">Status</div>
                                <div class="flex items-center gap-2">
                                    <span :class="[getStatusColor(streamStats.congestion_status), 'w-3 h-3 rounded-full']"></span>
                                    <span class="font-semibold">{{ streamStats.congestion_status }}</span>
                                </div>
                            </div>
                            <div>
                                <div class="text-xs text-gray-400 mb-1">Density</div>
                                <div class="text-lg font-semibold">{{ streamStats.density_value.toFixed(4) }}</div>
                            </div>
                            <div>
                                <div class="text-xs text-gray-400 mb-1">Last Update</div>
                                <div class="text-lg font-semibold">{{ streamStats.last_update }}</div>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="mt-4 p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
                    <div class="flex items-start gap-3">
                        <i class="pi pi-info-circle text-blue-500 text-xl mt-1"></i>
                        <div class="flex-1">
                            <h4 class="font-semibold text-blue-800 dark:text-blue-300 mb-1">About Live Detection</h4>
                            <p class="text-sm text-blue-700 dark:text-blue-400">
                                This stream shows real-time vehicle detection using YOLOv8. Green boxes indicate detected vehicles 
                                with confidence scores. The system analyzes traffic every 5 minutes to determine congestion status.
                            </p>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Stats Panel -->
        <div class="col-span-12 xl:col-span-4">
            <div class="card mb-6">
                <div class="font-semibold text-xl mb-4 flex items-center justify-between">
                    <span>
                        <i class="pi pi-chart-line mr-2"></i>
                        Stream Information
                    </span>
                    <Button 
                        icon="pi pi-refresh" 
                        label="Refresh" 
                        class="p-button-outlined p-button-sm" 
                        :loading="isStatsLoading"
                        @click="fetchStreamStats" 
                    />
                </div>

                <div class="space-y-4">
                    <div class="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
                        <div class="text-sm text-gray-500 dark:text-gray-400 mb-2">Location</div>
                        <div class="font-semibold text-lg">{{ streamStats.intersection_id }}</div>
                    </div>

                    <div class="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
                        <div class="text-sm text-gray-500 dark:text-gray-400 mb-2">Total Vehicles</div>
                        <div class="font-bold text-3xl text-blue-600">{{ streamStats.vehicle_count }}</div>
                    </div>

                    <div class="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
                        <div class="text-sm text-gray-500 dark:text-gray-400 mb-2">Traffic Status</div>
                        <div class="flex items-center gap-3">
                            <span :class="[getStatusColor(streamStats.congestion_status), 'w-4 h-4 rounded-full']"></span>
                            <span class="font-semibold text-xl">{{ streamStats.congestion_status }}</span>
                        </div>
                    </div>

                    <div class="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
                        <div class="text-sm text-gray-500 dark:text-gray-400 mb-2">Density Value</div>
                        <div class="font-semibold text-lg">{{ streamStats.density_value.toFixed(4) }}</div>
                    </div>
                </div>
            </div>

            <!-- Detection Legend -->
            <div class="card">
                <div class="font-semibold text-xl mb-4">
                    <i class="pi pi-palette mr-2"></i>
                    Detection Legend
                </div>

                <div class="space-y-3">
                    <div class="flex items-center gap-3">
                        <div class="w-12 h-8 border-2 border-green-500 rounded"></div>
                        <div>
                            <div class="font-semibold">Vehicle Detected</div>
                            <div class="text-sm text-gray-500">Green bounding box</div>
                        </div>
                    </div>

                    <div class="flex items-center gap-3">
                        <div class="w-12 h-8 bg-green-500 rounded flex items-center justify-center">
                            <span class="text-xs text-white font-bold">0.95</span>
                        </div>
                        <div>
                            <div class="font-semibold">Confidence Score</div>
                            <div class="text-sm text-gray-500">Detection accuracy</div>
                        </div>
                    </div>

                    <div class="flex items-center gap-3">
                        <div class="w-12 h-8 bg-yellow-400 rounded flex items-center justify-center">
                            <span class="text-xs text-white font-bold">42</span>
                        </div>
                        <div>
                            <div class="font-semibold">Vehicle Count</div>
                            <div class="text-sm text-gray-500">Top-left corner</div>
                        </div>
                    </div>
                </div>

                <div class="mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
                    <h4 class="font-semibold mb-2">Status Colors</h4>
                    <div class="space-y-2">
                        <div class="flex items-center gap-2">
                            <span class="w-3 h-3 bg-green-500 rounded-full"></span>
                            <span class="text-sm">Clear (&lt; 10 vehicles)</span>
                        </div>
                        <div class="flex items-center gap-2">
                            <span class="w-3 h-3 bg-yellow-500 rounded-full"></span>
                            <span class="text-sm">Crowded (10-15 vehicles)</span>
                        </div>
                        <div class="flex items-center gap-2">
                            <span class="w-3 h-3 bg-red-500 rounded-full"></span>
                            <span class="text-sm">Jam (&gt; 15 vehicles)</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Correlation Matrix -->
        <div class="col-span-12">
            <CorrelationMatrix :camera-id="cameraId" />
        </div>
    </div>
</template>

<style scoped>
.card {
    background: var(--surface-card);
    padding: 2rem;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}
</style>

