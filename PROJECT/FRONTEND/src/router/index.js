import AppLayout from '@/layout/AppLayout.vue';
import { createRouter, createWebHistory } from 'vue-router';

const router = createRouter({
    history: createWebHistory(),
    routes: [
        {
            path: '/',
            component: AppLayout,
            children: [
                {
                    path: '/',
                    name: 'dashboard',
                    component: () => import('@/views/Dashboard.vue')
                },
                {
                    path: '/cameras',
                    name: 'cameras',
                    component: () => import('@/views/CameraList.vue'),
                    meta: { title: 'Camera List' }
                },
                {
                    path: '/live-camera/:cameraId',
                    name: 'live-camera-detail',
                    component: () => import('@/views/LiveCamera.vue'),
                    meta: { title: 'Live Camera' }
                },
                {
                    path: '/live-camera',
                    redirect: '/cameras'
                },
                {
                    path: '/live-map',
                    name: 'live-map',
                    component: () => import('@/views/LiveMap.vue')
                },
                {
                    path: '/traffic-analysis',
                    name: 'traffic-analysis',
                    component: () => import('@/views/TrafficAnalysis.vue'),
                    meta: { title: 'Traffic Analysis' }
                },
                {
                    path: '/trend-analysis',
                    name: 'trend-analysis',
                    component: () => import('@/views/TrendAnalysis.vue'),
                    meta: { title: 'Trend Analysis' }
                },
                {
                    path: '/forecast',
                    name: 'forecast',
                    component: () => import('@/views/ForecastTabs.vue'),
                    meta: { title: 'Forecast' }
                }
            ]
        }
    ]
});

export default router;
