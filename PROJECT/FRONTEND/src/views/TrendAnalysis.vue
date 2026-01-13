<script setup>
import TrendAnalysisChart from '@/components/TrendAnalysisChart.vue';
import { API_BASE_URL } from '@/constants';
import { computed, onMounted, ref } from 'vue';

const selectedIntersection = ref(null);
const intersections = ref([]);
const activeTab = ref('0');

const selectedName = computed(() => {
    return intersections.value.find((i) => i.id === selectedIntersection.value)?.name || 'Intersection';
});

const fetchIntersections = async () => {
    try {
        const response = await fetch(`${API_BASE_URL}/api/intersections`);
        const result = await response.json();
        if (result.status === 'success') {
            intersections.value = result.data.map((id) => ({
                id,
                name: id
                    .split('_')
                    .map((word) => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
                    .join(' ')
            }));
            if (intersections.value.length > 0) {
                selectedIntersection.value = intersections.value[0].id;
            }
        }
    } catch (error) {
        console.error('Error fetching intersections:', error);
    }
};

onMounted(fetchIntersections);
</script>

<template>
    <Fluid class="grid grid-cols-12 gap-8">
        <div class="col-span-12">
            <div class="card">
                <div class="flex flex-col md:flex-row md:items-start justify-between mb-6">
                    <div>
                        <div class="text-3xl font-semibold text-900 mb-2">Traffic Trend Analysis</div>
                        <p class="mt-0 mb-0 text-muted-color text-lg">Visualize long-term traffic patterns and historical data</p>
                    </div>

                    <div class="mt-4 md:mt-0">
                        <Tabs v-model:value="activeTab">
                            <TabList>
                                <Tab value="0">
                                    <i class="pi pi-calendar mr-2"></i>
                                    <span>Weekly Trends</span>
                                </Tab>
                                <Tab value="1">
                                    <i class="pi pi-chart-line mr-2"></i>
                                    <span>Monthly Trends</span>
                                </Tab>
                            </TabList>
                        </Tabs>
                    </div>
                </div>

                <div class="grid grid-cols-12 gap-4 mb-6">
                    <div class="col-span-12 md:col-span-6 lg:col-span-4">
                        <label class="block font-medium text-muted-color mb-2">Intersection:</label>
                        <Select v-model="selectedIntersection" :options="intersections" optionLabel="name" optionValue="id" placeholder="Select an intersection" class="w-full">
                            <template #option="slotProps">
                                <div class="flex items-center">
                                    <i class="pi pi-map-marker mr-2 text-primary"></i>
                                    <span>{{ slotProps.option.name }}</span>
                                </div>
                            </template>
                        </Select>
                    </div>
                </div>

                <div class="mt-4 border border-surface-200 border-round overflow-hidden">
                    <div v-if="selectedIntersection" class="tab-content-wrapper p-4">
                        <div v-if="activeTab === '0'" class="animate-fadein">
                            <TrendAnalysisChart :intersection-id="selectedIntersection" :intersection-name="selectedName" analysis-type="weekly" :weeks-back="24" />
                        </div>
                        <div v-else-if="activeTab === '1'" class="animate-fadein">
                            <TrendAnalysisChart :intersection-id="selectedIntersection" :intersection-name="selectedName" analysis-type="monthly" :months-back="24" />
                        </div>
                    </div>
                    <div v-else class="flex flex-col items-center justify-center py-8 text-400">
                        <i class="pi pi-spin pi-spinner text-3xl mb-3"></i>
                        <p>Loading intersections...</p>
                    </div>
                </div>
            </div>
        </div>
    </Fluid>
</template>

<style scoped>
:deep(.p-tablist-content) {
    border-bottom: 2px solid var(--p-surface-200);
}

:deep(.p-tab) {
    padding: 1rem 1.5rem;
    font-weight: 600;
}

:deep(.chart-wrapper) {
    height: 500px !important;
}

.animate-fadein {
    animation: fadeIn 0.4s ease-in-out;
}

@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(5px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.card {
    background: var(--surface-card);
    padding: 2rem;
    border-radius: 10px;
}
</style>
