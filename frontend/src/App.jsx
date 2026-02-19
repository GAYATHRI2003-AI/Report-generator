import React, { useState, useMemo, useEffect } from 'react';
import {
  LayoutDashboard, FileText, ClipboardList, Settings, Bell,
  Search, PlusCircle, Download, CheckCircle2, AlertCircle,
  Database, Users, Briefcase, Calendar, FolderCheck,
  Folder, CheckSquare, Heart, Mic, AlertTriangle,
  Zap, Brain, MessageSquare, Headphones, ShieldCheck, Map, TrendingUp
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { processWithAI } from './utils/aiProcessor';
import { generateMoMPDF, generatePSRPDF, generateGenericReportPDF } from './utils/pdfGenerator';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, AreaChart, Area, ComposedChart,
  BarChart, Bar, ReferenceLine, PieChart, Pie, Cell, ScatterChart, Scatter, Legend, Label
} from 'recharts';

// --- Complete 30-Member Personnel Directory ---
const personas = {
  "Sarah": { role: "Project Manager", team: "T-1003", id: "E-1769582067" },
  "Arjun": { role: "Backend Developer", team: "T-1004", id: "E-1769582068" },
  "David": { role: "UI/UX Designer", team: "T-1001", id: "E-1769582069" },
  "Priya": { role: "Data Scientist", team: "T-1001", id: "E-1769582070" },
  "Mark": { role: "Solutions Architect", team: "T-1002", id: "E-1769582071" },
  "Kevin": { role: "Analyst", team: "T-1002", id: "E-1769582072" },
  "James": { role: "Manager", team: "T-1002", id: "E-1769582073" },
  "Elena": { role: "Developer", team: "T-1004", id: "E-1769582074" },
  "Steven": { role: "Manager", team: "T-1002", id: "E-1769582075" },
  "Ryan": { role: "Developer", team: "T-1004", id: "E-1769582076" },
  "Chloe": { role: "Tester", team: "T-1004", id: "E-1769582077" },
  "Tom": { role: "Tester", team: "T-1002", id: "E-1769582078" },
  "Amara": { role: "Developer", team: "T-1004", id: "E-1769582079" },
  "Jessica": { role: "Analyst", team: "T-1004", id: "E-1769582080" },
  "Liam": { role: "Analyst", team: "T-1003", id: "E-1769582081" },
  "Maya": { role: "Designer", team: "T-1003", id: "E-1769582082" },
  "Fatima": { role: "Developer", team: "T-1001", id: "E-1769582083" },
  "Sophie": { role: "Tester", team: "T-1002", id: "E-1769582084" },
  "Daniel": { role: "Manager", team: "T-1001", id: "E-1769582085" },
  "Robert": { role: "Tester", team: "T-1003", id: "E-1769582086" },
  "Zoe": { role: "Tester", team: "T-1002", id: "E-1769582087" },
  "Victor": { role: "Manager", team: "T-1004", id: "E-1769582088" },
  "John Doe": { role: "Operator", team: "T-1004", id: "E-8888" },
  "Aisha": { role: "Engineer", team: "T-1001", id: "E-EX-1000" },
  "Felix": { role: "Analyst", team: "T-1002", id: "E-EX-1001" },
  "Grace": { role: "Designer", team: "T-1003", id: "E-EX-1002" },
  "Hugo": { role: "Lead", team: "T-1004", id: "E-EX-1003" },
  "Isabel": { role: "Architect", team: "T-1001", id: "E-EX-1004" },
  "Jack": { role: "Specialist", team: "T-1002", id: "E-EX-1005" },
  "Kira": { role: "Engineer", team: "T-1003", id: "E-EX-1006" },
};

// --- Sidebar Component ---
const Sidebar = ({ activeTab, setActiveTab }) => {
  const menuItems = [
    { id: 'dashboard', icon: LayoutDashboard, label: 'Dashboard' },
    { id: 'database', icon: Database, label: 'Database Viewer' },
    { type: 'header', label: 'Report Suites' },
    { id: 'daily', icon: ClipboardList, label: 'Daily Report' },
    { id: 'weekly', icon: Calendar, label: 'Weekly Report' },
    { id: 'monthly', icon: Calendar, label: 'Monthly Report' },
    { id: 'mom', icon: FileText, label: 'MoM Generator' },
    { id: 'psr', icon: Briefcase, label: 'Project Survey' },
    { type: 'header', label: 'Intelligence' },
    { id: 'briefing', icon: Headphones, label: 'Executive Briefing' },
    { id: 'chat', icon: MessageSquare, label: 'Archive Chat' },
    { id: 'conflicts', icon: ShieldCheck, label: 'Conflict Detector' },
    { id: 'export', icon: Download, label: 'Archive Hub' },
    { type: 'header', label: 'System' },
    { id: 'settings', icon: Settings, label: 'Settings' },
  ];

  return (
    <div className="sidebar">
      <div className="logo-container">
        <div className="logo-icon">
          <LayoutDashboard size={18} color="white" />
        </div>
        <span className="logo-text">SECRETARIAT.AI</span>
      </div>

      <nav className="nav-links">
        {menuItems.map((item, idx) => (
          item.type === 'header' ? (
            <div key={`head-${idx}`} className="nav-header" style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontWeight: 'bold', textTransform: 'uppercase', margin: '1.5rem 0 0.5rem 1rem' }}>
              {item.label}
            </div>
          ) : (
            <div
              key={item.id}
              className={`nav-item ${activeTab === item.id ? 'active' : ''}`}
              onClick={() => setActiveTab(item.id)}
            >
              <item.icon size={20} />
              <span>{item.label}</span>
            </div>
          )
        ))}
      </nav>

      <div className="sidebar-footer">
        <div className="user-avatar">
          <Settings size={16} color="var(--accent-primary)" />
        </div>
        <div>
          <div style={{ fontSize: '0.85rem', fontWeight: '600' }}>Executive Lead</div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Organization Root</div>
        </div>
      </div>
    </div>
  );
};

