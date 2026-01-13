<script setup>
import { ref } from 'vue';
import AppMenuItem from './AppMenuItem.vue';

const model = ref([
    {
        label: 'Management',
        items: [
            {
                label: 'Dashboard',
                icon: 'pi pi-fw pi-home',
                to: '/'
            },
            {
                label: 'Live Cameras',
                icon: 'pi pi-camera',
                to: '/cameras'
            },
            {
                label: 'Live Map',
                icon: 'pi pi-map',
                to: '/live-map'
            },
            {
                label: 'Traffic Analysis',
                icon: 'pi pi-chart-line',
                to: '/traffic-analysis'
            },
            {
                label: 'Trend Analysis',
                icon: 'pi pi-chart-bar',
                to: '/trend-analysis'
            },
            {
                label: 'Forecast',
                icon: 'pi pi-chart-line',
                to: '/forecast'
            }
        ]
    }
]);
</script>

<template>
    <ul class="layout-menu">
        <template v-for="(item, i) in model">
            <app-menu-item v-if="!item.separator" :key="`menu-item-${i}`" :item="item" :index="i"></app-menu-item>
            <li v-if="item.separator" :key="`separator-${i}`" class="menu-separator"></li>
        </template>
    </ul>
</template>

<style lang="scss" scoped></style>
