<script setup>
import { API_BASE_URL } from '@/constants';
import axios from 'axios';
import { onMounted, ref } from 'vue';

const trafficData = ref([]);
const isLoading = ref(false);

const formatRoadName = (id) => {
    return id
        .replace(/_/g, ' ')
        .toLowerCase()
        .split(' ')
        .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
        .join(' ');
};

const getStatusSeverity = (status) => {
    const map = {
        JAM: 'danger',
        CROWDED: 'warn',
        CLEAR: 'success'
    };
    return map[status?.toUpperCase()] || 'info';
};

const fetchTrafficTable = async () => {
    isLoading.value = true;
    try {
        const res = await axios.get(`${API_BASE_URL}/api/histogram`);
        const allData = res.data.data || [];

        if (allData.length > 0) {
            const latestMap = new Map();
            allData.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));

            allData.forEach((item) => {
                if (!latestMap.has(item.intersection_id)) {
                    latestMap.set(item.intersection_id, item);
                }
            });
            trafficData.value = Array.from(latestMap.values());
        }
    } catch (error) {
        console.error('Error fetching table data:', error);
    } finally {
        isLoading.value = false;
    }
};

onMounted(() => {
    fetchTrafficTable();
});
</script>

<template>
    <div class="card">
        <div class="flex justify-between items-center mb-4">
            <div class="font-semibold text-xl">Information Table</div>
            <Button 
                icon="pi pi-refresh" 
                label="Refresh" 
                class="p-button-outlined p-button-sm" 
                :loading="isLoading"
                @click="fetchTrafficTable" 
            />
        </div>

        <DataTable :value="trafficData" :rows="9" :paginator="true">
            <Column header="Camera" style="width: 30%">
                <template #body="slotProps">
                    <div class="flex items-center gap-2">
                        <i class="pi pi-camera text-primary"></i>
                        <span class="text-normal text-muted-color">CAM-{{ slotProps.data.id }}</span>
                    </div>
                </template>
            </Column>

            <Column header="Road" style="width: 35%">
                <template #body="slotProps">
                    <span class="font-medium text-color-secondary">
                        {{ formatRoadName(slotProps.data.intersection_id) }}
                    </span>
                </template>
            </Column>

            <Column field="vehicle_count" header="Vehicles" :sortable="true" style="width: 25%">
                <template #body="slotProps">
                    <div class="flex items-center gap-2">
                        <span class="font-medium">{{ slotProps.data.vehicle_count }}</span>
                    </div>
                </template>
            </Column>

            <Column header="Status" style="width: 25%">
                <template #body="slotProps">
                    <Tag :value="slotProps.data.congestion_status.toUpperCase()" :severity="getStatusSeverity(slotProps.data.congestion_status)" />
                </template>
            </Column>
        </DataTable>
    </div>
</template>
