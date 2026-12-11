
import { useEffect, useState } from "react";
import {
  BrowserRouter, Routes, Route, Navigate, NavLink, useNavigate,
} from "react-router-dom";
import {
  LayoutDashboard, FolderKanban, FileText, Users, AudioLines,
  Settings, LogOut, Bell, Plus, ArrowUpRight, ShieldCheck,
  Menu, X, Activity, Search, PlusCircle, CheckCircle2,
  AlertTriangle, Clock, Sparkles, Download, RefreshCw, Eye,
  MessageSquare, Send, RotateCw,
} from "lucide-react";
import { AuthProvider, useAuth } from "./app/AuthContext";
import ProtectedRoute from "./app/ProtectedRoute";
import api from "./services/api";
import type { Project } from "./types";
import "./App.css";

/* ========================= AUTHENTICATION ========================= */

function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setBusy(true);

    try {
      await login(email, password);
      navigate("/");
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || "Login failed.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="auth-page">
      <div className="auth-decoration">
        <div className="brand large">
          <span className="brand-icon">R</span> ReqBridge
        </div>
        <div className="auth-promo">
          <span className="eyebrow">AI-POWERED REQUIREMENTS ENGINEERING</span>
          <h1>Turn ideas into<br /><span>clear requirements.</span></h1>
          <p>
            Bridge the gap between business needs and software solutions
            with intelligent requirements analysis.
          </p>
          <div className="auth-feature">
            <ShieldCheck size={19} /> Structured. Intelligent. Reliable.
          </div>
        </div>
        <div className="auth-footer">REQBRIDGE Ã‚Â· BUILD BETTER SOFTWARE</div>
      </div>

      <div className="auth-form-side">
        <form className="auth-form" onSubmit={submit}>
          <span className="eyebrow">WELCOME BACK</span>
          <h2>Sign in to ReqBridge</h2>
          <p className="muted">Enter your account details to continue.</p>

          {error && <div className="error-message">{error}</div>}

          <label>Email address</label>
          <input
            type="email"
            placeholder="you@example.com"
            value={email}
            onChange={e => setEmail(e.target.value)}
            required
          />

          <label>Password</label>
          <input
            type="password"
            placeholder="Enter your password"
            value={password}
            onChange={e => setPassword(e.target.value)}
            required
          />

          <button className="primary-button full" disabled={busy}>
            {busy ? "Signing in..." : "Sign in"}
            <ArrowUpRight size={18} />
          </button>

          <div className="auth-switch">
            Don't have an account? <a href="/register">Create one</a>
          </div>
        </form>
      </div>
    </main>
  );
}

function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setBusy(true);

    try {
      await register(name, email, password);
      navigate("/");
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || "Registration failed.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="auth-page">
      <div className="auth-decoration">
        <div className="brand large">
          <span className="brand-icon">R</span> ReqBridge
        </div>
        <div className="auth-promo">
          <span className="eyebrow">YOUR REQUIREMENTS WORKSPACE</span>
          <h1>Build clarity<br /><span>from the start.</span></h1>
          <p>
            Create your account and bring your software requirements
            into one intelligent workspace.
          </p>
          <div className="auth-feature">
            <ShieldCheck size={19} /> Your project journey starts here.
          </div>
        </div>
        <div className="auth-footer">REQBRIDGE Ã‚Â· BUILD BETTER SOFTWARE</div>
      </div>

      <div className="auth-form-side">
        <form className="auth-form" onSubmit={submit}>
          <span className="eyebrow">GET STARTED</span>
          <h2>Create your account</h2>
          <p className="muted">Register as a client to start using ReqBridge.</p>

          {error && <div className="error-message">{error}</div>}

          <label>Full name</label>
          <input
            value={name}
            onChange={e => setName(e.target.value)}
            placeholder="Your full name"
            minLength={2}
            required
          />

          <label>Email address</label>
          <input
            type="email"
            value={email}
            onChange={e => setEmail(e.target.value)}
            placeholder="you@example.com"
            required
          />

          <label>Password</label>
          <input
            type="password"
            value={password}
            onChange={e => setPassword(e.target.value)}
            placeholder="At least 8 characters"
            minLength={8}
            required
          />

          <button className="primary-button full" disabled={busy}>
            {busy ? "Creating account..." : "Create account"}
            <ArrowUpRight size={18} />
          </button>

          <div className="auth-switch">
            Already registered? <a href="/login">Sign in</a>
          </div>
        </form>
      </div>
    </main>
  );
}

/* ========================= DASHBOARD ========================= */

