<script setup>
import { API_BASE_URL } from '@/constants';
import axios from 'axios';
import { computed, onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();
const cameras = ref([]);
const isLoading = ref(true);
const error = ref(null);

// Pagination
const currentPage = ref(1);
const itemsPerPage = 6;

const totalPages = computed(() => Math.ceil(cameras.value.length / itemsPerPage));

const paginatedCameras = computed(() => {
    const start = (currentPage.value - 1) * itemsPerPage;
    const end = start + itemsPerPage;
    return cameras.value.slice(start, end);
});

const goToPage = (page) => {
    if (page >= 1 && page <= totalPages.value) {
        currentPage.value = page;
        // Scroll to top of camera list
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
};

const fetchCameras = async () => {
    try {
        isLoading.value = true;
        error.value = null;
        const response = await axios.get(`${API_BASE_URL}/api/cameras`);
        
        if (response.data.status === 'success') {
            cameras.value = response.data.data;
        } else {
            throw new Error('Failed to fetch cameras');
        }
    } catch (err) {
        console.error('Failed to fetch cameras:', err);
        error.value = 'Unable to load camera list. Please try again later.';
    } finally {
        isLoading.value = false;
    }
};

const viewCamera = (cameraId) => {
    router.push({ name: 'live-camera-detail', params: { cameraId } });
};

const getCameraIcon = (index) => {
    const icons = ['pi-video', 'pi-camera', 'pi-eye'];
    return icons[index % icons.length];
};

onMounted(() => {
    fetchCameras();
});
</script>

<template>
    <div class="grid justify-center">
        <div class="col-12">
            <div class="card">
                <div class="flex items-center justify-between mb-4">
                    <div>
                        <h5 class="text-3xl font-bold mb-2">
                            <i class="pi pi-camera mr-3"></i>
                            Live Camera Monitoring
                        </h5>
                        <p class="text-gray-600 dark:text-gray-400">
                            Select a camera to view live traffic stream
                        </p>
                    </div>
                    <div class="flex items-center gap-2">
                        <span class="relative flex h-3 w-3">
                            <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                            <span class="relative inline-flex rounded-full h-3 w-3 bg-green-500"></span>
                        </span>
                        <span class="text-sm font-semibold text-green-600">{{ cameras.length }} Camera Active</span>
                    </div>
                </div>

                <!-- Loading State -->
                <div v-if="isLoading" class="flex items-center justify-center py-20">
                    <div class="text-center">
                        <i class="pi pi-spin pi-spinner text-4xl text-primary mb-4"></i>
                        <p class="text-gray-600">Loading camera list...</p>
                    </div>
                </div>

                <!-- Error State -->
                <div v-else-if="error" class="p-6 bg-red-50 dark:bg-red-900/20 rounded-lg">
                    <div class="flex items-start gap-3">
                        <i class="pi pi-exclamation-circle text-red-500 text-2xl"></i>
                        <div>
                            <h4 class="font-semibold text-red-800 dark:text-red-300 mb-1">Error</h4>
                            <p class="text-red-700 dark:text-red-400">{{ error }}</p>
                            <button 
                                @click="fetchCameras" 
                                class="mt-3 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition"
                            >
                                <i class="pi pi-refresh mr-2"></i>
                                Retry
                            </button>
                        </div>
                    </div>
                </div>

                <!-- Camera Grid -->
                <div v-else-if="cameras.length > 0">
                    <div class="grid grid-cols-12 gap-6">
                        <div 
                            v-for="(camera, index) in paginatedCameras" 
                            :key="camera.id"
                            class="col-span-12 md:col-span-6 xl:col-span-4"
                        >
                            <div 
                                class="camera-card p-6 rounded-lg border-2 border-gray-200 dark:border-gray-700 hover:border-primary hover:shadow-lg transition-all cursor-pointer bg-white dark:bg-gray-800 h-[320px] flex flex-col"
                                @click="viewCamera(camera.id)"
                            >
                                <div class="flex items-start justify-between mb-3">
                                    <div class="flex items-center gap-3 min-w-0 flex-1">
                                        <div class="camera-icon w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center flex-shrink-0">
                                            <i :class="['pi', getCameraIcon(index), 'text-primary text-lg']"></i>
                                        </div>
                                        <div class="min-w-0 flex-1">
                                            <div class="text-xs text-gray-500 dark:text-gray-400 mb-1">Camera ID</div>
                                            <div class="font-mono text-xs text-gray-700 dark:text-gray-300 truncate">
                                                {{ camera.intersection_id }}
                                            </div>
                                        </div>
                                    </div>
                                    <span 
                                        v-if="camera.enabled"
                                        class="px-2 py-1 rounded-full bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400 text-xs font-semibold flex-shrink-0 ml-2"
                                    >
                                        Active
                                    </span>
                                    <span 
                                        v-else
                                        class="px-2 py-1 rounded-full bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-400 text-xs font-semibold flex-shrink-0 ml-2"
                                    >
                                        Inactive
                                    </span>
                                </div>

                                <h3 class="text-lg font-bold mb-3 text-gray-900 dark:text-white line-clamp-2" :title="camera.name">
                                    {{ camera.name }}
                                </h3>

                                <div class="space-y-2 mb-4 flex-1">
                                    <div class="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400">
                                        <i class="pi pi-clock text-xs"></i>
                                        <span>Updates every {{ camera.interval_minutes }} minutes</span>
                                    </div>
                                    <div class="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400">
                                        <i class="pi pi-chart-line text-xs"></i>
                                        <span>Real-time detection</span>
                                    </div>
                                </div>

                                <button 
                                    class="w-full py-2.5 bg-primary text-white rounded-lg font-semibold hover:bg-primary-600 transition-colors flex items-center justify-center gap-2 mt-auto"
                                    @click.stop="viewCamera(camera.id)"
                                >
                                    <i class="pi pi-play"></i>
                                    View Live
                                </button>
                            </div>
                        </div>
                    </div>

                    <!-- Pagination -->
                    <div v-if="totalPages > 1" class="flex justify-center items-center gap-2 mt-6">
                        <button 
                            @click="goToPage(currentPage - 1)"
                            :disabled="currentPage === 1"
                            class="px-4 py-2 rounded-lg border-2 transition-all disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-100 dark:hover:bg-gray-700"
                            :class="currentPage === 1 ? 'border-gray-300 dark:border-gray-600' : 'border-primary hover:border-primary-600'"
                        >
                            <i class="pi pi-chevron-left"></i>
                        </button>

                        <div class="flex gap-2">
                            <button 
                                v-for="page in totalPages" 
                                :key="page"
                                @click="goToPage(page)"
                                class="px-4 py-2 rounded-lg border-2 transition-all font-semibold min-w-[44px]"
                                :class="page === currentPage 
                                    ? 'bg-primary text-white border-primary' 
                                    : 'border-gray-300 dark:border-gray-600 hover:bg-gray-100 dark:hover:bg-gray-700'"
                            >
                                {{ page }}
                            </button>
                        </div>

                        <button 
                            @click="goToPage(currentPage + 1)"
                            :disabled="currentPage === totalPages"
                            class="px-4 py-2 rounded-lg border-2 transition-all disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-100 dark:hover:bg-gray-700"
                            :class="currentPage === totalPages ? 'border-gray-300 dark:border-gray-600' : 'border-primary hover:border-primary-600'"
                        >
                            <i class="pi pi-chevron-right"></i>
                        </button>
                    </div>

                    <!-- Pagination Info -->
                    <div class="text-center mt-4 text-sm text-gray-600 dark:text-gray-400">
                        Showing {{ ((currentPage - 1) * itemsPerPage) + 1 }} - 
                        {{ Math.min(currentPage * itemsPerPage, cameras.length) }} 
                        of {{ cameras.length }} cameras
                    </div>
                </div>

                <!-- Empty State -->
                <div v-else class="text-center py-20">
                    <i class="pi pi-camera text-6xl text-gray-300 mb-4"></i>
                    <h3 class="text-xl font-semibold text-gray-700 dark:text-gray-300 mb-2">
                        No cameras available
                    </h3>
                    <p class="text-gray-500 dark:text-gray-400">
                        No cameras are currently configured
                    </p>
                </div>
            </div>
        </div>

        <!-- Information Card -->
        <div class="col-12">
            <div class="card">
                <div class="font-semibold text-xl mb-4">
                    <i class="pi pi-info-circle mr-2"></i>
                    System Information
                </div>
                <div class="grid grid-cols-12 gap-4">
                    <div class="col-span-12 md:col-span-4">
                        <div class="p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
                            <div class="text-sm text-blue-600 dark:text-blue-400 mb-1">Total Cameras</div>
                            <div class="text-3xl font-bold text-blue-700 dark:text-blue-300">{{ cameras.length }}</div>
                        </div>
                    </div>
                    <div class="col-span-12 md:col-span-4">
                        <div class="p-4 bg-green-50 dark:bg-green-900/20 rounded-lg">
                            <div class="text-sm text-green-600 dark:text-green-400 mb-1">Active Cameras</div>
                            <div class="text-3xl font-bold text-green-700 dark:text-green-300">
                                {{ cameras.filter(c => c.enabled).length }}
                            </div>
                        </div>
                    </div>
                    <div class="col-span-12 md:col-span-4">
                        <div class="p-4 bg-purple-50 dark:bg-purple-900/20 rounded-lg">
                            <div class="text-sm text-purple-600 dark:text-purple-400 mb-1">AI Detection</div>
                            <div class="text-lg font-bold text-purple-700 dark:text-purple-300">YOLOv8</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<style scoped>
.camera-card {
    transition: all 0.3s ease;
}

.camera-card:hover {
    transform: translateY(-4px);
}

.camera-card:hover .camera-icon {
    transform: scale(1.1);
}

.camera-icon {
    transition: transform 0.3s ease;
}
</style>
