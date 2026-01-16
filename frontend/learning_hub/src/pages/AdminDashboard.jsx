import React, { useEffect, useState } from "react";
import Navbar from "../components/Navbar";
import { adminAPI } from "../utils/api";

function AdminDashboard() {
  const [videos, setVideos] = useState([]);
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [pendingOnly, setPendingOnly] = useState(true);
  const [activeTab, setActiveTab] = useState("videos");

  const [deleteEmail, setDeleteEmail] = useState("");

  useEffect(() => {
    loadData();
  }, [pendingOnly]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [videosRes, coursesRes] = await Promise.all([
        adminAPI.getAllVideos(pendingOnly),
        adminAPI.getAllCourses(),
      ]);
      setVideos(videosRes.data);
      setCourses(coursesRes.data);
    } catch (err) {
      console.error(err);
      alert("Failed to load admin data");
    } finally {
      setLoading(false);
    }
  };

  // =========================
  // VIDEO ACTIONS
  // =========================
  const handleApprove = async (videoId, approved) => {
    try {
      await adminAPI.approveVideo({
        video_id: videoId,
        approved,
      });
      loadData();
    } catch (err) {
      console.error(err);
      alert("Action failed");
    }
  };

  const handleDeleteVideo = async (videoId) => {
    if (!window.confirm("Delete this video permanently?")) return;

    try {
      await adminAPI.deleteVideo(videoId);
      alert("Video deleted");
      loadData();
    } catch (err) {
      console.error(err);
      alert(err.response?.data?.detail || "Delete failed");
    }
  };

  // =========================
  // USER DELETE BY EMAIL
  // =========================
  const handleDeleteUser = async () => {
    if (!deleteEmail.trim()) {
      alert("Enter email");
      return;
    }

    if (!window.confirm(`Delete user ${deleteEmail}? This cannot be undone.`)) {
      return;
    }

    try {
      await adminAPI.deleteUserByEmail(deleteEmail);
      alert("User deleted successfully");
      setDeleteEmail("");
    } catch (err) {
      console.error(err);
      alert(err.response?.data?.detail || "Delete failed");
    }
  };

  if (loading) {
    return (
      <div className="container">
        <Navbar />
        <div className="loading">Loading admin dashboard...</div>
      </div>
    );
  }

  return (
    <div className="container">
      <Navbar />

      {/* HEADER */}
      <div className="card">
        <h2>Admin Dashboard</h2>
        <p style={{ color: "#6b7280" }}>
          Manage videos, courses, students and instructors
        </p>
      </div>

      {/* DELETE USER */}
      <div className="card">
        <h3>Delete User by Email</h3>
        <div style={{ display: "flex", gap: "12px", marginTop: "8px" }}>
          <input
            type="email"
            placeholder="Enter user email"
            value={deleteEmail}
            onChange={(e) => setDeleteEmail(e.target.value)}
            style={{ flex: 1 }}
          />
          <button className="btn btn-danger" onClick={handleDeleteUser}>
            Delete User
          </button>
        </div>
      </div>

      {/* TABS */}
      <div className="card" style={{ padding: 0 }}>
        <div style={{ display: "flex" }}>
          <button
            className={`btn ${activeTab === "videos" ? "btn-primary" : "btn-secondary"}`}
            style={{ flex: 1, borderRadius: 0 }}
            onClick={() => setActiveTab("videos")}
          >
            Videos
          </button>
          <button
            className={`btn ${activeTab === "courses" ? "btn-primary" : "btn-secondary"}`}
            style={{ flex: 1, borderRadius: 0 }}
            onClick={() => setActiveTab("courses")}
          >
            Courses
          </button>
        </div>
      </div>

      {/* VIDEOS TAB */}
      {activeTab === "videos" && (
        <>
          <div className="card">
            <label style={{ display: "flex", gap: "8px", alignItems: "center" }}>
              <input
                type="checkbox"
                checked={pendingOnly}
                onChange={(e) => setPendingOnly(e.target.checked)}
              />
              Show pending only
            </label>
          </div>

          <div className="card" style={{ padding: 0 }}>
            <table className="table">
              <thead>
                <tr>
                  <th>Title</th>
                  <th>Course</th>
                  <th>Instructor</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {videos.map((v) => (
                  <tr key={v.id}>
                    <td>{v.title}</td>
                    <td>{v.course_title}</td>
                    <td>{v.instructor_name}</td>
                    <td>
                      {v.approved ? (
                        <span className="badge badge-success">Approved</span>
                      ) : (
                        <span className="badge badge-warning">Pending</span>
                      )}
                    </td>
                    <td style={{ display: "flex", gap: "8px" }}>
                      {!v.approved ? (
                        <button
                          className="btn btn-success"
                          onClick={() => handleApprove(v.id, true)}
                        >
                          Approve
                        </button>
                      ) : (
                        <button
                          className="btn btn-secondary"
                          onClick={() => handleApprove(v.id, false)}
                        >
                          Revoke
                        </button>
                      )}

                      <button
                        className="btn btn-danger"
                        onClick={() => handleDeleteVideo(v.id)}
                      >
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}

      {/* COURSES TAB */}
      {activeTab === "courses" && (
        <div className="grid grid-2">
          {courses.map((c) => (
            <div key={c.id} className="card">
              <h3>{c.title}</h3>
              <p style={{ color: "#6b7280" }}>Instructor: {c.instructor_name}</p>
              <div style={{ display: "flex", gap: "8px", marginTop: "8px" }}>
                <span className="badge badge-success">
                  {c.approved_videos} Approved
                </span>
                <span className="badge badge-warning">
                  {c.pending_videos} Pending
                </span>
                <span className="badge">{c.total_videos} Total</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default AdminDashboard;
