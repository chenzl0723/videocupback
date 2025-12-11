export interface VideoAnalysis {
    summary: string;
    highlights: Array<{
        start: string;
        end: string;
        description: string;
    }>;
    sentiment: string;
    viral_factors: string;
    recreation_strategy: string;
}

export interface Video {
    id: string;
    title: string;
    description?: string;
    uploader?: string;
    duration?: number;
    view_count?: number;
    thumbnail?: string;
    original_url: string;
    tags?: string[];
    analysis?: VideoAnalysis;
    is_downloaded?: boolean;
}

export interface DownloadResponse {
    status: string;
    file_path: string;
    info: Video;
}
