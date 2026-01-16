import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import Navbar from "../components/Navbar";
import { videoAPI, progressAPI } from "../utils/api";

function CoursePage() {
  const { courseId } = useParams();
  const navigate = useNavigate();

  const [videos, setVideos] = useState([]);
  const [progressMap, setProgressMap] = useState({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadVideos();
  }, [courseId]);

  const loadVideos = async () => {
    try {
      const videosRes = await videoAPI.getCourseVideos(courseId);
      setVideos(videosRes.data);

      // 🔁 Load progress for each video
      const progressResults = await Promise.all(
        videosRes.data.map((v) =>
          progressAPI.getVideoProgress(v.id)
        )
      );

      const map = {};
      progressResults.forEach((res) => {
        map[res.data.video_id] = res.data;
      });

      setProgressMap(map);
    } catch (err) {
      console.error("Failed to load course videos", err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="container">
        <Navbar />
        <div className="loading">Loading videos...</div>
      </div>
    );
  }

  return (
    <div className="container">
      <Navbar />

      <div className="card">
        <h2 style={{ marginBottom: "16px" }}>Course Videos</h2>

        {videos.map((video) => {
          const progress = progressMap[video.id];
          const isCompleted = progress?.watched === true;

          return (
            <div
              key={video.id}
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                padding: "12px",
                borderBottom: "1px solid #e5e7eb",
              }}
            >
              {/* LEFT */}
              <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
                <input type="checkbox" checked={isCompleted} readOnly />

                <div>
                  <h4 style={{ margin: 0 }}>{video.title}</h4>
                  <p style={{ fontSize: "12px", color: "#6b7280" }}>
                    {isCompleted ? "Completed" : "Not completed"}
                  </p>
                </div>
              </div>

              {/* RIGHT */}
              <button
                className="btn btn-primary"
                onClick={() =>
                  navigate(`/student/video/${video.id}`)
                }
              >
                Watch
              </button>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default CoursePage;
