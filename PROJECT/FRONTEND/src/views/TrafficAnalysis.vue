<script setup>
import TrafficLineChart from '@/components/TrafficLineChart.vue';
import { API_BASE_URL } from '@/constants';
import { computed, onMounted, ref, watch } from 'vue';

const selectedDate = ref(new Date());
const maxDate = ref(new Date());
const activeTab = ref('0'); // 0: Daily, 1: Weekly, 2: Monthly
const intersections = ref([]);
const compareIntersection = ref(null);
const selectedIntersection = ref(null);
const isLoading = ref(true);

const availableCompareIntersections = computed(() => {
    if (!selectedIntersection.value) return intersections.value;
    return intersections.value.filter((item) => item.id !== selectedIntersection.value);
});

const selectedName = computed(() => {
    return intersections.value.find((i) => i.id === selectedIntersection.value)?.name || 'Intersection';
});

const compareName = computed(() => {
    return intersections.value.find((i) => i.id === compareIntersection.value)?.name || 'Compare Intersection';
});

watch(activeTab, (newTab) => {
    if (newTab === '1') {
        const d = new Date(selectedDate.value);
        const day = d.getDay();
        const diff = d.getDate() - day + (day === 0 ? -6 : 1);
        selectedDate.value = new Date(d.setDate(diff));
    }
});

watch(selectedIntersection, (newVal) => {
    if (newVal === compareIntersection.value) {
        compareIntersection.value = null;
    }
});

const formatName = (id) => {
    if (!id) return '';
    return id
        .split('_')
        .map((word) => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
        .join(' ');
};

const fetchIntersections = async () => {
    try {
        isLoading.value = true;
        const response = await fetch(`${API_BASE_URL}/api/intersections`);
        const result = await response.json();
        if (result.status === 'success') {
            intersections.value = result.data.map((id) => ({ id, name: formatName(id) }));
            if (intersections.value.length > 0) selectedIntersection.value = intersections.value[0].id;
        }
    } catch (error) {
        console.error('Error fetching intersections:', error);
    } finally {
        isLoading.value = false;
    }
};

const formattedDailyDate = computed(() => {
    const d = selectedDate.value;
    return d ? `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}` : null;
});

const weekStart = computed(() => {
    const d = new Date(selectedDate.value);
    const day = d.getDay();
    const diff = d.getDate() - day + (day === 0 ? -6 : 1);
    const monday = new Date(d.setDate(diff));
    return `${monday.getFullYear()}-${String(monday.getMonth() + 1).padStart(2, '0')}-${String(monday.getDate()).padStart(2, '0')}`;
});

const monthData = computed(() => ({
    year: selectedDate.value.getFullYear(),
    month: selectedDate.value.getMonth() + 1
}));

onMounted(fetchIntersections);

const isDataDelayed = computed(() => {
    const today = new Date();
    return selectedDate.value && selectedDate.value.toDateString() === today.toDateString();
});
</script>

<template>
    <Fluid class="grid grid-cols-12 gap-8">
        <div class="col-span-12">
            <div class="card">
                <div class="flex flex-col md:flex-row md:items-start justify-between mb-6">
                    <div>
                        <div class="text-3xl font-semibold text-900 mb-2">Traffic Analysis</div>
                        <p class="mt-0 mb-0 text-muted-color text-lg">Visualize data in real time</p>
                    </div>

                    <div class="mt-4 md:mt-0">
                        <Tabs v-model:value="activeTab">
                            <TabList>
                                <Tab value="0"><i class="pi pi-calendar mr-2"></i><span>Daily</span></Tab>
                                <Tab value="1"><i class="pi pi-calendar-plus mr-2"></i><span>Weekly</span></Tab>
                                <Tab value="2"><i class="pi pi-chart-line mr-2"></i><span>Monthly</span></Tab>
                            </TabList>
                        </Tabs>
                    </div>
                </div>

                <div class="grid grid-cols-12 gap-4 mb-6">
                    <div class="col-span-12 md:col-span-6 lg:col-span-4">
                        <label class="block font-medium text-muted-color mb-2 text">Intersection:</label>
                        <Select v-model="selectedIntersection" :options="intersections" optionLabel="name" optionValue="id" :loading="isLoading" placeholder="Choose an intersection" class="w-full">
                            <template #option="slotProps">
                                <div class="flex items-center">
                                    <i class="pi pi-map-marker mr-2 text-primary"></i>
                                    <span>{{ slotProps.option.name }}</span>
                                </div>
                            </template>
                        </Select>
                    </div>

                    <div class="col-span-12 md:col-span-6 lg:col-span-4">
                        <label class="block font-medium text-muted-color mb-2 text">Time:</label>

                        <DatePicker v-if="activeTab === '0'" v-model="selectedDate" showIcon dateFormat="dd/mm/yy" class="w-full" />

                        <DatePicker v-else-if="activeTab === '1'" v-model="selectedDate" showIcon dateFormat="dd/mm/yy" placeholder="Choose a day in week" class="w-full" />

                        <DatePicker v-else-if="activeTab === '2'" v-model="selectedDate" view="month" showIcon iconDisplay="input" dateFormat="mm/yy" placeholder="Choose month" class="w-full" fluid />
                    </div>

                    <div class="col-span-12 md:col-span-6 lg:col-span-4">
                        <label class="block font-medium text-muted-color mb-2 text">Compare Intersection:</label>
                        <Select v-model="compareIntersection" :options="availableCompareIntersections" optionLabel="name" optionValue="id" :loading="isLoading" placeholder="Choose a intersection to compare" class="w-full" showClear>
                            <template #option="slotProps">
                                <div class="flex items-center">
                                    <i class="pi pi-map-marker mr-2 text-orange-500"></i>
                                    <span>{{ slotProps.option.name }}</span>
                                </div>
                            </template>
                        </Select>
                    </div>
                </div>

                <div class="mt-4 border border-surface-200 border-round">
                    <div v-if="selectedIntersection" class="tab-content-wrapper">
                        <div v-if="activeTab === '0'" class="animate-fadein">
                            <TrafficLineChart view-mode="daily" :intersection-id="selectedIntersection" :intersection-name="selectedName" :compare-id="compareIntersection" :compare-name="compareName" :date="formattedDailyDate" />
                        </div>
                        <div v-else-if="activeTab === '1'" class="animate-fadein">
                            <TrafficLineChart view-mode="weekly" :intersection-id="selectedIntersection" :intersection-name="selectedName" :compare-id="compareIntersection" :compare-name="compareName" :week-start="weekStart" />
                        </div>
                        <div v-else-if="activeTab === '2'" class="animate-fadein">
                            <TrafficLineChart
                                view-mode="monthly"
                                :intersection-id="selectedIntersection"
                                :intersection-name="selectedName"
                                :compare-id="compareIntersection"
                                :compare-name="compareName"
                                :year="monthData.year"
                                :month="monthData.month"
                            />
                        </div>
                    </div>
                    <div v-else class="flex flex-column align-items-center justify-content-center py-8 text-400">
                        <i class="pi pi-spin pi-spinner text-3xl mb-3"></i>
                        <p>Loading ...</p>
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
</style>
