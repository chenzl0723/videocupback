import axios from 'axios';
import { Video, DownloadResponse } from '@/types/video';

const API_BASE_URL = 'http://localhost:8000/api/videos';

export const api = {
    fetchInfo: async (url: string): Promise<Video> => {
        const response = await axios.post(`${API_BASE_URL}/fetch-info`, { url });
        return response.data;
    },

    downloadVideo: async (url: string): Promise<DownloadResponse> => {
        const response = await axios.post(`${API_BASE_URL}/download`, { url });
        return response.data;
    },

    analyzeVideo: async (url: string): Promise<Video> => {
        const response = await axios.post(`${API_BASE_URL}/analyze`, { url });
        return response.data;
    },

    editVideo: async (url: string, strategy: string, ttsText?: string, autoCaption?: boolean): Promise<DownloadResponse> => {
        const response = await axios.post(`${API_BASE_URL}/edit`, {
            url,
            strategy,
            tts_text: ttsText,
            auto_caption: autoCaption
        });
        return response.data;
    },

    publishVideo: async (url: string, platform: string): Promise<any> => {
        const response = await axios.post(`${API_BASE_URL}/publish`, { url, platform });
        return response.data;
    },

    uploadVideo: async (file: File): Promise<Video> => {
        const formData = new FormData();
        formData.append('file', file);
        const response = await axios.post(`${API_BASE_URL}/upload`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return response.data;
    }
};