function Dashboard() {
  const { user } = useAuth();
  const [projects, setProjects] = useState<Project[]>([]);
  const [requirements, setRequirements] = useState<any[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([
      api.get("/projects/my-projects"),
      api.get("/requirements"),
    ])
      .then(([p, r]) => {
        setProjects(Array.isArray(p.data) ? p.data : []);
        setRequirements(Array.isArray(r.data) ? r.data : []);
      })
      .catch(err => {
        setError(
          err.response?.data?.detail ||
          "Some dashboard information could not be loaded."
        );
      });
  }, []);

  return (
    <>
      <div className="welcome-row">
        <div>
          <span className="eyebrow">WORKSPACE OVERVIEW</span>
          <h1>Good to have you here.</h1>
          <p className="muted">Here's what's happening in your workspace today.</p>
        </div>
        <NavLink to="/projects" className="primary-button">
          <Plus size={18} /> New project
        </NavLink>
      </div>

      {error && <div className="error-message">{error}</div>}

      <div className="stats-grid">
        <Stat icon={<FolderKanban />} label="Total projects" value={projects.length} />
        <Stat icon={<FileText />} label="Requirements" value={requirements.length} />
        <Stat
          icon={<Activity />}
          label="Under review"
          value={requirements.filter(r => r.status === "under_review").length}
        />
        <Stat
          icon={<ShieldCheck />}
          label="Approved"
          value={requirements.filter(r => r.status === "approved").length}
        />
      </div>

      <section className="content-card">
        <div className="section-heading">
          <div>
            <h2>Recent projects</h2>
            <p className="muted">Your latest project activity</p>
          </div>
          <NavLink to="/projects" className="text-link">
            View all <ArrowUpRight size={16} />
          </NavLink>
        </div>

        {projects.length ? (
          <div className="project-list">
            {projects.slice(0, 5).map((project, i) => (
              <div className="project-row" key={project.project_id || project.id || project._id || i}>
                <div className="project-symbol"><FolderKanban /></div>
                <div className="project-info">
                  <strong>{project.name}</strong>
                  <span>{project.description}</span>
                </div>
                <span className="status-pill">{project.status || "Active"}</span>
              </div>
            ))}
          </div>
        ) : (
          <div className="empty-state">
            <FolderKanban size={30} />
            <strong>No projects yet</strong>
            <span>Create your first project to get started.</span>
            <NavLink to="/projects" className="text-link">
              Create a project <ArrowUpRight size={16} />
            </NavLink>
          </div>
        )}
      </section>

      <section className="content-card">
        <div className="section-heading">
          <div>
            <h2>Recent requirements</h2>
            <p className="muted">Requirements submitted to ReqBridge</p>
          </div>
          <NavLink to="/requirements" className="text-link">
            View all <ArrowUpRight size={16} />
          </NavLink>
        </div>

        {requirements.length ? (
          requirements.slice(0, 5).map((r, i) => (
            <div className="project-row" key={r.requirement_id || r._id || i}>
              <div className="project-symbol"><FileText /></div>
              <div className="project-info">
                <strong>{r.description || r.requirement || "Requirement"}</strong>
                <span>{r.language || "Language not specified"}</span>
              </div>
              <span className="status-pill">{r.status || "Submitted"}</span>
            </div>
          ))
        ) : (
          <div className="empty-state">
            <FileText size={30} />
            <strong>No requirements yet</strong>
            <span>Your submitted requirements will appear here.</span>
          </div>
        )}
      </section>

      <p className="dashboard-greeting">
        Signed in as <strong>{user?.role?.replace("_", " ")}</strong>
      </p>
    </>
  );
}

