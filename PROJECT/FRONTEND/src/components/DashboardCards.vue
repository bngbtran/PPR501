<script setup>
defineProps({
    stats: {
        type: Object,
        default: () => ({
            activeCameras: 0,
            jamRoads: 0,
            clearestRoad: 'N/A',
            lastHour: '--:--',
            lastDay: ''
        })
    }
});
</script>

<template>
    <div class="col-span-12 lg:col-span-6 xl:col-span-3">
        <div class="card mb-0">
            <div class="flex justify-between mb-4">
                <div>
                    <span class="block text-muted-color font-bold mb-4">Total Active Cameras</span>
                    <span class="text-black dark:text-surface-0 font-bold text-2xl">{{ stats.activeCameras }}</span> <span class="text-muted-color font-bold text-lg">{{ stats.activeCameras === 1 ? 'Camera' : 'Cameras' }}</span>
                </div>
                <div class="flex items-center justify-center bg-blue-100 dark:bg-blue-400/10 rounded-border" style="width: 2.5rem; height: 2.5rem">
                    <i class="pi pi-video text-blue-500 text-xl!"></i>
                </div>
            </div>
            <span class="text-primary font-bold">Online </span>
            <span class="text-muted-color">system wide</span>
        </div>
    </div>

    <div class="col-span-12 lg:col-span-6 xl:col-span-3">
        <div class="card mb-0">
            <div class="flex justify-between mb-4">
                <div>
                    <span class="block text-muted-color font-bold mb-4">Number of Jam Roads</span>
                    <span class="text-black dark:text-surface-0 font-bold text-2xl">{{ stats.jamRoads }}</span> <span class="text-muted-color font-bold text-lg">{{ stats.jamRoads === 1 ? 'Road' : 'Roads' }}</span>
                </div>
                <div class="flex items-center justify-center bg-red-100 dark:bg-red-400/10 rounded-border" style="width: 2.5rem; height: 2.5rem">
                    <i class="pi pi-exclamation-triangle text-red-500 text-xl!"></i>
                </div>
            </div>
            <span class="text-red-500 font-bold">Critical </span>
            <span class="text-muted-color">requires attention</span>
        </div>
    </div>

    <div class="col-span-12 lg:col-span-6 xl:col-span-3">
        <div class="card mb-0">
            <div class="flex justify-between mb-4">
                <div>
                    <span class="block text-muted-color font-bold mb-4">The Clearest Road</span>
                    <span class="text-black dark:text-surface-0 font-bold text-2xl">{{ stats.clearestRoad }}</span>
                </div>
                <div class="flex items-center justify-center bg-green-100 dark:bg-green-400/10 rounded-border" style="width: 2.5rem; height: 2.5rem">
                    <i class="pi pi-map text-green-500 text-xl!"></i>
                </div>
            </div>
            <span class="text-primary font-bold">Best route </span>
            <span class="text-muted-color">currently</span>
        </div>
    </div>

    <div class="col-span-12 lg:col-span-6 xl:col-span-3">
        <div class="card mb-0">
            <div class="flex justify-between mb-4">
                <div>
                    <span class="block text-muted-color font-bold mb-4">Data Last Updated</span>
                    <span class="text-black dark:text-surface-0 font-bold text-2xl">{{ stats.lastHour }}</span
                    >, <span class="text-muted-color text-lg font-bold">{{ stats.lastDay }}</span>
                </div>
                <div class="flex items-center justify-center bg-purple-100 dark:bg-purple-400/10 rounded-border" style="width: 2.5rem; height: 2.5rem">
                    <i class="pi pi-clock text-purple-500 text-xl!"></i>
                </div>
            </div>
            <span class="text-primary font-bold">Real-time </span>
            <span class="text-muted-color">syncing enabled</span>
        </div>
    </div>
</template>
