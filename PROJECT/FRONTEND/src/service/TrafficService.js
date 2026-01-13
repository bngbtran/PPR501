/**
 * TrafficService - Service để tương tác với Backend API cho Forecast
 * ===================================================================
 * 
 * Flow:
 * 1. Fetch roads và dates từ API
 * 2. Generate forecast từ API
 * 3. Get daily/weekly timeline từ API
 * 
 * Tất cả logic tính toán được xử lý ở Backend
 */

import { API_BASE_URL } from '@/constants';

export const TrafficService = {
    /**
     * Lấy danh sách tất cả các tuyến đường (intersection_id) từ Backend
     * @returns {Promise<string[]>} Danh sách intersection_id
     */
    async getUniqueRoads() {
        try {
            // Lấy tất cả intersection_id từ API /api/intersections
            const url = `${API_BASE_URL}/api/intersections?filter_test_streams=false&include_names=false`;
            console.log('Fetching roads from:', url);
            const res = await fetch(url);
            
            if (!res.ok) {
                throw new Error(`HTTP error! status: ${res.status}`);
            }
            
            const data = await res.json();
            console.log('Roads response:', data);
            // Response format: { status: "success", count: number, data: string[] }
            return data.data || [];
        } catch (error) {
            console.error('Error fetching roads:', error);
            return [];
        }
    },

    /**
     * Lấy danh sách các ngày có dữ liệu từ Backend
     * @returns {Promise<string[]>} Danh sách ngày (YYYY-MM-DD)
     */
    async getAvailableDates() {
        try {
            const url = `${API_BASE_URL}/api/forecast/dates`;
            console.log('Fetching dates from:', url);
            const res = await fetch(url);
            
            if (!res.ok) {
                throw new Error(`HTTP error! status: ${res.status}`);
            }
            
            const data = await res.json();
            console.log('Dates response:', data);
            return data.dates || [];
        } catch (error) {
            console.error('Error fetching dates:', error);
            return [];
        }
    },

    /**
     * Generate forecast cho 3 ngày tiếp theo từ Backend
     * @param {string} road - Tên tuyến đường
     * @param {string|Date} date - Ngày cơ sở (YYYY-MM-DD hoặc Date object)
     * @returns {Promise<Array>} Danh sách forecast items (72 items = 3 ngày x 24 giờ)
     */
    async generateForecastForNext3Days(road, date) {
        try {
            const dateStr = typeof date === 'string' ? date : date.toISOString().split('T')[0];
            const res = await fetch(
                `${API_BASE_URL}/api/forecast/generate?road=${encodeURIComponent(road)}&base_date=${dateStr}`
            );
            
            if (!res.ok) {
                throw new Error(`API error: ${res.status}`);
            }
            
            const data = await res.json();
            return data.forecasts || [];
        } catch (error) {
            console.error('Error generating forecast:', error);
            return [];
        }
    },

    /**
     * Lấy daily timeline (0h-23h) từ Backend
     * @param {string} road - Tên tuyến đường
     * @param {string|Date} date - Ngày cần tạo timeline
     * @returns {Promise<Array>} Timeline 24 giờ với phân biệt past/future
     */
    async generateDailyTimeline(road, date) {
        try {
            const dateStr = typeof date === 'string' ? date : date.toISOString().split('T')[0];
            const url = `${API_BASE_URL}/api/forecast/daily-timeline?road=${encodeURIComponent(road)}&date=${dateStr}`;
            console.log('Fetching daily timeline from:', url);
            
            const res = await fetch(url);
            
            if (!res.ok) {
                const errorText = await res.text();
                throw new Error(`API error: ${res.status} - ${errorText}`);
            }
            
            const data = await res.json();
            console.log('Daily timeline response:', data);
            return data.timeline || [];
        } catch (error) {
            console.error('Error getting daily timeline:', error);
            return [];
        }
    },

    /**
     * Lấy weekly timeline (7 ngày: -3 đến +3) từ Backend
     * @param {string} road - Tên tuyến đường
     * @param {string|Date} baseDate - Ngày cơ sở
     * @returns {Promise<Array>} Timeline 7 ngày với phân biệt past/future
     */
    async generateWeeklyTimeline(road, baseDate) {
        try {
            const dateStr = typeof baseDate === 'string' ? baseDate : baseDate.toISOString().split('T')[0];
            const url = `${API_BASE_URL}/api/forecast/weekly-timeline?road=${encodeURIComponent(road)}&base_date=${dateStr}`;
            console.log('Fetching weekly timeline from:', url);
            
            const res = await fetch(url);
            
            if (!res.ok) {
                const errorText = await res.text();
                throw new Error(`API error: ${res.status} - ${errorText}`);
            }
            
            const data = await res.json();
            console.log('Weekly timeline response:', data);
            return data.timeline || [];
        } catch (error) {
            console.error('Error getting weekly timeline:', error);
            return [];
        }
    },


};
