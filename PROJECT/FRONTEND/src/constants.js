// API Base URL từ environment variable
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '';

// Google Maps API Key từ environment variable
export const GOOGLE_MAPS_API_KEY = import.meta.env.VITE_GOOGLE_MAPS_API_KEY || '';

export const TRAFFIC_CONFIG = {
    THRESHOLD: {
        LOW: parseInt(import.meta.env.VITE_TRAFFIC_THRESHOLD_LOW),
        HIGH: parseInt(import.meta.env.VITE_TRAFFIC_THRESHOLD_HIGH),
    },
    STATUS: {
        CLEAR: { label: 'Clear', colorVar: '--p-green-500' },
        CROWDED: { label: 'Crowded', colorVar: '--p-yellow-500' },
        JAM: { label: 'Jam', colorVar: '--p-red-500' }
    }
};
