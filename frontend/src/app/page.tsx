'use client';

import { useState } from 'react';
import { api } from '@/services/api';
import { Video } from '@/types/video';
import { Loader2, Download, Play, FileText, Sparkles, Upload } from 'lucide-react';

export default function Home() {
  const [url, setUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [video, setVideo] = useState<Video | null>(null);
  const [error, setError] = useState('');
  const [editedVideoUrl, setEditedVideoUrl] = useState('');
  const [autoCaption, setAutoCaption] = useState(false);

  const handleFetch = async () => {
    if (!url) return;
    setLoading(true);
    setError('');
    try {
      const data = await api.fetchInfo(url);
      setVideo(data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to fetch video info');
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = async () => {
    if (!url) return;
    setLoading(true);
    try {
      const data = await api.downloadVideo(url);
      setVideo(data.info);
      alert('Download started/completed!');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to download video');
    } finally {
      setLoading(false);
    }
  };

  const handleAnalyze = async () => {
    if (!url) return;
    setLoading(true);
    try {
      const data = await api.analyzeVideo(url);
      setVideo(data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to analyze video');
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = async (strategy: string, ttsText?: string) => {
    if (!url) return;
    setLoading(true);
    try {
      const data = await api.editVideo(url, strategy, ttsText, autoCaption);
      setEditedVideoUrl(`http://localhost:8000${data.file_path}`);
      alert(`Video edited! Saved to: ${data.file_path}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to edit video');
    } finally {
      setLoading(false);
    }
  };

  const handlePublish = async (platform: string) => {
    if (!url) return;
    setLoading(true);
    try {
      const data = await api.publishVideo(url, platform);
      alert(`Published to ${platform}! ID: ${data.video_id}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to publish video');
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setLoading(true);
    setError('');
    try {
      const data = await api.uploadVideo(file);
      setVideo(data);
      setUrl(data.original_url); // Update URL state for subsequent actions
      alert('Video uploaded successfully!');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to upload video');
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-gray-900 text-white p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-8 flex items-center gap-2">
          <Sparkles className="text-yellow-400" />
          Video Automation Dashboard
        </h1>

        <div className="bg-gray-800 p-6 rounded-xl shadow-lg mb-8">
          <div className="flex gap-4">
            <input
              type="text"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="Enter YouTube URL..."
              className="flex-1 bg-gray-700 border-gray-600 rounded-lg px-4 py-2 focus:ring-2 focus:ring-blue-500 outline-none"
            />
            <button
              onClick={handleFetch}
              disabled={loading || !url}
              className="bg-blue-600 hover:bg-blue-700 px-6 py-2 rounded-lg font-medium disabled:opacity-50 transition-colors"
            >
              {loading ? <Loader2 className="animate-spin" /> : 'Fetch Info'}
            </button>
            <div className="relative">
              <input
                type="file"
                accept="video/*"
                onChange={handleUpload}
                className="hidden"
                id="video-upload"
                disabled={loading}
              />
              <label
                htmlFor="video-upload"
                className={`flex items-center gap-2 px-6 py-2 rounded-lg font-medium cursor-pointer transition-colors ${loading ? 'bg-gray-700 text-gray-500 cursor-not-allowed' : 'bg-gray-600 hover:bg-gray-500'
                  }`}
              >
                <Upload size={20} />
                Upload
              </label>
            </div>
          </div>
          {error && <p className="text-red-400 mt-4 text-sm">{error}</p>}
        </div>

        {video && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {/* Video Info Card */}
            <div className="bg-gray-800 rounded-xl overflow-hidden shadow-lg">
              {video.original_url.startsWith('local://') ? (
                <video
                  src={`http://localhost:8000/downloads/${video.original_url.replace('local://', '')}`}
                  controls
                  className="w-full h-48 object-cover bg-black"
                />
              ) : video.thumbnail ? (
                <img src={video.thumbnail} alt={video.title} className="w-full h-48 object-cover" />
              ) : null}
              <div className="p-6">
                <h2 className="text-xl font-bold mb-2 line-clamp-2">{video.title}</h2>
                <div className="flex items-center gap-4 text-sm text-gray-400 mb-4">
                  <span>{video.uploader}</span>
                  <span>•</span>
                  <span>{video.view_count?.toLocaleString()} views</span>
                </div>

                <div className="flex gap-3">
                  <button
                    onClick={handleDownload}
                    disabled={loading}
                    className="flex-1 bg-green-600 hover:bg-green-700 py-2 rounded-lg flex items-center justify-center gap-2 text-sm font-medium transition-colors"
                  >
                    <Download size={16} /> Download
                  </button>
                  <button
                    onClick={handleAnalyze}
                    disabled={loading || !video.is_downloaded}
                    className={`flex-1 py-2 rounded-lg flex items-center justify-center gap-2 text-sm font-medium transition-colors ${!video.is_downloaded
                      ? 'bg-gray-700 text-gray-500 cursor-not-allowed'
                      : 'bg-purple-600 hover:bg-purple-700'
                      }`}
                  >
                    <Sparkles size={16} /> Analyze
                  </button>
                </div>
                {!video.is_downloaded && (
                  <p className="text-xs text-yellow-500 mt-2 text-center">
                    Please download the video first to analyze or edit.
                  </p>
                )}

                <div className="mt-4 pt-4 border-t border-gray-700">
                  <h3 className="text-sm font-semibold text-gray-400 mb-2">AI Editor</h3>

                  <div className="mb-3">
                    <label className="text-xs text-gray-500 mb-1 block">TTS Voiceover (Optional)</label>
                    <textarea
                      className="w-full bg-gray-700 border-gray-600 rounded p-2 text-xs text-white outline-none focus:ring-1 focus:ring-blue-500"
                      rows={2}
                      placeholder="Enter text to generate AI voiceover..."
                      id="tts-input"
                    />
                  </div>

                  <div className="mb-4 flex items-center gap-2">
                    <input
                      type="checkbox"
                      id="auto-caption"
                      checked={autoCaption}
                      onChange={(e) => setAutoCaption(e.target.checked)}
                      className="w-4 h-4 rounded bg-gray-700 border-gray-600 text-blue-600 focus:ring-blue-500"
                    />
                    <label htmlFor="auto-caption" className="text-sm text-gray-300 select-none cursor-pointer">
                      Auto Captions (AI Subtitles)
                    </label>
                  </div>

                  <div className="grid grid-cols-3 gap-2">
                    {['simple_cut', 'speed_up', 'remix'].map((strategy) => (
                      <button
                        key={strategy}
                        onClick={() => {
                          const ttsText = (document.getElementById('tts-input') as HTMLTextAreaElement).value;
                          handleEdit(strategy, ttsText);
                        }}
                        disabled={loading || !video.is_downloaded}
                        className={`py-2 rounded text-xs capitalize transition-colors ${!video.is_downloaded
                          ? 'bg-gray-700 text-gray-500 cursor-not-allowed'
                          : 'bg-gray-700 hover:bg-gray-600'
                          }`}
                      >
                        {strategy.replace('_', ' ')}
                      </button>
                    ))}
                  </div>
                </div>

                {editedVideoUrl && (
                  <div className="mt-4 pt-4 border-t border-gray-700">
                    <h3 className="text-sm font-semibold text-gray-400 mb-2">Preview Edited Video</h3>
                    <video
                      src={editedVideoUrl}
                      controls
                      className="w-full rounded-lg bg-black"
                    />
                  </div>
                )}

                <div className="mt-4 pt-4 border-t border-gray-700">
                  <h3 className="text-sm font-semibold text-gray-400 mb-2">Publish to Platform</h3>
                  <div className="grid grid-cols-3 gap-2">
                    {['tiktok', 'youtube', 'instagram'].map((platform) => (
                      <button
                        key={platform}
                        onClick={() => handlePublish(platform)}
                        disabled={loading}
                        className="bg-red-600 hover:bg-red-700 py-2 rounded text-xs capitalize transition-colors"
                      >
                        {platform}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            </div>

            {/* Analysis Result Card */}
            <div className="bg-gray-800 rounded-xl p-6 shadow-lg h-fit">
              <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
                <FileText className="text-purple-400" />
                Analysis Report
              </h3>

              {video.analysis ? (
                <div className="space-y-4 text-sm">
                  <div>
                    <span className="text-gray-400 block mb-1">Summary</span>
                    <p className="text-gray-200">{video.analysis.summary}</p>
                  </div>

                  <div>
                    <span className="text-gray-400 block mb-1">Sentiment</span>
                    <span className="bg-gray-700 px-2 py-1 rounded text-xs">
                      {video.analysis.sentiment}
                    </span>
                  </div>

                  <div>
                    <span className="text-gray-400 block mb-1">Viral Factors</span>
                    <p className="text-gray-200">{video.analysis.viral_factors}</p>
                  </div>

                  <div>
                    <span className="text-gray-400 block mb-1">Recreation Strategy</span>
                    <p className="text-gray-200 italic">"{video.analysis.recreation_strategy}"</p>
                  </div>
                </div>
              ) : (
                <div className="text-center text-gray-500 py-8">
                  <p>No analysis data yet.</p>
                  <p className="text-xs mt-2">Click "Analyze" to generate report.</p>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </main>
  );
}
