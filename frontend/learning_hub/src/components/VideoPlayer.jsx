import React, { useRef, useEffect, useState } from "react";

function VideoPlayer({ videoUrl, initialPosition = 0, onProgress }) {
  const videoRef = useRef(null);
  const progressIntervalRef = useRef(null);

  // 🔒 Lock completion once achieved
  const [completed, setCompleted] = useState(false);

  // Seek to last saved position
  useEffect(() => {
    const video = videoRef.current;
    if (!video) return;

    const handleLoadedMetadata = () => {
      if (initialPosition > 0 && initialPosition < video.duration) {
        video.currentTime = initialPosition;
      }
    };

    video.addEventListener("loadedmetadata", handleLoadedMetadata);
    return () =>
      video.removeEventListener("loadedmetadata", handleLoadedMetadata);
  }, [initialPosition]);

  const saveProgress = () => {
    const video = videoRef.current;
    if (!video || !video.duration) return;

    const progressRatio = video.currentTime / video.duration;

    // ✅ Once completed, ALWAYS stay completed
    const watched = completed || progressRatio >= 0.9;

    if (progressRatio >= 0.9 && !completed) {
      setCompleted(true);
    }

    onProgress(video.currentTime, watched);
  };

  const startTracking = () => {
    if (progressIntervalRef.current) return;
    progressIntervalRef.current = setInterval(saveProgress, 5000);
  };

  const stopTracking = () => {
    if (progressIntervalRef.current) {
      clearInterval(progressIntervalRef.current);
      progressIntervalRef.current = null;
    }
  };

  const handlePauseOrEnd = () => {
    saveProgress();
    stopTracking();
  };

  useEffect(() => {
    return () => stopTracking();
  }, []);

  return (
    <video
      ref={videoRef}
      src={videoUrl}
      controls
      style={{ width: "100%", borderRadius: "8px" }}
      onPlay={startTracking}
      onPause={handlePauseOrEnd}
      onEnded={handlePauseOrEnd}
    />
  );
}

export default VideoPlayer;