function Stat({
  icon, label, value,
}: {
  icon: React.ReactNode;
  label: string;
  value: number;
}) {
  return (
    <div className="stat-card">
      <div className="stat-icon">{icon}</div>
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

/* ========================= PROJECTS ========================= */

function Projects() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [busy, setBusy] = useState(false);
  const [selectedProject, setSelectedProject] = useState<any>(null);
  const [loadingDetails, setLoadingDetails] = useState(false);

  async function load() {
    try {
      const { data } = await api.get("/projects/my-projects");
      setProjects(Array.isArray(data) ? data : []);
    } catch (e: any) {
      setError(e.response?.data?.detail || "Unable to load projects.");
    }
  }

  useEffect(() => {
    void load();
  }, []);

  async function create(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    setSuccess("");

    try {
      await api.post("/projects/", { name, description });
      setName("");
      setDescription("");
      setSuccess("Project created successfully.");
      await load();
    } catch (e: any) {
      setError(e.response?.data?.detail || "Project creation failed.");
    } finally {
      setBusy(false);
    }
  }

  async function viewProject(project: Project) {
    const id = project.project_id || project.id || project._id;

    if (!id) {
      setError("Project ID is missing. Please check the backend response.");
      return;
    }

    setError("");
    setSelectedProject(null);
    setLoadingDetails(true);

    try {
      const { data } = await api.get(
        `/projects/${encodeURIComponent(String(id))}`
      );
      setSelectedProject(data);
    } catch (e: any) {
      setError(e.response?.data?.detail || "Unable to load project details.");
    } finally {
      setLoadingDetails(false);
    }
  }

  return (
    <>
      <div className="welcome-row">
        <div>
          <span className="eyebrow">PROJECT MANAGEMENT</span>
          <h1>Projects</h1>
          <p className="muted">Organize and manage your software projects.</p>
        </div>
        <button className="secondary-button" onClick={() => void load()}>
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {error && <div className="error-message">{error}</div>}
      {success && <div className="success-message">{success}</div>}

      <section className="content-card">
        <h2>Create a project</h2>
        <form className="project-form" onSubmit={create}>
          <label>Project name</label>
          <input
            value={name}
            onChange={e => setName(e.target.value)}
            minLength={2}
            required
            placeholder="e.g. E-commerce platform"
          />

          <label>Description</label>
          <textarea
            value={description}
            onChange={e => setDescription(e.target.value)}
            minLength={5}
            required
            placeholder="Describe what you want to build..."
          />

          <button className="primary-button" disabled={busy}>
            {busy ? "Creating..." : "Create project"}
            <Plus size={17} />
          </button>
        </form>
      </section>

      <section className="content-card">
        <div className="section-heading">
          <div>
            <h2>Your projects</h2>
            <p className="muted">Select a project to view its details.</p>
          </div>
          <span className="status-pill">{projects.length} projects</span>
        </div>

        {projects.length ? (
          <div className="project-list">
            {projects.map((p, i) => (
              <button
                type="button"
                className="project-row project-clickable"
                key={p.project_id || p.id || p._id || i}
                onClick={() => void viewProject(p)}
              >
                <div className="project-symbol"><FolderKanban /></div>
                <div className="project-info">
                  <strong>{p.name}</strong>
                  <span>{p.description || "No description provided."}</span>
                </div>
                <span className="status-pill">{p.status || "Active"}</span>
                <Eye size={19} />
              </button>
            ))}
          </div>
        ) : (
          <div className="empty-state">
            <FolderKanban size={30} />
            <strong>No projects found</strong>
            <span>Create your first project to get started.</span>
          </div>
        )}
      </section>

      {loadingDetails && (
        <div className="content-card">
          Loading project details...
        </div>
      )}

      {selectedProject && (
        <div className="detail-overlay" onClick={() => setSelectedProject(null)}>
          <section className="detail-panel" onClick={e => e.stopPropagation()}>
            <div className="section-heading">
              <div>
                <span className="eyebrow">PROJECT WORKSPACE</span>
                <h2>{selectedProject.name || "Project details"}</h2>
              </div>
              <button
                className="icon-button"
                onClick={() => setSelectedProject(null)}
              >
                <X size={20} />
              </button>
            </div>

            <div className="detail-content">
              <label>Project description</label>
              <p>{selectedProject.description || "No description available."}</p>

              <label>Project status</label>
              <p>
                <span className="status-pill">
                  {selectedProject.status || "Active"}
                </span>
              </p>

              <label>Project ID</label>
              <p>{selectedProject.project_id || selectedProject.id || selectedProject._id || "Not available"}</p>

              <label>Client ID</label>
              <p>{selectedProject.client_id || "Not assigned/displayed"}</p>

              <label>Assigned analyst</label>
              <p>{selectedProject.analyst_id || "Not assigned"}</p>

              <label>Created</label>
              <p>
                {selectedProject.created_at
                  ? new Date(selectedProject.created_at).toLocaleString()
                  : "Not available"}
              </p>

              {Array.isArray(selectedProject.requirements) && (
                <>
                  <label>Project requirements ({selectedProject.requirements.length})</label>
                  {selectedProject.requirements.length ? (
                    selectedProject.requirements.map((r: any, i: number) => (
                      <div className="project-row" key={r.requirement_id || r._id || i}>
                        <FileText size={18} />
                        <div className="project-info">
                          <strong>{r.description || "Requirement"}</strong>
                          <span>{r.status || "Pending"}</span>
                        </div>
                      </div>
                    ))
                  ) : (
                    <p>No requirements linked to this project yet.</p>
                  )}
                </>
              )}
            </div>

            <div className="detail-actions">
              <button
                className="primary-button"
                onClick={() => {
                  setSelectedProject(null);
                  const projectId =
                    selectedProject.project_id ||
                    selectedProject._id ||
                    selectedProject.id;

                  if (!projectId) {
                    alert("Project ID is missing.");
                    return;
                  }

                  window.location.href =
                    `/requirements?project_id=${encodeURIComponent(projectId)}`;
                }}
              >
                <FileText size={17} /> View requirements
              </button>
            </div>
          </section>
        </div>
      )}
    </>
  );
}
/* ========================= REQUIREMENTS ========================= */

interface Clarification {
  clarification_id: string;
  requirement_id: string;
  question: string;
  answer: string | null;
  status: "pending" | "answered";
  created_at?: string;
  answered_at?: string | null;
}

function Requirements() {
  const { user } = useAuth();

  const [requirements, setRequirements] = useState<any[]>([]);
  const [description, setDescription] = useState("");
  const [language, setLanguage] = useState("english");
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("all");
  const [showForm, setShowForm] = useState(false);
  const [selected, setSelected] = useState<any>(null);
  const [analysis, setAnalysis] = useState<any>(null);

  const [clarifications, setClarifications] = useState<Clarification[]>([]);
  const [answerInputs, setAnswerInputs] = useState<Record<string, string>>({});
  const [loadingClarifications, setLoadingClarifications] = useState(false);
  const [generatingClarifications, setGeneratingClarifications] = useState(false);
  const [answeringId, setAnsweringId] = useState("");

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [busy, setBusy] = useState(false);

  const projectId = new URLSearchParams(window.location.search).get("project_id");

  const isClient = user?.role === "client";

  const canManage =
    user?.role === "administrator" ||
    user?.role === "business_analyst";

  const selectedId = selected
    ? String(selected.requirement_id || selected._id || selected.id || "")
    : "";

  const quality = selected?.quality_analysis || {};

  /* LOAD REQUIREMENTS */

  async function loadRequirements() {
    try {
      const { data } = await api.get("/requirements", {
        params: projectId ? { project_id: projectId } : {},
      });
      setRequirements(Array.isArray(data) ? data : []);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Unable to load requirements.");
    }
  }

  useEffect(() => {
    void loadRequirements();
  }, []);

  /* SUBMIT REQUIREMENT */

  async function submitRequirement(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    setSuccess("");
    setAnalysis(null);

    try {
      if (!projectId) {
        throw new Error("Open requirements from a selected project.");
      }

      const { data } = await api.post("/requirements", {
        description,
        language,
        project_id: projectId,
      });

      setAnalysis(data);
      setSuccess(data.message || "Requirement submitted successfully.");
      setDescription("");
      setShowForm(false);

      await loadRequirements();
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
        "Unable to submit your requirement."
      );
    } finally {
      setBusy(false);
    }
  }

  /* VIEW REQUIREMENT */

  async function viewRequirement(requirement: any) {
    const id = requirement.requirement_id || requirement._id || requirement.id;

    if (!id) {
      setError("Requirement ID is missing.");
      return;
    }

    setError("");
    setSuccess("");
    setClarifications([]);
    setAnswerInputs({});
    setSelected(null);

    try {
      const { data } = await api.get(`/requirements/${id}`);
      setSelected(data);
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
        "Unable to load requirement details."
      );
    }
  }

  /* LOAD CLARIFICATIONS */

  async function loadClarifications(requirementId: string) {
    if (!requirementId) return;

    setLoadingClarifications(true);

    try {
      const { data } = await api.get(
        `/requirements/${requirementId}/clarifications`
      );

      setClarifications(
        Array.isArray(data.clarifications) ? data.clarifications : []
      );
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
        "Unable to load clarification questions."
      );
    } finally {
      setLoadingClarifications(false);
    }
  }

  useEffect(() => {
    if (selectedId) {
      void loadClarifications(selectedId);
    }
  }, [selectedId]);

  /* GENERATE CLARIFICATION QUESTIONS */

  async function generateClarifications() {
    if (!selectedId) return;

    setGeneratingClarifications(true);
    setError("");
    setSuccess("");

    try {
      const { data } = await api.post(
        `/requirements/${selectedId}/clarifications`
      );

      const generated = Array.isArray(data.questions)
        ? data.questions
        : [];

      setClarifications(previous => {
        const existingIds = new Set(
          previous.map(item => item.clarification_id)
        );

        return [
          ...previous,
          ...generated.filter(
            (item: Clarification) =>
              !existingIds.has(item.clarification_id)
          ),
        ];
      });

      setSuccess(
        generated.length
          ? `${generated.length} clarification question(s) generated successfully.`
          : "No new clarification questions were generated."
      );

      await loadClarifications(selectedId);
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
        "Unable to generate clarification questions."
      );
    } finally {
      setGeneratingClarifications(false);
    }
  }

  /* CLIENT SUBMITS CLARIFICATION ANSWER */

  
