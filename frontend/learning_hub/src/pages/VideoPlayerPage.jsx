import React, { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import Navbar from "../components/Navbar";
import VideoPlayer from "../components/VideoPlayer";
import { progressAPI } from "../utils/api";
import { getAuth } from "../utils/auth";

function VideoPlayerPage() {
  const { videoId } = useParams();
  const navigate = useNavigate();

  const [videoProgress, setVideoProgress] = useState(null);
  const [loading, setLoading] = useState(true);

  const { token } = getAuth();

  // 🔹 Load progress for this video
  useEffect(() => {
    loadVideoProgress();
    // eslint-disable-next-line
  }, [videoId]);

  const loadVideoProgress = async () => {
    try {
      const res = await progressAPI.getVideoProgress(videoId);
      setVideoProgress(res.data);
    } catch (error) {
      console.error("Failed to load video progress:", error);
    } finally {
      setLoading(false);
    }
  };

  // 🔹 Called from VideoPlayer while watching
  const handleProgress = async (position, watched) => {
    try {
      await progressAPI.update({
        video_id: Number(videoId),
        watched: watched,
        last_position: position,
      });

      if (watched) {
        setVideoProgress((prev) => ({
          ...prev,
          watched: true,
        }));
      }
    } catch (error) {
      console.error("Failed to update progress:", error);
    }
  };

  // 🔹 STREAM URL WITH TOKEN
  const videoUrl = `http://localhost:8080/videos/stream/${videoId}?token=${token}`;

  if (loading) {
    return (
      <div className="container">
        <Navbar />
        <div className="loading">Loading video...</div>
      </div>
    );
  }

  return (
    <div className="container">
      <Navbar />

      <div className="card">
        <button
          className="btn btn-secondary"
          onClick={() => navigate(-1)}
          style={{ marginBottom: "16px" }}
        >
          ← Back to Course
        </button>

        {/* 🎥 VIDEO PLAYER */}
        <VideoPlayer
          videoUrl={videoUrl}
          onProgress={handleProgress}
          initialPosition={videoProgress?.last_position || 0}
        />

        {/* ✅ COMPLETION STATUS */}
        {videoProgress?.watched && (
          <div className="alert alert-success" style={{ marginTop: "16px" }}>
            ✓ Video completed
          </div>
        )}

        {/* ℹ️ INFO */}
        <div
          style={{
            marginTop: "20px",
            padding: "16px",
            background: "#f9fafb",
            borderRadius: "8px",
          }}
        >
          <h3 style={{ marginBottom: "8px" }}>Video Controls</h3>
          <ul style={{ paddingLeft: "20px", color: "#6b7280" }}>
            <li>Play / Pause the video</li>
            <li>Seek using the progress bar</li>
            <li>Change playback speed up to 2×</li>
            <li>Your progress is saved automatically</li>
            <li>Video is marked complete at ~90% watched</li>
          </ul>
        </div>
      </div>
    </div>
  );
}

export default VideoPlayerPage;