// --- Analytics Component ---
const MetricsDashboard = () => {
  const [individualData, setIndividualData] = useState([]);
  const [teamData, setTeamData] = useState([]);
  const [projectData, setProjectData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchMetrics = async () => {
      try {
        setLoading(true);
        const headers = { 'x-employee-id': 'E-1769582067' };
        const [indRes, teamRes, projRes] = await Promise.all([
          fetch('http://localhost:3100/api/stats/individual', { headers }),
          fetch('http://localhost:3100/api/stats/team', { headers }),
          fetch('http://localhost:3100/api/stats/projects-progress', { headers })
        ]);

        if (indRes.ok) setIndividualData(await indRes.json());
        if (teamRes.ok) setTeamData(await teamRes.json());
        if (projRes.ok) setProjectData(await projRes.json());
      } catch (error) {
        console.error("Error fetching metrics:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchMetrics();
  }, []);

  // Color palette
  const colors = ['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];

  if (loading) return <div style={{ padding: '2rem', textAlign: 'center', color: '#94a3b8' }}>Loading Metrics...</div>;

  return (
    <div style={{ padding: '0.5rem', height: '100%', overflowY: 'auto' }}>
      <h3 style={{ marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <TrendingUp size={18} /> Performance Analytics
      </h3>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
        {/* 1. Individual Performance */}
        <div style={{ background: '#f8fafc', padding: '1.5rem', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
          <h4 style={{ marginBottom: '1rem', fontSize: '0.9rem', color: '#334155' }}>Top 10 Contributors (Report Volume)</h4>
          <div style={{ height: '300px', width: '100%' }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={individualData} margin={{ top: 20, right: 30, left: 40, bottom: 65 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="name" angle={-45} textAnchor="end" height={60} fontSize={10} interval={0}>
                  <Label value="Individual Personnel" offset={-45} position="insideBottom" style={{ fontSize: '0.7rem', fill: '#64748b', fontWeight: 'bold' }} />
                </XAxis>
                <YAxis>
                  <Label value="Signals (Count)" angle={-90} position="insideLeft" style={{ fontSize: '0.7rem', fill: '#64748b', fontWeight: 'bold' }} />
                </YAxis>
                <Tooltip
                  contentStyle={{ background: '#fff', border: 'none', borderRadius: '8px', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)' }}
                  cursor={{ fill: 'rgba(99, 102, 241, 0.1)' }}
                />
                <Bar dataKey="report_count" fill="#6366f1" name="Reports" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* 2. Team Performance */}
        <div style={{ background: '#f8fafc', padding: '1.5rem', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
          <h4 style={{ marginBottom: '1rem', fontSize: '0.9rem', color: '#334155' }}>Team Output Velocity</h4>
          <div style={{ height: '300px', width: '100%' }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={teamData} layout="vertical" margin={{ top: 5, right: 30, left: 50, bottom: 25 }}>
                <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                <XAxis type="number">
                  <Label value="Cumulative Submissions" offset={-15} position="insideBottom" style={{ fontSize: '0.7rem', fill: '#64748b', fontWeight: 'bold' }} />
                </XAxis>
                <YAxis dataKey="team_name" type="category" width={120} fontSize={11}>
                  <Label value="Organization Teams" angle={-90} position="insideLeft" offset={-35} style={{ fontSize: '0.7rem', fill: '#64748b', fontWeight: 'bold' }} />
                </YAxis>
                <Tooltip
                  contentStyle={{ background: '#fff', border: 'none', borderRadius: '8px', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)' }}
                />
                <Bar dataKey="report_count" fill="#10b981" name="Reports" radius={[0, 4, 4, 0]} barSize={20} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* 3. Project Progress */}
        <div style={{ background: '#f8fafc', padding: '1.5rem', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
          <h4 style={{ marginBottom: '1rem', fontSize: '0.9rem', color: '#334155' }}>Project Pulse (Cumulative Reports)</h4>
          <div style={{ height: '350px', width: '100%' }}>
            <ResponsiveContainer width="100%" height="100%">
              <LineChart margin={{ top: 25, right: 30, left: 20, bottom: 25 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="report_date" allowDuplicatedCategory={false} fontSize={10} stroke="#94a3b8">
                  <Label value="Daily Organizational Timeline" offset={-15} position="insideBottom" style={{ fontSize: '0.7rem', fill: '#64748b', fontWeight: 'bold' }} />
                </XAxis>
                <YAxis stroke="#94a3b8">
                  <Label value="Cumulative Signals" angle={-90} position="insideLeft" style={{ fontSize: '0.7rem', fill: '#64748b', fontWeight: 'bold' }} />
                </YAxis>
                <Tooltip
                  contentStyle={{ background: '#fff', border: 'none', borderRadius: '8px', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)' }}
                />
                <Legend verticalAlign="top" height={36} />
                {projectData.map((project, index) => {
                  // Calculate cumulative for this line
                  let cumulative = 0;
                  const processedData = project.data.map(d => {
                    cumulative += d.daily_count;
                    return { ...d, cumulative };
                  });

                  return (
                    <Line
                      key={project.project_name}
                      data={processedData}
                      type="monotone"
                      dataKey="cumulative"
                      name={project.project_name}
                      stroke={colors[index % colors.length]}
                      strokeWidth={2}
                      dot={{ r: 3 }}
                      activeDot={{ r: 6 }}
                    />
                  );
                })}
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};

// --- Dashboard Component ---
const Dashboard = ({ selectedEmp, viewMode, empData, submissions, statsData, participationData, riskAnalysis, riskMatrixData }) => {
  const [selectedTeamReport, setSelectedTeamReport] = useState(null);
  const [activeTab, setActiveTab] = useState('repository'); // 'repository', 'actions', 'sentiment', 'meetings', 'risk', 'map', 'health'
  const [filterType, setFilterType] = useState('All');

  const handleDownloadPDF = () => {
    import('./utils/pdfGenerator').then(m => {
      m.generateIntelligencePDF({
        context: viewMode,
        subject: viewMode === 'individual' ? selectedEmp : `Team ${empData.team}`,
        team: empData.team,
        risk: riskAnalysis,
        stats: statsData,
        participation: participationData
      });
    });
  };

  // Drill-Down: Filter reports for the active team/person (Defensive against non-array state)
  const releventReports = useMemo(() => {
    if (!Array.isArray(submissions)) return [];
    if (viewMode === 'team') {
      return submissions.filter(s => s.report_type !== 'MoM').slice(0, 5);
    }
    return submissions.filter(s => JSON.stringify(s.content).includes(selectedEmp)).slice(0, 5);
  }, [submissions, viewMode, selectedEmp]);

  const performanceLabel = viewMode === 'individual' ? `${selectedEmp}'s Performance` : `Team ${empData.team} Performance`;

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="dashboard-view">
      <div className="view-header">
        <div>
          <h1>{performanceLabel}</h1>
          <p>{viewMode === 'individual' ? `Active role: ${empData.role}.` : `Collective metrics for ${empData.team}.`}</p>
        </div>
        <div style={{ display: 'flex', gap: '1rem' }}>
          <button className="btn-primary" onClick={handleDownloadPDF} style={{ background: 'var(--accent-secondary)', width: 'auto', padding: '0 1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Download size={16} /> Download Tactical PDF
          </button>
          <div className="glass-card" style={{ padding: '0.75rem 1.5rem', borderLeft: `4px solid ${riskAnalysis.color}` }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.2rem' }}>
              <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontWeight: 'bold' }}>STRATEGIC DELAY RISK</div>
              <span className="badge badge-blue" style={{ fontSize: '0.5rem', opacity: 0.7 }}>AI DRIVEN</span>
            </div>
            <div style={{ fontSize: '1.2rem', fontWeight: 'bold', color: riskAnalysis.color }}>
              {riskAnalysis.probability} {riskAnalysis.level}
            </div>
          </div>
        </div>
      </div>

      <div className="stats-grid">
        <div className="glass-card stat-card">
          <div className="label">Efficiency Rating</div>
          <div className="value">94.2%</div>
        </div>
        <div className="glass-card stat-card">
          <div className="label">Secure Mission Vault</div>
          <div className="value" style={{ color: 'var(--accent-secondary)' }}>ACTIVE</div>
        </div>
        <div className="glass-card stat-card">
          <div className="label">Strategic Risk</div>
          <div className="value" style={{ color: riskAnalysis.color }}>{riskAnalysis.count} Flags</div>
        </div>
      </div>

      <div className="lens-selector" style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.5rem', overflowX: 'auto', paddingBottom: '0.5rem' }}>
        {[
          { id: 'metrics', label: 'Organization Metrics', icon: TrendingUp },
          { id: 'repository', label: 'Document Repository', icon: Folder },
          { id: 'actions', label: 'Action & Decisions', icon: CheckSquare },
          { id: 'sentiment', label: 'Sentiment Hub', icon: Heart },
          { id: 'meetings', label: 'Meeting Analytics', icon: Mic },
          { id: 'risk', label: 'Risk & Blockers', icon: AlertTriangle },
          { id: 'map', label: 'Strategy Map', icon: Map },
          { id: 'health', label: 'Burnout Monitor', icon: Zap }
        ].map(l => (
          <button
            key={l.id}
            className={`view-btn ${activeTab === l.id ? 'active' : ''}`}
            onClick={() => setActiveTab(l.id)}
            style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.74rem', padding: '0.4rem 1rem', whiteSpace: 'nowrap' }}
          >
            <l.icon size={14} />
            {l.label}
          </button>
        ))}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 2fr) 1fr', gap: '1.5rem' }}>
        <div className="glass-card" style={{ minHeight: '500px', display: 'flex', flexDirection: 'column', flex: 1, padding: '2rem' }}>

          {activeTab === 'metrics' && <MetricsDashboard />}

          {activeTab === 'repository' && (
            <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                <h3 style={{ margin: 0, color: 'var(--text-main)' }}>Central Document Repository</h3>
                <div style={{ display: 'flex', gap: '0.5rem' }}>
                  {['All', 'MoM', 'Daily', 'Weekly', 'Monthly', 'Survey'].map(t => (
                    <button
                      key={t}
                      onClick={() => setFilterType(t)}
                      className={`filter-chip ${filterType === t ? 'active' : ''}`}
                      style={{
                        fontSize: '0.65rem', padding: '0.35rem 0.8rem', borderRadius: '100px',
                        background: filterType === t ? 'var(--accent-primary)' : 'rgba(0,0,0,0.04)',
                        color: filterType === t ? 'white' : 'var(--text-muted)', border: 'none',
                        cursor: 'pointer', transition: 'all 0.2s', fontWeight: '500'
                      }}>
                      {t}
                    </button>
                  ))}
                </div>
              </div>

              <div className="repo-grid" style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fill, minmax(220px, 1fr))',
                gap: '1.25rem',
                overflowY: 'auto',
                flex: 1,
                paddingRight: '0.5rem'
              }}>
                {(() => {
                  const filtered = (Array.isArray(submissions) ? submissions : []).filter(s => {
                    if (!s || !s.report_type) return false;
                    const type = s.report_type.toLowerCase();
                    const activeFilter = filterType.toLowerCase();
                    if (activeFilter === 'all') return true;
                    if (activeFilter === 'survey') return type === 'psr' || type === 'survey';
                    return type === activeFilter;
                  });

                  if (filtered.length > 0) {
                    return filtered.map(s => (
                      <motion.div
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        key={s.id}
                        className="glass-card document-card"
                        style={{
                          padding: '1.25rem',
                          background: 'rgba(255,255,255,0.03)',
                          border: '1px solid rgba(0,0,0,0.05)',
                          borderRadius: '16px',
                          display: 'flex',
                          flexDirection: 'column',
                          justifyContent: 'space-between'
                        }}
                      >
                        <div>
                          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
                            <div style={{
                              width: '32px', height: '32px', borderRadius: '8px',
                              background: 'rgba(99, 102, 241, 0.1)', display: 'flex',
                              alignItems: 'center', justifyContent: 'center'
                            }}>
                              <FileText size={18} color="var(--accent-primary)" />
                            </div>
                            <span className="badge" style={{ fontSize: '0.6rem', opacity: 0.6 }}>V1.0</span>
                          </div>
                          <div style={{ fontSize: '0.9rem', fontWeight: '600', marginBottom: '0.4rem', color: 'var(--text-main)', wordBreak: 'break-all' }}>{s.filename}</div>
                          <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                            <Calendar size={12} /> {s.timestamp?.split(' ')[0] || 'Unknown Date'}
                          </div>
                        </div>
                        <div style={{ display: 'flex', gap: '0.5rem', marginTop: '1.5rem' }}>
                          <a
                            href={s.url || '#'}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="view-btn"
                            style={{
                              flex: 1, padding: '0.4rem', fontSize: '0.7rem', borderRadius: '8px',
                              textDecoration: 'none', display: 'flex', alignItems: 'center', justifyContent: 'center'
                            }}
                          >
                            View PDF
                          </a>
                          <button className="view-btn" style={{ flex: 1, padding: '0.4rem', fontSize: '0.7rem', borderRadius: '8px', border: '1px solid #e2e8f0', background: 'transparent' }}>Audit</button>
                        </div>
                      </motion.div>
                    ));
                  }

                  return (
                    <div style={{ gridColumn: '1 / -1', textAlign: 'center', padding: '5rem 2rem', color: 'var(--text-muted)' }}>
                      <div style={{
                        width: '64px', height: '64px', borderRadius: '50%',
                        background: 'rgba(0,0,0,0.02)', display: 'flex',
                        alignItems: 'center', justifyContent: 'center', margin: '0 auto 1.5rem'
                      }}>
                        <Folder size={32} style={{ opacity: 0.3 }} />
                      </div>
                      <h4 style={{ margin: '0 0 0.5rem', color: 'var(--text-main)' }}>No documents found</h4>
                      <p style={{ fontSize: '0.85rem' }}>The {filterType !== 'All' ? filterType : ''} archive is currently empty for the selected context.</p>
                      <button
                        onClick={() => fetchSubmissions()}
                        className="btn-primary"
                        style={{ marginTop: '1.5rem', width: 'auto', padding: '0.5rem 1.5rem', fontSize: '0.8rem' }}
                      >
                        Refresh Repository
                      </button>
                    </div>
                  );
                })()}
              </div>
            </div>
          )}

          {activeTab === 'actions' && (
            <>
              <h3 style={{ marginBottom: '1.5rem' }}>Action Item & Decision Tracker</h3>
              <div style={{ marginBottom: '2rem' }}>
                <h4 style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '0.8rem' }}>Accountability Matrix</h4>
                <table style={{ width: '100%', fontSize: '0.8rem', borderCollapse: 'collapse' }}>
                  <thead>
                    <tr style={{ background: 'rgba(0,0,0,0.03)', textAlign: 'left' }}>
                      <th style={{ padding: '0.75rem' }}>Assignee</th>
                      <th style={{ padding: '0.75rem' }}>Task Directives</th>
                      <th style={{ padding: '0.75rem' }}>Deadline</th>
                      <th style={{ padding: '0.75rem' }}>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {[
                      { who: 'Sarah', task: 'Architecture Sync with DB Team', date: 'Feb 12', status: 'In Progress' },
                      { who: 'Mark', task: 'V3 Bridge Security Review', date: 'Feb 10', status: 'Pending' },
                      { who: 'Elena', task: 'Persona Engine Data Feed', date: 'Feb 08', status: 'Overdue', alert: true },
                    ].map((row, i) => (
                      <tr key={i} style={{ borderBottom: '1px solid rgba(0,0,0,0.03)' }}>
                        <td style={{ padding: '0.75rem', fontWeight: 'bold' }}>{row.who}</td>
                        <td style={{ padding: '0.75rem' }}>{row.task}</td>
                        <td style={{ padding: '0.75rem' }}>{row.date}</td>
                        <td style={{ padding: '0.75rem' }}>
                          <span style={{
                            padding: '0.2rem 0.5rem', borderRadius: '4px', fontSize: '0.65rem',
                            background: row.alert ? '#fee2e2' : '#f1f5f9',
                            color: row.alert ? '#ef4444' : '#64748b'
                          }}>{row.status}</span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                <div className="glass-card" style={{ padding: '1rem', borderLeft: '4px solid var(--accent-secondary)' }}>
                  <div style={{ fontSize: '0.7rem', color: 'var(--accent-secondary)', fontWeight: 'bold', marginBottom: '0.3rem' }}>JAN 28 DECISION</div>
                  <div style={{ fontSize: '0.85rem', fontWeight: '500' }}>Switched to SQLite with Bridge V3 for 100% Archival reliability.</div>
                </div>
                <div className="glass-card" style={{ padding: '1rem', borderLeft: '4px solid var(--accent-secondary)' }}>
                  <div style={{ fontSize: '0.7rem', color: 'var(--accent-secondary)', fontWeight: 'bold', marginBottom: '0.3rem' }}>JAN 30 DECISION</div>
                  <div style={{ fontSize: '0.85rem', fontWeight: '500' }}>Mandatory PDF export for all daily organizational signals.</div>
                </div>
              </div>
            </>
          )}

          {activeTab === 'sentiment' && (
            <>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
                <h3>Survey Insight & Sentiment Panel</h3>
                <div style={{ textAlign: 'right' }}>
                  <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>NET PROMOTER SCORE</div>
                  <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: 'var(--accent-primary)' }}>+72</div>
                </div>
              </div>
              <div style={{ height: '220px', marginBottom: '2rem' }}>
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={statsData} margin={{ bottom: 20 }}>
                    <XAxis dataKey="name" stroke="#94a3b8" fontSize={10}>
                      <Label value="Temporal Cycles" offset={-15} position="insideBottom" style={{ fontSize: '0.6rem', fill: '#94a3b8' }} />
                    </XAxis>
                    <YAxis stroke="#94a3b8" fontSize={10}>
                      <Label value="Sentiment %" angle={-90} position="insideLeft" style={{ fontSize: '0.6rem', fill: '#94a3b8' }} />
                    </YAxis>
                    <Tooltip />
                    <Area type="monotone" dataKey="sentiment" stroke="#8b5cf6" fill="#8b5cf622" name="Team Health Index" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
                <div>
                  <h4 style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '0.8rem' }}>Keyword Cloud</h4>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                    {['Scalability', 'Archiving', 'Bridge', 'Latency', 'Mission Vault', 'Automation'].map(w => (
                      <span key={w} style={{ fontSize: '0.9rem', color: 'var(--accent-primary)', background: 'rgba(0,0,0,0.05)', padding: '0.2rem 0.5rem', borderRadius: '4px' }}>{w}</span>
                    ))}
                  </div>
                </div>
                <div style={{ background: 'rgba(0,0,0,0.02)', padding: '1rem', borderRadius: '12px' }}>
                  <p style={{ fontSize: '0.8rem', fontStyle: 'italic', marginBottom: '0.5rem' }}>"Bridge V3 reduced manual entry time."</p>
                  <p style={{ fontSize: '0.8rem', fontStyle: 'italic' }}>"Worried about Feb 12 deadline."</p>
                </div>
              </div>
            </>
          )}

          {activeTab === 'meetings' && (
            <>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
                <h3>Meeting Analytics</h3>
                <div className="glass-card" style={{ padding: '0.5rem 1rem' }}>
                  <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }}>EFFICIENCY</div>
                  <div style={{ fontSize: '1.1rem', fontWeight: 'bold' }}>88%</div>
                </div>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
                <div style={{ height: '220px' }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie data={participationData} innerRadius={50} outerRadius={70} dataKey="value">
                        {participationData.map((e, i) => <Cell key={i} fill={['#6366f1', '#10b981', '#f59e0b', '#f43f5e'][i % 4]} />)}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
                <div style={{ height: '220px' }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={statsData} layout="vertical" margin={{ left: 20, bottom: 20, right: 20 }}>
                      <XAxis type="number" hide />
                      <YAxis dataKey="name" type="category" width={40} fontSize={10}>
                        <Label value="Work Dist." angle={-90} position="insideLeft" offset={-15} style={{ fontSize: '0.6rem', fill: '#94a3b8' }} />
                      </YAxis>
                      <Tooltip />
                      <Bar dataKey="planning" stackId="a" fill="#6366f1" />
                      <Bar dataKey="dev" stackId="a" fill="#10b981" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </>
          )}

          {activeTab === 'risk' && (
            <>
              <h3>Risk & Blocker Matrix</h3>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', marginTop: '1rem' }}>
                <div>
                  <h4 style={{ fontSize: '0.8rem', color: '#ef4444', marginBottom: '1rem' }}>Active Blockers</h4>
                  {[{ t: "Sarah approval needed", p: "Critical" }, { t: "Bridge latency", p: "High" }].map((b, i) => (
                    <div key={i} style={{ padding: '1rem', borderLeft: '4px solid #ef4444', background: '#ef444405', marginBottom: '0.5rem' }}>
                      <div style={{ fontSize: '0.6rem', fontWeight: 'bold', color: '#ef4444' }}>{b.p}</div>
                      <p style={{ fontSize: '0.8rem', margin: '0.2rem 0 0' }}>{b.t}</p>
                    </div>
                  ))}
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                  <div className="glass-card" style={{ borderLeft: '4px solid #f59e0b', padding: '1rem' }}>
                    <div style={{ fontWeight: 'bold', fontSize: '0.8rem' }}>Timeline: AMBER</div>
                  </div>
                  <div className="glass-card" style={{ borderLeft: '4px solid #ef4444', padding: '1rem' }}>
                    <div style={{ fontWeight: 'bold', fontSize: '0.8rem' }}>Infrastructure: RED</div>
                    <p style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '0.5rem' }}>ASREngine latency exceeding 400ms.</p>
                  </div>
                </div>
              </div>
            </>
          )}

          {activeTab === 'map' && (
            <div style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                <h3 style={{ margin: 0 }}>Project Topology: Strategy Map</h3>
                <div style={{ display: 'flex', gap: '0.5rem' }}>
                  <span className="badge badge-blue">ACTIVE MAPPING</span>
                </div>
              </div>
              <div style={{ flex: 1, position: 'relative', background: 'rgba(0,0,0,0.02)', borderRadius: '16px', border: '1px dashed rgba(0,0,0,0.1)', overflow: 'hidden' }}>
                {/* Visual Topology Representation */}
                <div style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%', opacity: 0.1, background: 'radial-gradient(circle at 50% 50%, #3b82f6 0%, transparent 70%)' }}></div>
                <div style={{ padding: '2rem', display: 'flex', flexDirection: 'column', gap: '3rem', position: 'relative', zIndex: 1 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-around', alignItems: 'center' }}>
                    <div className="glass-card" style={{ width: '120px', textAlign: 'center', padding: '1rem', border: '2px solid #3b82f6' }}>
                      <Briefcase size={20} color="#3b82f6" style={{ marginBottom: '0.5rem', margin: '0 auto' }} />
                      <div style={{ fontSize: '0.7rem', fontWeight: 'bold' }}>Core Bridge</div>
                    </div>
                    <div style={{ height: '2px', width: '100px', background: 'linear-gradient(to right, #3b82f6, #10b981)' }}></div>
                    <div className="glass-card" style={{ width: '120px', textAlign: 'center', padding: '1rem', border: '2px solid #10b981' }}>
                      <Database size={20} color="#10b981" style={{ marginBottom: '0.5rem', margin: '0 auto' }} />
                      <div style={{ fontSize: '0.7rem', fontWeight: 'bold' }}>Mission Vault</div>
                    </div>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'center', gap: '4rem' }}>
                    <div className="glass-card" style={{ width: '120px', textAlign: 'center', padding: '1rem', border: '2px dashed #f59e0b' }}>
                      <AlertCircle size={20} color="#f59e0b" style={{ marginBottom: '0.5rem', margin: '0 auto' }} />
                      <div style={{ fontSize: '0.7rem' }}>Jira Connector</div>
                    </div>
                    <div className="glass-card" style={{ width: '120px', textAlign: 'center', padding: '1rem', border: '2px solid #ef4444' }}>
                      <Users size={20} color="#ef4444" style={{ marginBottom: '0.5rem', margin: '0 auto' }} />
                      <div style={{ fontSize: '0.7rem' }}>ASREngine</div>
                    </div>
                  </div>
                  <p style={{ color: '#64748b', fontSize: '0.75rem', textAlign: 'center', fontStyle: 'italic', marginTop: '1rem' }}>
                    Strategic links established between internal modules. Critical path depends on ASREngine stabilization.
                  </p>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'health' && (
            <div style={{ display: 'flex', flexDirection: 'column', height: '100%', minHeight: '500px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                <h3 style={{ margin: 0 }}>Predictive Burnout Monitor</h3>
                <span className="badge badge-green">OPTIMIZED</span>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
                <div className="glass-card" style={{ background: '#f8fafc' }}>
                  <div style={{ fontSize: '0.75rem', fontWeight: 'bold', color: 'var(--text-muted)', marginBottom: '1rem' }}>ENERGY SCORE TRAJECTORY</div>
                  <ResponsiveContainer width="100%" height={150}>
                    <AreaChart data={[
                      { day: 'Mon', score: 90 }, { day: 'Tue', score: 85 }, { day: 'Wed', score: 70 },
                      { day: 'Thu', score: 65 }, { day: 'Fri', score: 80 }
                    ]} margin={{ bottom: 20, left: 10 }}>
                      <Area type="monotone" dataKey="score" stroke="#3b82f6" fill="#3b82f6" fillOpacity={0.1} />
                      <XAxis dataKey="day" stroke="#94a3b8" fontSize={10}>
                        <Label value="Work Week" offset={-15} position="insideBottom" style={{ fontSize: '0.6rem', fill: '#94a3b8' }} />
                      </XAxis>
                      <YAxis domain={[0, 100]} stroke="#94a3b8" fontSize={10}>
                        <Label value="Energy %" angle={-90} position="insideLeft" style={{ fontSize: '0.6rem', fill: '#94a3b8' }} />
                      </YAxis>
                    </AreaChart>
                  </ResponsiveContainer>
                  <p style={{ marginTop: '1rem', fontSize: '0.7rem', color: '#1e293b' }}>
                    <strong>Insight:</strong> Mid-week slump detected. Suggest 25-minute "Async Zone" on Thursday mornings.
                  </p>
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                  <div className="glass-card" style={{ borderLeft: '4px solid #10b981', padding: '1rem' }}>
                    <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>TEAM COLLABORATION LUSTRE</div>
                    <div style={{ fontSize: '1.2rem', fontWeight: 'bold', color: '#10b981' }}>EXCEPTIONAL</div>
                  </div>
                  <div className="glass-card" style={{ borderLeft: '4px solid #f59e0b', padding: '1rem' }}>
                    <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>RECHARGE SIGNAL</div>
                    <div style={{ fontSize: '1.2rem', fontWeight: 'bold', color: '#f59e0b' }}>3 DAYS TO OPTIMAL</div>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          <div className="glass-card" style={{ borderColor: riskAnalysis.color, background: `${riskAnalysis.color}05` }}>
            <h3 style={{ marginBottom: '1rem', fontSize: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <AlertCircle size={16} color={riskAnalysis.color} />
              Strategic Mitigation Center
            </h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
              {riskAnalysis.solutions.map((sol, i) => (
                <div key={i} style={{ display: 'flex', gap: '0.75rem', fontSize: '0.82rem', color: '#1e293b', lineHeight: '1.4' }}>
                  <div style={{ marginTop: '0.3rem', minWidth: '6px', height: '6px', borderRadius: '50%', background: riskAnalysis.color }}></div>
                  <span>{sol}</span>
                </div>
              ))}
            </div>
            <button className="btn-primary" style={{ width: '100%', marginTop: '1.5rem', background: riskAnalysis.color, border: 'none', boxShadow: `0 4px 12px ${riskAnalysis.color}33` }}>
              Apply Strategic Override
            </button>
          </div>

          <div className="glass-card">
            <h3 style={{ marginBottom: '1rem', fontSize: '1rem' }}>AI Command History</h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
              {releventReports.length > 0 ? releventReports.map(report => (
                <div
                  key={report.id}
                  className="drill-down-item"
                  style={{
                    padding: '1rem',
                    borderRadius: '12px',
                    background: 'rgba(255,255,255,0.03)',
                    border: '1px solid rgba(0,0,0,0.05)',
                    cursor: 'pointer',
                    transition: 'all 0.2s'
                  }}
                  onClick={() => setSelectedTeamReport(report)}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                    <span className={`badge ${report.report_type === 'Survey' ? 'badge-blue' : 'badge-green'}`} style={{ fontSize: '0.65rem' }}>{report.report_type}</span>
                    <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>{report.timestamp.split(' ')[0]}</span>
                  </div>
                  <div style={{ fontSize: '0.85rem', fontWeight: '500' }}>{report.filename}</div>
                </div>
              )) : (
                <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', textAlign: 'center', marginTop: '2rem' }}>No archived signals for this view.</p>
              )}
            </div>
          </div>
        </div>
      </div>

      <AnimatePresence>
        {selectedTeamReport && (
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.95 }}
            style={{
              position: 'fixed', top: '10%', left: '25%', right: '10%', bottom: '10%',
              background: 'white', zIndex: 1000, borderRadius: '24px', padding: '2.5rem',
              boxShadow: '0 25px 50px -12px rgba(0,0,0,0.5)', overflowY: 'auto',
              color: '#1e293b', border: '1px solid #e2e8f0'
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
              <h2>Deep Report Audit: #{selectedTeamReport.id}</h2>
              <button
                className="view-btn"
                onClick={() => setSelectedTeamReport(null)}
                style={{ background: '#f1f5f9', color: '#1e293b' }}
              >Close Analysis</button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '2rem' }}>
              <div className="glass-card" style={{ background: '#f8fafc', borderColor: '#e2e8f0' }}>
                <label style={{ fontSize: '0.7rem', fontWeight: 'bold', color: 'var(--accent-primary)' }}>METADATA</label>
                <p style={{ margin: '0.5rem 0' }}><strong>Type:</strong> {selectedTeamReport.report_type}</p>
                <p style={{ margin: '0.5rem 0' }}><strong>Archived:</strong> {selectedTeamReport.timestamp}</p>
                <p style={{ margin: '0.5rem 0' }}><strong>Original ID:</strong> {selectedTeamReport.id}</p>
              </div>
              <div className="glass-card" style={{ background: '#f8fafc', borderColor: '#e2e8f0' }}>
                <label style={{ fontSize: '0.7rem', fontWeight: 'bold', color: 'var(--accent-primary)' }}>RAW PERSISTED CONTENT</label>
                <div style={{ marginTop: '1rem', whiteSpace: 'pre-wrap', lineHeight: '1.6', fontSize: '0.8rem' }}>
                  {JSON.stringify(selectedTeamReport.content, null, 2)}
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div >
  );
};

// --- Mock Transcripts from Database ---
const TRANSCRIPTS_MOCK = {
  "day_1": "Opening Day 1: Project Kickoff. Discussion on roadmap and backend repo. 17 test cases are passed out of 27. Acuracy is found to be 76.32%",
  "day_2": "Architecture Deep Dive. Focusing on microservices and scalability. Team agreed to use Docker.",
  "day_3": "Database Dilemma. Discussion on SQL vs NoSQL. Latency is found to be 120ms.",
  "day_4": "Technical Debt discussion. Refactoring required for the legacy auth module.",
  "day_5": "Deadline Shift meeting. Milestone 2 moved to next week due to API delays."
};

// --- Generic Status Report Component ---
const GenericReportGenerator = ({ type, empData, settings }) => {
  const [source, setSource] = useState('user'); // 'user' or 'database'
  const [dbDay, setDbDay] = useState('day_1');
  const [reportData, setReportData] = useState({
    date: new Date().toISOString().split('T')[0],
    achievements: '',
    upcoming: '',
    blockers: '',
    risks: ''
  });
  const [isSaving, setIsSaving] = useState(false);

  const handleSourceToggle = (newSource) => {
    setSource(newSource);
    if (newSource === 'database') {
      const text = TRANSCRIPTS_MOCK[dbDay];
      const processed = processWithAI(text, settings.highNuanceAI);
      setReportData({
        ...reportData,
        achievements: processed.summary,
        upcoming: processed.actionItems.map(a => a.task).join(". "),
        blockers: processed.flags.join(". "),
        risks: settings.highNuanceAI ? "Deep risk analysis indicates potential architectural debt." : "Potential performance bottleneck detected."
      });
    }
  };

  const handleGenerate = () => {
    setIsSaving(true);
    generateGenericReportPDF({
      type,
      metadata: { employeeName: empData.name, team: empData.team, date: reportData.date },
      content: {
        'Key Achievements': reportData.achievements,
        'Upcoming Objectives': reportData.upcoming,
        'Blockers & Impediments': reportData.blockers,
        'Risk Assessment': reportData.risks
      }
    });

    setTimeout(() => {
      setIsSaving(false);
    }, 1000);
  };

  return (
    <motion.div initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }}>
      <div className="view-header">
        <div>
          <h1>{type} Status Report</h1>
          <p>Personnel: <strong>{empData.name} ({empData.id})</strong></p>
        </div>
        <div className="view-selector" style={{ margin: 0 }}>
          <button className={`view-btn ${source === 'user' ? 'active' : ''}`} onClick={() => handleSourceToggle('user')}>User Input</button>
          <button className={`view-btn ${source === 'database' ? 'active' : ''}`} onClick={() => handleSourceToggle('database')}>Database Audio</button>
        </div>
      </div>

      <div className="glass-card" style={{ maxWidth: '850px' }}>
        {source === 'database' && (
          <div className="input-group" style={{ marginBottom: '1.5rem', padding: '1rem', background: 'rgba(37, 99, 235, 0.05)', borderRadius: '12px' }}>
            <label style={{ color: 'var(--accent-primary)', fontWeight: 'bold' }}>Select Audio Clip from Database</label>
            <select value={dbDay} onChange={e => { setDbDay(e.target.value); if (source === 'database') handleSourceToggle('database'); }} style={{ width: '100%', marginTop: '0.5rem' }}>
              <option value="day_1">Day 1: Project Kickoff Audio</option>
              <option value="day_2">Day 2: Architecture Sync Audio</option>
              <option value="day_3">Day 3: Database Sync Audio</option>
              <option value="day_4">Day 4: Technical Debt Audio</option>
              <option value="day_5">Day 5: Sprint Planning Audio</option>
            </select>
          </div>
        )}

        <div className="input-group">
          <label>Effective Date</label>
          <input type="date" value={reportData.date} onChange={e => setReportData({ ...reportData, date: e.target.value })} />
        </div>
        <div className="input-group">
          <label>Achievements</label>
          <textarea rows="3" value={reportData.achievements} onChange={e => setReportData({ ...reportData, achievements: e.target.value })}></textarea>
        </div>
        <div className="input-group">
          <label>Future Objectives</label>
          <textarea rows="3" value={reportData.upcoming} onChange={e => setReportData({ ...reportData, upcoming: e.target.value })}></textarea>
        </div>
        <div className="input-group" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
          <div>
            <label>Blockers</label>
            <textarea rows="3" value={reportData.blockers} onChange={e => setReportData({ ...reportData, blockers: e.target.value })}></textarea>
          </div>
          <div>
            <label>Risks</label>
            <textarea rows="3" value={reportData.risks} onChange={e => setReportData({ ...reportData, risks: e.target.value })}></textarea>
          </div>
        </div>
        <button
          className="btn-primary"
          onClick={handleGenerate}
          disabled={isSaving}
          style={{ width: '100%', marginTop: '1rem' }}
        >
          {isSaving ? 'Processing...' : `Generate & Save to /reports`}
        </button>
      </div>
    </motion.div>
  );
};

// --- Database Viewer Component (Dynamic) ---
const DatabaseViewer = ({ submissions, refreshSubmissions }) => {
  const [activeTable, setActiveTable] = useState('employees');
  const [realEmployees, setRealEmployees] = useState([]);
  const [realTeams, setRealTeams] = useState([]);
  const [realProjects, setRealProjects] = useState([]);
  const [loading, setLoading] = useState(true);

  // Fetch Real Data from Server
  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        // Fetch Employees
        const headers = { 'x-employee-id': 'E-1769582067' };
        const empRes = await fetch('http://localhost:3100/api/employees', { headers });
        if (empRes.ok) {
          const empData = await empRes.json();

          // Deduplicate and aggregate projects
          const uniqueEmps = {};
          empData.forEach(e => {
            if (!uniqueEmps[e.emp_id]) {
              uniqueEmps[e.emp_id] = {
                id: e.emp_id,
                name: e.name,
                role: e.designation || 'Staff',
                team: e.team_name || 'Unassigned',
                project: e.project_name ? [e.project_name] : [],
                status: e.status || 'Active'
              };
            } else {
              if (e.project_name && !uniqueEmps[e.emp_id].project.includes(e.project_name)) {
                uniqueEmps[e.emp_id].project.push(e.project_name);
              }
            }
          });

          // Convert back to array and format project string
          setRealEmployees(Object.values(uniqueEmps).map(e => ({
            ...e,
            project: e.project.length > 0 ? e.project.join(", ") : "None"
          })));
        }

        // Fetch Teams
        const teamRes = await fetch('http://localhost:3100/api/teams', { headers });
        if (teamRes.ok) {
          const teamData = await teamRes.json();
          setRealTeams(teamData.map(t => ({
            id: t.team_id,
            name: t.team_name,
            department: t.department,
            created: t.created_date
          })));
        }

        // Fetch Projects
        const projRes = await fetch('http://localhost:3100/api/projects', { headers });
        if (projRes.ok) {
          const projData = await projRes.json();
          setRealProjects(projData.map(p => ({
            id: p.project_id,
            name: p.project_name,
            status: p.status,
            priority: p.priority
          })));
        }
      } catch (err) {
        console.error("Failed to load organization data:", err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  // Request fresh submission data if the user selects the submissions tab
  React.useEffect(() => {
    if (activeTable === 'submissions') {
      refreshSubmissions();
    }
  }, [activeTable, refreshSubmissions]);

  const tables = {
    employees: realEmployees,
    teams: realTeams,
    projects: realProjects
  };

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <div className="view-header">
        <div>
          <h1>Organization Database</h1>
          <p>Real-time view of personnel and archived report submissions.</p>
        </div>
      </div>

      <div className="view-selector" style={{ marginBottom: '1.5rem', width: 'fit-content' }}>
        <button className={`view-btn ${activeTable === 'employees' ? 'active' : ''}`} onClick={() => setActiveTable('employees')}>Employees ({realEmployees.length})</button>
        <button className={`view-btn ${activeTable === 'teams' ? 'active' : ''}`} onClick={() => setActiveTable('teams')}>Teams ({realTeams.length})</button>
        <button className={`view-btn ${activeTable === 'projects' ? 'active' : ''}`} onClick={() => setActiveTable('projects')}>Projects ({realProjects.length})</button>
        <button className={`view-btn ${activeTable === 'submissions' ? 'active' : ''}`} style={{ borderColor: 'var(--accent-primary)', color: 'var(--accent-primary)' }} onClick={() => setActiveTable('submissions')}>Live Submissions</button>
      </div>

      <div className="glass-card table-container" style={{ maxHeight: '600px', overflowY: 'auto' }}>
        {loading && activeTable !== 'submissions' ? (
          <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>Loading Organization Data...</div>
        ) : activeTable === 'submissions' ? (
          submissions.length > 0 ? (
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Type</th>
                  <th>Filename</th>
                  <th>Timestamp</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {submissions.map((sub) => (
                  <tr key={sub.id}>
                    <td>#{sub.id}</td>
                    <td><span className="badge badge-blue">{sub.report_type}</span></td>
                    <td style={{ fontSize: '0.85rem' }}>{sub.filename}</td>
                    <td style={{ color: 'var(--text-muted)' }}>{sub.timestamp}</td>
                    <td style={{ color: 'var(--accent-secondary)', fontWeight: 'bold' }}>Archived</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <div style={{ padding: '2rem', textAlign: 'center' }}>
              <p style={{ color: 'var(--text-muted)' }}>No live submissions found. Generate a report to see it here.</p>
            </div>
          )
        ) : (
          <table>
            <thead style={{ position: 'sticky', top: 0, zIndex: 10 }}>
              <tr>
                {tables[activeTable].length > 0 && Object.keys(tables[activeTable][0]).map(key => (
                  <th key={key} style={{ textTransform: 'uppercase', fontSize: '0.7rem' }}>{key}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {tables[activeTable].map((row, i) => (
                <tr key={i}>
                  {Object.values(row).map((val, j) => <td key={j}>{val}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </motion.div>
  );
};

// --- MoM Generator Component ---
const MoMGenerator = ({ empData, settings }) => {
  const [source, setSource] = useState('user');
  const [dbDay, setDbDay] = useState('day_1');
  const [inputText, setInputText] = useState('');
  const [projectData, setProjectData] = useState({ projectName: '', date: new Date().toISOString().split('T')[0], time: '10:00 AM', venue: 'Virtual' });
  const [processed, setProcessed] = useState(null);

  const handleSourceToggle = (newSource) => {
    setSource(newSource);
    if (newSource === 'database') {
      setInputText(TRANSCRIPTS_MOCK[dbDay]);
    }
  };

  const handleProcess = () => {
    const aiResults = processWithAI(inputText, settings.highNuanceAI);
    setProcessed({ metadata: projectData, ...aiResults });
  };

  const handleSave = () => {
    generateMoMPDF(processed);
  };

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <div className="view-header">
        <h1>MoM Intelligence</h1>
        <div className="view-selector" style={{ margin: 0 }}>
          <button className={`view-btn ${source === 'user' ? 'active' : ''}`} onClick={() => handleSourceToggle('user')}>Manual Notes</button>
          <button className={`view-btn ${source === 'database' ? 'active' : ''}`} onClick={() => handleSourceToggle('database')}>Database Audio</button>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.25fr', gap: '2rem' }}>
        <div className="glass-card">
          {source === 'database' && (
            <div className="input-group" style={{ marginBottom: '1.5rem', padding: '1rem', background: 'rgba(37, 99, 235, 0.05)', borderRadius: '12px' }}>
              <label style={{ color: 'var(--accent-primary)', fontWeight: 'bold' }}>Database Audio File</label>
              <select value={dbDay} onChange={e => { setDbDay(e.target.value); setInputText(TRANSCRIPTS_MOCK[e.target.value]); }} style={{ width: '100%', marginTop: '0.5rem' }}>
                <option value="day_1">Day 1 Kickoff Metadata</option>
                <option value="day_2">Day 2 Architecture Audit</option>
                <option value="day_3">Day 3 Database Review</option>
              </select>
            </div>
          )}
          <label>Notes Transcription</label>
          <textarea rows="12" value={inputText} onChange={e => setInputText(e.target.value)} placeholder="Paste transcription..."></textarea>
          <button className="btn-primary" style={{ width: '100%', marginTop: '1rem' }} onClick={handleProcess}>Synthesize Notes</button>
        </div>
        <div className="glass-card">
          {processed ? (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                <h3 style={{ margin: 0 }}>Analysis Results</h3>
                <button className="btn-primary" onClick={handleSave} style={{ padding: '0.5rem 1rem' }}><Download size={16} /> Export PDF</button>
              </div>
              <div className="results-preview">
                <div style={{ marginBottom: '1rem', paddingBottom: '1rem', borderBottom: '1px solid #eee' }}>
                  <label style={{ fontSize: '0.75rem', color: 'var(--accent-primary)', fontWeight: 'bold' }}>AUTO-CORRECTED SUMMARY</label>
                  <p style={{ marginTop: '0.5rem', fontSize: '0.95rem', lineHeight: '1.5' }}>{processed.summary}</p>
                </div>
                <div>
                  <label style={{ fontSize: '0.75rem', color: 'var(--accent-primary)', fontWeight: 'bold' }}>DECISIONS & DIRECTIVES</label>
                  <ul style={{ paddingLeft: '1.2rem', marginTop: '0.5rem' }}>
                    {processed.decisions.map((d, i) => <li key={i} style={{ marginBottom: '0.3rem' }}>{d}</li>)}
                  </ul>
                </div>
              </div>
            </div>
          ) : (
            <div style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)' }}>
              <div style={{ textAlign: 'center' }}>
                <PlusCircle size={40} style={{ margin: '0 auto 1rem', opacity: 0.2 }} />
                <p>Enter notes and click synthesize<br />to generate report preview.</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </motion.div>
  );
};

// --- PSR Component ---
const ProjectSurvey = () => {
  const [surveyData] = useState({
    title: 'Bi-Weekly Pulse',
    summary: 'Current team sentiment reveals high engagement but documentation fatigue.',
    swot: { strengths: 'Speed', weaknesses: 'Docs', opportunities: 'AI Automations', threats: 'Burnout' },
    score: 88
  });

  const handleExport = () => {
    generatePSRPDF(surveyData);
    alert('PSR Report archived in /reports.');
  };

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <div className="view-header">
        <h1>Project Survey (PSR)</h1>
        <button className="btn-primary" onClick={handleExport}><Download size={16} /> Export to /reports</button>
      </div>
      <div className="glass-card">
        <h3>Pulse Index: {surveyData.score}%</h3>
        <p>{surveyData.summary}</p>
      </div>
    </motion.div>
  );
};

// --- App Root ---
function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [selectedEmp, setSelectedEmp] = useState('Sarah');
  const [viewMode, setViewMode] = useState('individual');
  const [submissions, setSubmissions] = useState([]);
  const [settings, setSettings] = useState({
    highNuanceAI: true,
    encryptedStorage: true,
    multiNodeSync: false
  });

  const fetchSubmissions = () => {
    // RESOLVED: Blank screen crash by adding Auth headers and error handling
    fetch('http://localhost:3100/submissions', {
      headers: { 'x-employee-id': 'E-1769582067' } // Authenticating as Executive Lead (Sarah)
    })
      .then(res => {
        if (!res.ok) throw new Error(`Auth/Server error: ${res.status}`);
        return res.json();
      })
      .then(data => {
        if (Array.isArray(data)) setSubmissions(data);
        else setSubmissions([]);
      })
      .catch(err => {
        console.error("Sync failed", err);
        setSubmissions([]); // Keep it as an array to prevent .filter() crashes
      });
  };

  const statsData = [
    { name: 'Day 1', actual: 65, target: 70, efficiency: 92, actionItems: 4, sentiment: 70, budget: 1000, planning: 40, dev: 50, debt: 10 },
    { name: 'Day 5', actual: 78, target: 75, efficiency: 94, actionItems: 12, sentiment: 65, budget: 2500, planning: 20, dev: 70, debt: 10 },
    { name: 'Day 10', actual: 72, target: 80, efficiency: 91, actionItems: 8, sentiment: 85, budget: 5200, planning: 10, dev: 60, debt: 30 },
    { name: 'Day 15', actual: 85, target: 85, efficiency: 95, actionItems: 15, sentiment: 75, budget: 7800, planning: 15, dev: 65, debt: 20 },
    { name: 'Day 20', actual: 92, target: 88, efficiency: 97, actionItems: 6, sentiment: 90, budget: 9500, planning: 10, dev: 80, debt: 10 },
  ];

  const participationData = [
    { name: 'Sarah', value: 35 },
    { name: 'Mark', value: 25 },
    { name: 'Elena', value: 20 },
    { name: 'Arjun', value: 20 },
  ];

  const riskMatrixData = [
    { x: 20, y: 80, z: 200, name: 'Security Patch' },
    { x: 50, y: 40, z: 100, name: 'DB Migration' },
    { x: 80, y: 90, z: 300, name: 'Cloud Outage' },
    { x: 30, y: 20, z: 50, name: 'UI Glitch' },
  ];

  const [predictiveRisk, setPredictiveRisk] = useState(null);

  const fetchPredictiveRisk = () => {
    fetch('http://localhost:8000/api/predictive-risk')
      .then(res => res.json())
      .then(data => setPredictiveRisk(data))
      .catch(err => console.error("Risk AI offline", err));
  };

  const riskAnalysis = useMemo(() => {
    // If AI data is available, use it. Otherwise, fallback to local heuristic.
    if (predictiveRisk) {
      return {
        ...predictiveRisk,
        solutions: predictiveRisk.level === 'Critical' || predictiveRisk.level === 'High'
          ? ["Initiate Emergency Deep-Dive.", "Resource Re-allocation.", "Scope Decoupling."]
          : predictiveRisk.level === 'Medium'
            ? ["Targeted Refactoring.", "Dependency Audit.", "Stakeholder Briefing."]
            : ["Continuous Monitoring.", "Proactive Documentation.", "Sprint Optimization."]
      };
    }

    const riskKeywords = ['delay', 'blocker', 'risk', 'latency', 'debt', 'issue', 'shifted'];
    let riskCount = 0;
    submissions.slice(0, 10).forEach(sub => {
      const contentStr = JSON.stringify(sub.content).toLowerCase();
      riskCount += riskKeywords.filter(kw => contentStr.includes(kw)).length;
    });

    const riskLevel = riskCount > 5 ? 'High' : riskCount > 2 ? 'Medium' : 'Low';
    const riskColor = riskLevel === 'High' ? '#ef4444' : riskLevel === 'Medium' ? '#f59e0b' : '#10b981';

    return {
      level: riskLevel,
      count: riskCount,
      color: riskColor,
      probability: riskLevel === 'High' ? '75%' : riskLevel === 'Medium' ? '40%' : '15%',
      solutions: riskLevel === 'High' ? ["Initiate Emergency Deep-Dive.", "Resource Re-allocation."] : ["Monitor Closely."]
    };
  }, [submissions, predictiveRisk]);

  // Initial fetch and polling for AI signals
  useEffect(() => {
    fetchSubmissions();
    fetchPredictiveRisk();
    const interval = setInterval(fetchPredictiveRisk, 10000); // Sync every 10s
    return () => clearInterval(interval);
  }, []);

  // --- NEW: Fetch Real Employee List for Dropdown and Persona Mapping ---
  const [allEmployeesMap, setAllEmployeesMap] = useState(personas); // Default to hardcoded, replace with DB

  useEffect(() => {
    fetch('http://localhost:3100/api/employees', {
      headers: { 'x-employee-id': 'E-1769582067' }
    })
      .then(res => res.json())
      .then(data => {
        if (data && data.length > 0) {
          const dbMap = {};
          data.forEach(e => {
            // Deduplicate by name, keeping the first occurrence (or accumulating projects)
            if (!dbMap[e.name]) {
              dbMap[e.name] = {
                role: e.designation || 'Staff',
                team: e.team_name || 'Unassigned',
                id: e.emp_id,
                project: e.project_name || 'None'
              };
            }
          });
          setAllEmployeesMap(dbMap);

          // Optional: Switch selection to a valid user if Sarah is missing (unlikely)
          if (!dbMap[selectedEmp] && data[0]) {
            setSelectedEmp(data[0].name);
          }
        }
      })
      .catch(err => console.error("Failed to load employee list", err));
  }, []);

  const employeeNames = Object.keys(allEmployeesMap).sort();

  return (
    <div className="app-container">
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />

      <main className="main-content">
        <div className="employee-controls">
          <div className="employee-info">
            <Users size={18} color="var(--accent-primary)" />
            <select value={selectedEmp} onChange={e => setSelectedEmp(e.target.value)} style={{ border: 'none', background: 'transparent', fontWeight: 'bold' }}>
              {employeeNames.map(name => <option key={name} value={name}>{name}</option>)}
            </select>
          </div>
          <div className="view-selector">
            <button className={`view-btn ${viewMode === 'individual' ? 'active' : ''}`} onClick={() => setViewMode('individual')}>Individual</button>
            <button className={`view-btn ${viewMode === 'team' ? 'active' : ''}`} onClick={() => setViewMode('team')}>Team Overview</button>
          </div>
        </div>

        <AnimatePresence mode="wait">
          {activeTab === 'dashboard' && (
            <Dashboard
              selectedEmp={selectedEmp}
              viewMode={viewMode}
              empData={{ ...allEmployeesMap[selectedEmp], name: selectedEmp }}
              submissions={submissions}
              statsData={statsData}
              participationData={participationData}
              riskAnalysis={riskAnalysis}
              riskMatrixData={riskMatrixData}
            />
          )}
          {activeTab === 'database' && <DatabaseViewer submissions={submissions} refreshSubmissions={fetchSubmissions} />}
          {activeTab === 'daily' && <GenericReportGenerator type="Daily" settings={settings} empData={{ name: selectedEmp, ...allEmployeesMap[selectedEmp] }} />}
          {activeTab === 'weekly' && <GenericReportGenerator type="Weekly" settings={settings} empData={{ name: selectedEmp, ...allEmployeesMap[selectedEmp] }} />}
          {activeTab === 'monthly' && <GenericReportGenerator type="Monthly" settings={settings} empData={{ name: selectedEmp, ...allEmployeesMap[selectedEmp] }} />}
          {activeTab === 'mom' && <MoMGenerator settings={settings} empData={{ name: selectedEmp, ...allEmployeesMap[selectedEmp] }} />}
          {activeTab === 'psr' && <ProjectSurvey />}
          {activeTab === 'briefing' && <ExecutiveBriefing empData={{ name: selectedEmp, ...allEmployeesMap[selectedEmp] }} submissions={submissions} />}
          {activeTab === 'chat' && <ArchiveChat submissions={submissions} />}
          {activeTab === 'conflicts' && <ConflictDetector submissions={submissions} />}
          {activeTab === 'export' && (
            <div className="glass-card">
              <h1 style={{ marginBottom: '0.5rem' }}>Intelligence Archive & Export Hub</h1>
              <p style={{ color: 'var(--text-muted)', marginBottom: '2rem' }}>Generate high-fidelity strategic exports based on current organizational signals.</p>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
                <div className="glass-card" style={{ background: 'rgba(59, 130, 246, 0.03)' }}>
                  <h3 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
                    <Download size={20} color="var(--accent-primary)" />
                    Master Intelligence Summary
                  </h3>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '1.5rem' }}>
                    A comprehensive PDF audit of all 4 strategic lenses (Health, Sentiment, Risk, and Resources). Includes dual-track velocity markers and burn rates.
                  </p>
                  <button className="btn-primary" onClick={() => {
                    const data = {
                      context: viewMode,
                      subject: viewMode === 'individual' ? selectedEmp : `Team ${allEmployeesMap[selectedEmp]?.team}`,
                      team: allEmployeesMap[selectedEmp]?.team,
                      risk: riskAnalysis,
                      stats: statsData,
                      participation: participationData
                    };
                    import('./utils/pdfGenerator').then(m => m.generateIntelligencePDF(data));
                  }}>
                    Generate Master PDF
                  </button>
                </div>

                <div className="glass-card" style={{ background: 'rgba(239, 68, 68, 0.03)' }}>
                  <h3 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
                    <AlertCircle size={20} color="#ef4444" />
                    Real-Time Risk Ledger
                  </h3>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '1.5rem' }}>
                    Export a focused report of all "Red Zone" blockers and aging action items detected in the last 20 organizational signals.
                  </p>
                  <button className="btn-primary" style={{ background: '#ef4444' }}>
                    Export Risk Ledger (CSV)
                  </button>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'settings' && (
            <div className="glass-card">
              <h1>Strategic Configuration</h1>
              <div style={{ marginTop: '2rem', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div>
                    <h4 style={{ margin: 0 }}>High-Nuance Hybrid AI</h4>
                    <p style={{ margin: 0, fontSize: '0.8rem', color: 'var(--text-muted)' }}>Enables deep context analysis (Rectifies Linguistic Nuance disadvantage).</p>
                  </div>
                  <input type="checkbox" checked={settings.highNuanceAI} onChange={e => setSettings({ ...settings, highNuanceAI: e.target.checked })} />
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div>
                    <h4 style={{ margin: 0 }}>AES-256 Encrypted Mission Vault</h4>
                    <p style={{ margin: 0, fontSize: '0.8rem', color: 'var(--text-muted)' }}>Protects local archives (Rectifies Data Privacy disadvantage).</p>
                  </div>
                  <input type="checkbox" checked={settings.encryptedStorage} onChange={e => setSettings({ ...settings, encryptedStorage: e.target.checked })} />
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div>
                    <h4 style={{ margin: 0 }}>Multi-Node Bridge Sync</h4>
                    <p style={{ margin: 0, fontSize: '0.8rem', color: 'var(--text-muted)' }}>Enables cross-machine collaboration (Rectifies Sync disadvantage).</p>
                  </div>
                  <input type="checkbox" checked={settings.multiNodeSync} onChange={e => setSettings({ ...settings, multiNodeSync: e.target.checked })} />
                </div>
              </div>
            </div>
          )}
        </AnimatePresence>
      </main>
    </div>
  );
}

// --- NEW FEATURES: Intelligence Hub Components ---

const ExecutiveBriefing = ({ empData }) => {
  const [isPlaying, setIsPlaying] = useState(false);
  const [audioUrl, setAudioUrl] = useState(null);
  const [transcript, setTranscript] = useState("Click play to synthesize and listen to your daily executive briefing.");
  const [loading, setLoading] = useState(false);

  const handlePlay = async () => {
    if (audioUrl && isPlaying) {
      const audio = document.getElementById('briefing-audio');
      audio.pause();
      setIsPlaying(false);
      return;
    }

    if (audioUrl) {
      const audio = document.getElementById('briefing-audio');
      audio.play();
      setIsPlaying(true);
      return;
    }

    setLoading(true);
    try {
      const res = await fetch(`http://localhost:8000/api/briefing?emp_name=${empData.name}`);
      const data = await res.json();
      setTranscript(data.text);
      setAudioUrl(data.audio_url);

      // Delay slightly to ensure file is written to disk
      setTimeout(() => {
        const audio = document.getElementById('briefing-audio');
        audio.src = data.audio_url;
        audio.play();
        setIsPlaying(true);
        setLoading(false);
      }, 500);
    } catch (err) {
      console.error("Briefing failed", err);
      setLoading(false);
    }
  };

  return (
    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="glass-card" style={{ maxWidth: '800px', margin: '0 auto' }}>
      <audio id="briefing-audio" onEnded={() => setIsPlaying(false)} />
      <div style={{ textAlign: 'center', padding: '3rem' }}>
        <div
          className="logo-icon"
          style={{
            width: '80px', height: '80px', margin: '0 auto 2rem',
            background: isPlaying ? 'var(--accent-secondary)' : 'var(--accent-primary)',
            borderRadius: '50%', display: 'flex', alignItems: 'center',
            justifyContent: 'center', cursor: 'pointer',
            boxShadow: isPlaying ? '0 0 20px var(--accent-secondary)' : 'none'
          }}
          onClick={handlePlay}
        >
          {loading ? (
            <div className="spinner" style={{ width: '32px', height: '32px', border: '4px solid white', borderTopColor: 'transparent', borderRadius: '50%', animation: 'spin 1s linear infinite' }} />
          ) : isPlaying ? <Zap size={32} color="white" /> : <Headphones size={32} color="white" />}
        </div>
        <h1>Daily Executive Briefing</h1>
        <p style={{ color: 'var(--text-muted)' }}>AI-generated audio summary for <strong>{empData.name}</strong></p>

        <div className="glass-card" style={{ marginTop: '2rem', textAlign: 'left', background: 'rgba(0,0,0,0.02)' }}>
          <div style={{ fontSize: '0.7rem', fontWeight: 'bold', color: 'var(--accent-primary)', marginBottom: '1rem' }}>TRANSCRIPT PREVIEW</div>
          <p style={{ fontSize: '0.9rem', lineHeight: '1.6', fontStyle: 'italic' }}>"{transcript}"</p>
        </div>

        <div style={{ marginTop: '2rem', display: 'flex', gap: '1rem', justifyContent: 'center' }}>
          <button className="btn-primary" onClick={handlePlay} disabled={loading} style={{ width: 'auto', padding: '0 2rem' }}>
            {loading ? 'Synthesizing...' : isPlaying ? 'Pause Briefing' : 'Listen Now'}
          </button>
          {audioUrl && (
            <a href={audioUrl} download className="btn-primary" style={{ width: 'auto', padding: '0.75rem 2rem', background: '#e2e8f0', color: '#1e293b', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Download size={16} /> Download .mp3
            </a>
          )}
        </div>
      </div>
      <style>{`
        @keyframes spin { to { transform: rotate(360deg); } }
      `}</style>
    </motion.div>
  );
};

const ArchiveChat = () => {
  const [messages, setMessages] = useState([
    { role: 'ai', content: 'I have indexed all organizational signals. What specific decision or data point would you like to recall?' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSend = async () => {
    if (!input || loading) return;
    const userMsg = input;
    const newMessages = [...messages, { role: 'user', content: userMsg }];
    setMessages(newMessages);
    setInput('');
    setLoading(true);

    try {
      const res = await fetch(`http://localhost:8000/api/chat?query=${encodeURIComponent(userMsg)}`);
      const data = await res.json();
      setMessages([...newMessages, { role: 'ai', content: data.response }]);
    } catch (err) {
      setMessages([...newMessages, { role: 'ai', content: "Archive query failed. Ensure the AI Hub API is running." }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="glass-card" style={{ height: '700px', display: 'flex', flexDirection: 'column' }}>
      <div style={{ padding: '0 0 1.5rem', borderBottom: '1px solid #e2e8f0', marginBottom: '1.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 style={{ margin: 0 }}>Archive RAG Chat</h2>
        <span className="badge badge-blue">SEMANTIC SEARCH ACTIVE</span>
      </div>

      <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '1rem', paddingRight: '1rem' }}>
        {messages.map((m, i) => (
          <div key={i} style={{ alignSelf: m.role === 'user' ? 'flex-end' : 'flex-start', maxWidth: '80%', padding: '1rem', borderRadius: '16px', background: m.role === 'user' ? 'var(--accent-primary)' : '#f1f5f9', color: m.role === 'user' ? 'white' : '#1e293b' }}>
            <div style={{ fontSize: '0.65rem', fontWeight: 'bold', marginBottom: '0.3rem', opacity: 0.8 }}>{m.role === 'user' ? 'EXECUTIVE' : 'AI ARCHIVIST'}</div>
            <div style={{ fontSize: '0.85rem', lineHeight: '1.5' }}>{m.content}</div>
          </div>
        ))}
        {loading && <div style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>Querying archive...</div>}
      </div>

      <div style={{ display: 'flex', gap: '1rem', marginTop: '1.5rem' }}>
        <input
          className="form-control"
          placeholder="Ask about past decisions, metrics, or blockers..."
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && handleSend()}
        />
        <button className="btn-primary" style={{ width: 'auto', padding: '0 2rem' }} onClick={handleSend} disabled={loading}>
          {loading ? '...' : <Search size={18} />}
        </button>
      </div>
    </motion.div>
  );
};

const ConflictDetector = () => {
  const [conflicts, setConflicts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('http://localhost:8000/api/conflicts')
      .then(res => res.json())
      .then(data => {
        setConflicts(data);
        setLoading(false);
      })
      .catch(err => {
        console.error("Conflict fetch failed", err);
        setLoading(false);
      });
  }, []);

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <h1>Semantic Conflict Detector</h1>
      <p style={{ color: 'var(--text-muted)', marginBottom: '2rem' }}>AI cross-referencing between organizational reports to detect logical gaps and misalignments.</p>

      {loading ? (
        <p>Analyzing reports for contradictions...</p>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {conflicts.map((c, i) => (
            <div key={i} className="glass-card" style={{ borderLeft: `6px solid ${c.severity === 'High' ? '#ef4444' : '#f59e0b'}` }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
                <span style={{ fontWeight: 'bold', fontSize: '1.1rem' }}>{c.topic}</span>
                <span className={`badge ${c.severity === 'High' ? 'badge-red' : 'badge-amber'}`}>{c.severity} Conflict</span>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem', marginBottom: '1.5rem' }}>
                <div>
                  <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontWeight: 'bold' }}>SOURCE A: {c.sourceA}</div>
                  <p style={{ fontSize: '0.85rem', marginTop: '0.5rem' }}>Foundational signal detected.</p>
                </div>
                <div>
                  <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontWeight: 'bold' }}>SOURCE B: {c.sourceB}</div>
                  <p style={{ fontSize: '0.85rem', marginTop: '0.5rem' }}>Contradictory signal detected.</p>
                </div>
              </div>
              <div style={{ background: '#fffbeb', padding: '1.5rem', borderRadius: '12px', border: '1px solid #fef3c7' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#92400e', fontWeight: 'bold', fontSize: '0.8rem', marginBottom: '0.5rem' }}>
                  <Brain size={16} /> AI SYNTHESIS & RESOLUTION
                </div>
                <p style={{ fontSize: '0.9rem', color: '#1e293b', lineHeight: '1.6' }}>{c.description}</p>
                <div style={{ marginTop: '1rem', borderTop: '1px solid #fde68a', paddingTop: '1rem', fontSize: '0.85rem', color: '#047857', fontWeight: '500' }}>
                  <strong>Proposed Action:</strong> {c.solution}
                </div>
              </div>
            </div>
          ))}
          {conflicts.length === 0 && <p>No semantic conflicts detected across recent signals. Organizational alignment is high.</p>}
        </div>
      )}
    </motion.div>
  );
};

export default App;