async function submitAnswer(clarificationId: string) {
  const answer = (answerInputs[clarificationId] || "").trim();

  if (!answer) {
    setError("Please enter an answer before submitting.");
    return;
  }

  setAnsweringId(clarificationId);
  setError("");
  setSuccess("");

  try {
    const { data: answerResult } = await api.post(
      `/clarifications/${clarificationId}/answer`,
      { answer }
    );

    setAnswerInputs(previous => ({
      ...previous,
      [clarificationId]: "",
    }));

    // Reload all clarification questions.
    const { data: clarificationData } = await api.get(
      `/requirements/${selectedId}/clarifications`
    );

    setClarifications(
      Array.isArray(clarificationData.clarifications)
        ? clarificationData.clarifications
        : []
    );

    // Fetch the updated requirement and its latest AI analysis.
    const { data: updatedRequirement } = await api.get(
      `/requirements/${selectedId}`
    );

    setSelected(updatedRequirement);

    setSuccess(
      answerResult.clarification_completed
        ? "All answers received. Requirement reanalyzed successfully."
        : answerResult.message || "Answer submitted successfully."
    );

  } catch (err: any) {
    setError(
      err.response?.data?.detail ||
      "Unable to submit your answer."
    );
  } finally {
    setAnsweringId("");
  }
}


  /* UPDATE REQUIREMENT STATUS */

  async function updateStatus(id: string, newStatus: string) {
    setBusy(true);
    setError("");
    setSuccess("");

    try {
      await api.patch(`/requirements/${id}/status`, null, {
        params: { new_status: newStatus },
      });

      setSuccess(
        `Requirement status changed to ${newStatus.replace("_", " ")}.`
      );

      await loadRequirements();

      const { data } = await api.get(`/requirements/${id}`);
      setSelected(data);
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
        "Unable to update requirement status."
      );
    } finally {
      setBusy(false);
    }
  }

  /* GENERATE AND DOWNLOAD SRS */

  async function generateSRS(id: string) {
    setBusy(true);
    setError("");
    setSuccess("");

    try {
      const response = await api.post(
        `/requirements/${id}/generate-srs`,
        {},
        { responseType: "blob" }
      );

      const file = new Blob([response.data], {
        type: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
      });

      const url = window.URL.createObjectURL(file);
      const link = document.createElement("a");

      link.href = url;
      link.download = `ReqBridge_SRS_${id}.docx`;

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.URL.revokeObjectURL(url);

      setSuccess("IEEE SRS document downloaded successfully.");
    } catch (err: any) {
      setError(
        "SRS generation failed. Check whether the requirement is approved."
      );
    } finally {
      setBusy(false);
    }
  }

  /* GENERATE PROJECT IEEE SRS */

  async function generateProjectSRS() {
    if (!projectId) {
      setError("Project ID is missing.");
      return;
    }

    const approvedCount = requirements.filter(
      r => r.status === "approved"
    ).length;

    if (approvedCount === 0) {
      setError("This project has no approved requirements.");
      return;
    }

    setBusy(true);
    setError("");
    setSuccess("");

    try {
      const response = await api.post(
        `/projects/${projectId}/generate-srs`,
        {},
        { responseType: "blob" }
      );

      const file = new Blob([response.data], {
        type: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
      });

      const url = window.URL.createObjectURL(file);
      const link = document.createElement("a");

      link.href = url;
      link.download = `ReqBridge_SRS_Project_${projectId}.docx`;

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.URL.revokeObjectURL(url);

      setSuccess("Project IEEE SRS downloaded successfully.");
    } catch (err: any) {
      setError("Project SRS generation failed. Please check the approved requirements.");
    } finally {
      setBusy(false);
    }
  }
  /* SEARCH AND FILTER */

  const filteredRequirements = requirements.filter(r => {
    const matchesSearch = (r.description || "")
      .toLowerCase()
      .includes(search.toLowerCase());

    const matchesFilter =
      filter === "all" || r.status === filter;

    return matchesSearch && matchesFilter;
  });

  const pendingCount = clarifications.filter(
    item => item.status === "pending"
  ).length;

  const answeredCount = clarifications.filter(
    item => item.status === "answered"
  ).length;

  return (
    <>
      <div className="welcome-row">
        <div>
          <span className="eyebrow">REQUIREMENTS ENGINEERING</span>
          <h1>Requirements</h1>
          <p className="muted">
            Submit, analyze, review and manage software requirements.
          </p>
        </div>

        {isClient && (
          <button
            className="primary-button"
            onClick={() => {
              setShowForm(!showForm);
              setAnalysis(null);
              setError("");
              setSuccess("");
            }}
          >
            <PlusCircle size={18} />
            Submit requirement
          </button>
        )}
      </div>

      {error && <div className="error-message">{error}</div>}
      {success && <div className="success-message">{success}</div>}

      {analysis && (
        <section className="content-card">
          <div className="section-heading">
            <div>
              <h2><Sparkles size={19} /> AI analysis result</h2>
              <p className="muted">
                Initial analysis of your submitted requirement
              </p>
            </div>
          </div>

          <div className="quality-flags">
            <span className={analysis.is_vague ? "quality-flag warning" : "quality-flag"}>
              {analysis.is_vague
                ? <AlertTriangle size={15} />
                : <CheckCircle2 size={15} />}
              {analysis.is_vague ? "Vague" : "Not vague"}
            </span>

            <span className={analysis.is_incomplete ? "quality-flag warning" : "quality-flag"}>
              {analysis.is_incomplete
                ? <AlertTriangle size={15} />
                : <CheckCircle2 size={15} />}
              {analysis.is_incomplete ? "Incomplete" : "Complete"}
            </span>

            <span className={analysis.is_duplicate ? "quality-flag warning" : "quality-flag"}>
              {analysis.is_duplicate
                ? <AlertTriangle size={15} />
                : <CheckCircle2 size={15} />}
              {analysis.is_duplicate ? "Possible duplicate" : "No duplicate detected"}
            </span>

            <span className={analysis.is_conflicting ? "quality-flag warning" : "quality-flag"}>
              {analysis.is_conflicting
                ? <AlertTriangle size={15} />
                : <CheckCircle2 size={15} />}
              {analysis.is_conflicting ? "Conflicting" : "No conflict detected"}
            </span>
          </div>

          {Array.isArray(analysis.issues) && analysis.issues.length > 0 && (
            <ul className="issue-list">
              {analysis.issues.map((issue: any, index: number) => (
                <li key={index}>
                  {typeof issue === "string" ? issue : JSON.stringify(issue)}
                </li>
              ))}
            </ul>
          )}
        </section>
      )}

      {showForm && isClient && (
        <section className="content-card">
          <div className="section-heading">
            <div>
              <h2>Submit a requirement</h2>
              <p className="muted">
                Describe what your software should do.
              </p>
            </div>

            <button
              className="icon-button"
              onClick={() => setShowForm(false)}
              title="Close form"
            >
              <X size={19} />
            </button>
          </div>

          <form className="project-form" onSubmit={submitRequirement}>
            <label>Requirement language</label>

            <select
              value={language}
              onChange={e => setLanguage(e.target.value)}
            >
              <option value="english">English</option>
              <option value="urdu">Urdu</option>
            </select>

            <label>Requirement description</label>

            <textarea
              value={description}
              onChange={e => setDescription(e.target.value)}
              placeholder="Describe your software requirement in detail..."
              rows={6}
              minLength={5}
              required
            />

            <button
              className="primary-button"
              type="submit"
              disabled={busy || !description.trim()}
            >
              {busy ? "Analyzing..." : "Submit and analyze"}
              <Sparkles size={17} />
            </button>
          </form>
        </section>
      )}

      <div className="stats-grid">
        <Stat
          icon={<FileText />}
          label="Total requirements"
          value={requirements.length}
        />

        <Stat
          icon={<Clock />}
          label="Pending"
          value={requirements.filter(r => r.status === "pending").length}
        />

        <Stat
          icon={<Activity />}
          label="Under review"
          value={requirements.filter(r => r.status === "under_review").length}
        />

        <Stat
          icon={<CheckCircle2 />}
          label="Approved"
          value={requirements.filter(r => r.status === "approved").length}
        />
      </div>

      <section className="content-card">
        <div className="section-heading">
          <div>
            <h2>All requirements</h2>
            <p className="muted">
              Review requirement submissions and their current status.
            </p>
          </div>

          {canManage && projectId && (
            <button
              className="primary-button"
              disabled={
                busy ||
                !requirements.some(r => r.status === "approved")
              }
              onClick={() => void generateProjectSRS()}
            >
              <Download size={17} />
              Generate Project IEEE SRS
            </button>
          )}
          <button
            className="icon-button"
            onClick={() => void loadRequirements()}
            title="Refresh requirements"
          >
            <RefreshCw size={18} />
          </button>
        </div>

        <div className="requirement-toolbar">
          <div className="search-box">
            <Search size={17} />

            <input
              value={search}
              onChange={e => setSearch(e.target.value)}
              placeholder="Search requirements..."
            />
          </div>

          <select
            value={filter}
            onChange={e => setFilter(e.target.value)}
          >
            <option value="all">All statuses</option>
            <option value="pending">Pending</option>
            <option value="under_review">Under review</option>
            <option value="approved">Approved</option>
            <option value="rejected">Rejected</option>
          </select>
        </div>

        {filteredRequirements.length ? (
          <div className="requirement-list">
            {filteredRequirements.map((r, index) => {
              const id = r.requirement_id || r._id || r.id || index;
              const qa = r.quality_analysis || {};

              return (
                <div className="requirement-row" key={id}>
                  <div className="project-symbol">
                    <FileText />
                  </div>

                  <div className="requirement-info">
                    <strong>
                      {r.description || "Untitled requirement"}
                    </strong>

                    <span>
                      {r.language || "Language not specified"}
                      {" Â· "}
                      {qa.requirement_type || "Unclassified"}
                    </span>
                  </div>

                  <span className={`status-pill status-${r.status || "pending"}`}>
                    {(r.status || "pending").replace("_", " ")}
                  </span>

                  <button
                    className="icon-button"
                    title="View details"
                    onClick={() => void viewRequirement(r)}
                  >
                    <Eye size={18} />
                  </button>
                </div>
              );
            })}
          </div>
        ) : (
          <div className="empty-state">
            <FileText size={30} />
            <strong>No requirements found</strong>
            <span>
              {search || filter !== "all"
                ? "Try changing your search or filter."
                : "Submitted requirements will appear here."}
            </span>
          </div>
        )}
      </section>

      {selected && (
        <div
          className="detail-overlay"
          onClick={() => setSelected(null)}
        >
          <section
            className="detail-panel"
            onClick={e => e.stopPropagation()}
          >
            <div className="section-heading">
              <div>
                <span className="eyebrow">REQUIREMENT DETAILS</span>
                <h2>Requirement review</h2>
              </div>

              <button
                className="icon-button"
                onClick={() => setSelected(null)}
              >
                <X size={20} />
              </button>
            </div>

            <div className="detail-content">
              <label>Description</label>
              <p>{selected.description || "No description available."}</p>

              <label>Language</label>
              <p>{selected.language || "Not specified"}</p>

              <label>Status</label>
              <p>
                <span className={`status-pill status-${selected.status || "pending"}`}>
                  {(selected.status || "pending").replace("_", " ")}
                </span>
              </p>

              <label>AI quality analysis</label>

              <div className="quality-flags">
                {[
                  ["is_vague", "Vague"],
                  ["is_incomplete", "Incomplete"],
                  ["is_duplicate", "Duplicate"],
                  ["is_conflicting", "Conflicting"],
                ].map(([key, label]) => (
                  <span
                    key={key}
                    className={quality[key] ? "quality-flag warning" : "quality-flag"}
                  >
                    {quality[key]
                      ? <AlertTriangle size={15} />
                      : <CheckCircle2 size={15} />}
                    {label}: {quality[key] ? "Yes" : "No"}
                  </span>
                ))}
              </div>

              {Array.isArray(quality.issues) && quality.issues.length > 0 && (
                <>
                  <label>Detected issues</label>
                  <ul className="issue-list">
                    {quality.issues.map((issue: any, index: number) => (
                      <li key={index}>
                        {typeof issue === "string"
                          ? issue
                          : JSON.stringify(issue)}
                      </li>
                    ))}
                  </ul>
                </>
              )}
            </div>

            {/* CLARIFICATION WORKFLOW */}

            <div className="detail-actions">
              <div className="section-heading">
                <div>
                  <h2>
                    <MessageSquare size={19} /> Clarification questions
                  </h2>
                  <p className="muted">
                    Resolve unclear or incomplete requirements.
                  </p>
                </div>
              </div>

              <div className="stats-grid">
                <Stat
                  icon={<Clock />}
                  label="Awaiting answers"
                  value={pendingCount}
                />

                <Stat
                  icon={<CheckCircle2 />}
                  label="Answered"
                  value={answeredCount}
                />
              </div>

              {isClient && (
                <button
                  className="primary-button full"
                  onClick={() => void generateClarifications()}
                  disabled={generatingClarifications || loadingClarifications}
                >
                  {generatingClarifications
                    ? "Generating questions..."
                    : "Generate AI clarification questions"}
                  <Sparkles size={17} />
                </button>
              )}

              <button
                className="secondary-button"
                onClick={() => void loadClarifications(selectedId)}
                disabled={loadingClarifications}
              >
                <RotateCw size={16} />
                {loadingClarifications ? "Refreshing..." : "Refresh questions"}
              </button>

              {loadingClarifications ? (
                <p className="muted">Loading clarification questions...</p>
              ) : clarifications.length ? (
                <div className="clarification-list">
                  {clarifications.map((item, index) => (
                    <div
                      className="content-card"
                      key={item.clarification_id}
                    >
                      <div className="section-heading">
                        <strong>Question {index + 1}</strong>

                        <span className={`status-pill ${
                          item.status === "answered"
                            ? "status-approved"
                            : "status-pending"
                        }`}>
                          {item.status}
                        </span>
                      </div>

                      <p>{item.question}</p>

                      {item.status === "answered" ? (
                        <div>
                          <label>Client's answer</label>
                          <p>{item.answer || "No answer recorded."}</p>
                        </div>
                      ) : isClient ? (
                        <div className="project-form">
                          <label>Your answer</label>

                          <textarea
                            rows={3}
                            value={answerInputs[item.clarification_id] || ""}
                            onChange={e =>
                              setAnswerInputs(previous => ({
                                ...previous,
                                [item.clarification_id]: e.target.value,
                              }))
                            }
                            placeholder="Enter your clarification..."
                          />

                          <button
                            className="primary-button"
                            disabled={
                              answeringId === item.clarification_id ||
                              !(answerInputs[item.clarification_id] || "").trim()
                            }
                            onClick={() =>
                              void submitAnswer(item.clarification_id)
                            }
                          >
                            {answeringId === item.clarification_id
                              ? "Submitting..."
                              : "Submit answer"}
                            <Send size={16} />
                          </button>
                        </div>
                      ) : (
                        <p className="muted">
                          Waiting for the client to provide an answer.
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              ) : (
                <div className="empty-state">
                  <MessageSquare size={28} />
                  <strong>No clarification questions</strong>
                  <span>
                    {canManage
                      ? "Generate questions to clarify this requirement."
                      : "No clarification questions have been generated yet."}
                  </span>
                </div>
              )}
            </div>

            {/* STATUS MANAGEMENT */}

            {user?.role === "administrator" && (
              <div className="detail-actions">
                <label>Update requirement status</label>

                <div className="detail-action-buttons">
                  <button
                    className="secondary-button"
                    disabled={busy || selected.status === "under_review"}
                    onClick={() =>
                      void updateStatus(selectedId, "under_review")
                    }
                  >
                    <Clock size={16} /> Review
                  </button>

                  <button
                    className="primary-button"
                    disabled={busy || selected.status === "approved"}
                    onClick={() =>
                      void updateStatus(selectedId, "approved")
                    }
                  >
                    <CheckCircle2 size={16} /> Approve
                  </button>

                  <button
                    className="secondary-button"
                    disabled={busy || selected.status === "rejected"}
                    onClick={() =>
                      void updateStatus(selectedId, "rejected")
                    }
                  >
                    Reject
                  </button>
                </div>

                {selected.status === "approved" && (
                  <button
                    className="primary-button full"
                    disabled={busy}
                    onClick={() => void generateSRS(selectedId)}
                  >
                    <Download size={17} />
                    {busy ? "Generating SRS..." : "Generate IEEE SRS"}
                  </button>
                )}
              </div>
            )}
          </section>
        </div>
      )}
    </>
  );
}

/* ========================= PLACEHOLDER PAGES ========================= */

function Placeholder({ title }: { title: string }) {
  return (
    <div className="welcome-row">
      <div>
        <span className="eyebrow">REQBRIDGE WORKSPACE</span>
        <h1>{title}</h1>
        <p className="muted">
          This workspace module is ready for implementation.
        </p>
      </div>
    </div>
  );
}

/* ========================= APPLICATION LAYOUT ========================= */

function Layout() {
  const { user, logout } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);
  const navigate = useNavigate();

  const links = [
    { to: "/", label: "Overview", icon: <LayoutDashboard /> },
    { to: "/projects", label: "Projects", icon: <FolderKanban /> },
    { to: "/requirements", label: "Requirements", icon: <FileText /> },
    { to: "/meetings", label: "Meetings", icon: <AudioLines /> },
    ...(user?.role === "administrator"
      ? [{ to: "/users", label: "User management", icon: <Users /> }]
      : []),
  ];

  function signOut() {
    logout();
    navigate("/login");
  }

  return (
    <div className="app-shell">
      {mobileOpen && (
        <div
          className="mobile-overlay"
          onClick={() => setMobileOpen(false)}
        />
      )}

      <aside className={`sidebar ${mobileOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <span className="brand-icon">R</span>
          <span>ReqBridge</span>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <nav>
          {links.map(link => (
            <NavLink
              end={link.to === "/"}
              to={link.to}
              key={link.to}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                `nav-link ${isActive ? "active" : ""}`
              }
            >
              {link.icon}
              <span>{link.label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <NavLink to="/settings" className="nav-link">
            <Settings />
            <span>Settings</span>
          </NavLink>

          <div className="profile">
            <div className="avatar">
              {user?.role === "administrator"
                ? "A"
                : user?.role === "business_analyst"
                  ? "B"
                  : "C"}
            </div>

            <div className="profile-info">
              <strong>{user?.full_name}</strong>
              <span>{user?.role?.replace("_", " ")}</span>
            </div>

            <button
              className="icon-button"
              onClick={signOut}
              title="Sign out"
            >
              <LogOut size={18} />
            </button>
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <button
            className="icon-button mobile-menu"
            onClick={() => setMobileOpen(!mobileOpen)}
          >
            {mobileOpen ? <X /> : <Menu />}
          </button>

          <div className="breadcrumb">
            Workspace <span>/</span> <strong>ReqBridge</strong>
          </div>

          <div className="topbar-actions">
            <span className="online-indicator">Ã¢â€”Â System online</span>
            <button className="icon-button" title="Notifications">
              <Bell size={19} />
            </button>
          </div>
        </header>

        <div className="page-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/projects" element={<Projects />} />
            <Route path="/requirements" element={<Requirements />} />
            <Route path="/meetings" element={<Placeholder title="Meetings" />} />
            <Route path="/users" element={<Placeholder title="User management" />} />
            <Route path="/settings" element={<Placeholder title="Settings" />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </div>
      </main>
    </div>
  );
}

/* ========================= ROUTES ========================= */

function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />

      <Route element={<ProtectedRoute />}>
        <Route path="/*" element={<Layout />} />
      </Route>
    </Routes>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  );
}
