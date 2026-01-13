<script setup>
import TimelineForecast from './TimelineForecast.vue';
</script>

<template>
    <div class="col-span-12 forecast-tabs-container">
        <div class="card">
            <div class="flex flex-col md:flex-row md:items-start justify-between mb-6">
                <div>
                    <div class="text-3xl font-semibold text-900 mb-2">Traffic Forecast</div>
                    <p class="mt-0 mb-0 text-muted-color text-lg">Forecast traffic volume in the next 3 days</p>
                </div>
            </div>
        </div>
    </div>

    <div class="forecast-content">
        <TimelineForecast />
    </div>
</template>

<style scoped>
.forecast-tabs-container {
    height: 100%;
    display: flex;
    flex-direction: column;
}

.forecast-content {
    flex: 1;
    overflow: hidden;
    min-height: 0;
}
</style>
