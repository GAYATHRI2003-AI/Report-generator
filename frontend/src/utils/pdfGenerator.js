import jsPDF from 'jspdf';

// --- Bridge Config ---
const ARCHIVE_ENDPOINT = 'http://localhost:3100/upload';

const archiveToLocal = async (doc, fileName, type, rawData) => {
  console.log(`[Archive] Attempting to save ${fileName} (${type})...`);
  try {
    const blob = doc.output('blob');
    const formData = new FormData();
    formData.append('report', blob, fileName);
    formData.append('jsonData', JSON.stringify(rawData));

    const response = await fetch(ARCHIVE_ENDPOINT, {
      method: 'POST',
      headers: {
        'report-type': type,
        'x-employee-id': 'E-1769582067' // Executive Lead Auth
      },
      body: formData
    });

    if (response.ok) {
      const result = await response.json();
      console.log(`[Archive Success] Server responded:`, result);
      alert(`✅ STRATEGIC ARCHIVE & DB SUCCESS:\nReport verified, stored in reports/${type}, and input data committed to Database.`);
    } else {
      const errorText = await response.text();
      console.error('[Archive Error] Status:', response.status, errorText);
      alert(`❌ ARCHIVE FAILURE (Status ${response.status}):\n${errorText || 'The server rejected the file.'}`);
    }
  } catch (error) {
    console.error('[Archive Error] Connection failed:', error);
    alert(`⚠️ BRIDGE OFFLINE:\nThe Compulsory Archive Server is NOT reachable on port 3100.\n\nTo fix: Open terminal in project_core and run: node server.js`);
  }
};

// --- Helper to draw header ---
const drawHeader = (doc, title, color = [37, 99, 235]) => {
  doc.setFontSize(22);
  doc.setTextColor(color[0], color[1], color[2]);
  doc.text(title, 20, 20);
  doc.setLineWidth(0.5);
  doc.line(20, 25, 190, 25);
  doc.setTextColor(50, 50, 50);
};

export const generateMoMPDF = (data) => {
  const doc = new jsPDF();
  const { metadata, summary, decisions, actionItems, flags } = data;

  drawHeader(doc, 'Minutes of Meeting (MoM)');

  doc.setFontSize(12);
  doc.text(`Project: ${metadata.projectName || 'Internal Operations'}`, 20, 35);
  doc.text(`Date: ${metadata.date || new Date().toLocaleDateString()} | Time: ${metadata.time || '10:00 AM'}`, 20, 42);
  doc.text(`Venue/Link: ${metadata.venue || 'Virtual Meeting Platform'}`, 20, 49);

  if (flags && flags.length > 0) {
    doc.setTextColor(255, 77, 77);
    doc.setFont('helvetica', 'bold');
    doc.text('CRITICAL ANOMALIES:', 20, 60);
    flags.forEach((flag, i) => {
      doc.text(`- ${flag}`, 25, 67 + (i * 7));
    });
    doc.setTextColor(50, 50, 50);
    doc.setFont('helvetica', 'normal');
  }

  let yOffset = (flags && flags.length > 0) ? 85 : 65;

  doc.setFontSize(14);
  doc.setFont('helvetica', 'bold');
  doc.text('Key Decisions', 20, yOffset);
  doc.setFontSize(11);
  doc.setFont('helvetica', 'normal');
  const dList = (decisions && decisions.length > 0) ? decisions : ["Confirmed strategic alignment for the upcoming sprint cycle.", "Validated resource allocation for priority modules."];
  dList.forEach((dec, i) => {
    doc.text(`• ${dec}`, 25, yOffset + 7 + (i * 7));
  });

  yOffset += 15 + (dList.length * 7);

  doc.setFontSize(14);
  doc.setFont('helvetica', 'bold');
  doc.text('Operational Directives', 20, yOffset);

  doc.setFontSize(10);
  doc.text('Directive', 20, yOffset + 10);
  doc.text('Stakeholder', 100, yOffset + 10);
  doc.text('Priority', 170, yOffset + 10);
  doc.line(20, yOffset + 12, 190, yOffset + 12);

  const items = (actionItems && actionItems.length > 0) ? actionItems : [
    { task: "Execute cross-module dependency check", owner: "All Stakeholders", status: "High" },
    { task: "Brief department leads on recent architecture updates", owner: "Project Lead", status: "Medium" }
  ];
  items.forEach((item, i) => {
    const rowY = yOffset + 20 + (i * 10);
    doc.text(item.task || item.directive || 'General Directive', 20, rowY, { maxWidth: 75 });
    doc.text(item.owner || item.stakeholder || 'Assigned Personnel', 100, rowY);
    doc.text(item.status || item.priority || 'Medium', 170, rowY);
  });

  const fileName = `MoM_${(metadata.projectName || 'Report').replace(/\s+/g, '_')}_${metadata.date || 'Export'}.pdf`;
  doc.save(fileName);
  archiveToLocal(doc, fileName, 'mom', { metadata, summary, decisions, actionItems, flags });
};

export const generateGenericReportPDF = (data) => {
  const doc = new jsPDF();
  const { type, metadata, content } = data;
  const colors = {
    'Daily': [37, 99, 235],
    'Weekly': [16, 185, 129],
    'Monthly': [245, 158, 11]
  };

  drawHeader(doc, `${type} Status Report`, colors[type] || [37, 99, 235]);

  doc.setFontSize(12);
  doc.text(`Stakeholder: ${metadata.employeeName || 'Authorized User'}`, 20, 35);
  doc.text(`Team: ${metadata.team || 'General Staff'} | Date: ${metadata.date || new Date().toLocaleDateString()}`, 20, 42);

  let yOffset = 55;

  Object.entries(content).forEach(([section, text]) => {
    const sectionVal = text && text.trim() ? text : "Project activities are proceeding according to established timelines. No major variations or impediments reported for this sector during the current review cycle.";

    doc.setFontSize(14);
    doc.setFont('helvetica', 'bold');
    doc.text(section, 20, yOffset);

    doc.setFontSize(11);
    doc.setFont('helvetica', 'normal');
    const lines = doc.splitTextToSize(sectionVal, 170);
    doc.text(lines, 20, yOffset + 7);

    yOffset += 15 + (lines.length * 5);

    if (yOffset > 270) {
      doc.addPage();
      yOffset = 20;
    }
  });

  const fileName = `${type}_Report_${(metadata.employeeName || 'Personnel').replace(/\s+/g, '_')}_${metadata.date || 'Export'}.pdf`;
  doc.save(fileName);
  archiveToLocal(doc, fileName, type.toLowerCase(), { type, metadata, content });
};

export const generatePSRPDF = (data) => {
  const doc = new jsPDF();
  const { title, summary, swot, score } = data;

  drawHeader(doc, 'Project Status Report (PSR)', [14, 165, 233]);

  doc.setFontSize(12);
  doc.text(`Strategic Insight: ${title || 'Pulse Check'}`, 20, 35);
  doc.text(`Sentiment Score: ${score || 0}%`, 150, 35);

  let yOffset = 50;

  doc.setFontSize(14);
  doc.setFont('helvetica', 'bold');
  doc.text('Survey Objective', 20, yOffset);
  doc.setFontSize(11);
  doc.setFont('helvetica', 'normal');
  const summaryVal = summary || "Analyzing internal project sentiment to optimize team delivery and mitigate potential cross-functional risks.";
  const summaryLines = doc.splitTextToSize(summaryVal, 170);
  doc.text(summaryLines, 20, yOffset + 7);

  yOffset += 20 + (summaryLines.length * 5);

  doc.setFontSize(14);
  doc.setFont('helvetica', 'bold');
  doc.text('Strategic Outlook (SWOT)', 20, yOffset);

  const drawSwotSection = (label, content, y) => {
    doc.setFontSize(11);
    doc.setFont('helvetica', 'bold');
    doc.text(`${label}:`, 20, y);
    doc.setFont('helvetica', 'normal');
    const contentVal = content && content.trim() ? content : "Current assessment shows stable performance with minor architectural debt to be addressed in upcoming cycles.";
    const lines = doc.splitTextToSize(contentVal, 140);
    doc.text(lines, 45, y);
    return Math.max(lines.length * 7, 10);
  };

  yOffset += 10;
  yOffset += drawSwotSection('Strengths', swot.strengths, yOffset);
  yOffset += 2;
  yOffset += drawSwotSection('Weaknesses', swot.weaknesses, yOffset);
  yOffset += 2;
  yOffset += drawSwotSection('Opportunities', swot.opportunities, yOffset);
  yOffset += 2;
  yOffset += drawSwotSection('Threats', swot.threats, yOffset);

  const fileName = `PSR_${(title || 'Status').replace(/\s+/g, '_')}.pdf`;
  doc.save(fileName);
  archiveToLocal(doc, fileName, 'psr', data);
};

// --- Custom Chart Renderer for PDF (High-Fidelity Realism) ---
const drawMiniChart = (doc, data, x, y, width, height, color = [99, 102, 241], type = 'area', yLabel = '%', dataKey = 'actual') => {
  const padding = 22;
  const chartWidth = width - (padding * 2);
  const chartHeight = height - (padding * 2.5);

  doc.setDrawColor(180);
  doc.setLineWidth(0.4);
  doc.line(padding + x, y + height - padding, x + width - padding, y + height - padding);
  doc.line(padding + x, y + padding, x + padding, y + height - padding);

  doc.setFontSize(8);
  doc.setTextColor(60);
  doc.setFont('helvetica', 'bold');
  doc.text(`Unit: [${yLabel}]`, x + padding, y + padding - 4);

  doc.setFont('helvetica', 'normal');
  doc.setFontSize(7);
  [0, 25, 50, 75, 100].forEach(val => {
    const tickY = y + height - padding - (val / 100 * chartHeight);
    doc.setDrawColor(240);
    doc.line(x + padding, tickY, x + width - padding, tickY);
    doc.setDrawColor(180);
    doc.line(x + padding - 4, tickY, x + padding, tickY);
    doc.text(`${val}`, x + padding - 15, tickY + 2);
  });

  doc.setFontSize(8);
  doc.setFont('helvetica', 'bold');
  doc.text('Performance Cycles (20-Day Windows)', x + (width / 2) - 35, y + height - 2);

  const stepX = chartWidth / (data.length - 1);
  const maxVal = 100;

  doc.setDrawColor(color[0], color[1], color[2]);
  doc.setLineWidth(1.2);

  const points = data.map((d, i) => {
    let val = d[dataKey] || 0;
    if (dataKey === 'budget') val = val / 100;
    return {
      x: x + padding + (i * stepX),
      y: y + height - padding - (val / 100 * chartHeight)
    };
  });

  if (type === 'area') {
    for (let i = 0; i < points.length - 1; i++) {
      doc.line(points[i].x, points[i].y, points[i + 1].x, points[i + 1].y);
      doc.setFillColor(color[0], color[1], color[2]);
      doc.circle(points[i].x, points[i].y, 0.9, 'F');
    }
    doc.circle(points[points.length - 1].x, points[points.length - 1].y, 0.9, 'F');

    doc.setFontSize(7);
    doc.setFont('helvetica', 'normal');
    data.forEach((d, i) => {
      if (i % 2 === 0) {
        doc.text(d.name, x + padding + (i * stepX) - 5, y + height - padding + 10);
      }
    });
  }
};

export const generateIntelligencePDF = (data) => {
  const { context, subject, team, risk, stats, participation } = data;
  const doc = new jsPDF();
  const primaryColor = [30, 41, 59];
  const accentColor = [37, 99, 235];

  drawHeader(doc, 'Strategic Intelligence Master Audit', primaryColor);

  doc.setFontSize(10);
  doc.setTextColor(100);
  doc.text(`Scope: ${context === 'team' ? 'Directorial (Team)' : 'Operational (Individual)'}`, 20, 32);
  doc.text(`Subject: ${subject} (${team})`, 20, 37);
  doc.text(`Audit Cycle: 20-Day Execution Window | Exported: ${new Date().toLocaleString()}`, 20, 42);

  let y = 55;
  doc.setFontSize(14);
  doc.setFont('helvetica', 'bold');
  doc.setTextColor(accentColor[0], accentColor[1], accentColor[2]);
  doc.text('Lens I: Project Health & Execution Velocity', 20, y);

  doc.setFontSize(10);
  doc.setFont('helvetica', 'normal');
  doc.setTextColor(80);
  const healthDesc = context === 'team'
    ? "Collective velocity analysis indicates the aggregate achievement against strategic targets. The dual-track markers below compare actual output versus the 90% optimal baseline."
    : `Individual performance audit for ${subject} focusing on milestone completion and efficiency variance relative to team benchmarks.`;
  doc.text(doc.splitTextToSize(healthDesc, 170), 20, y + 7);

  drawMiniChart(doc, stats, 20, y + 15, 170, 45, [16, 185, 129], 'area', '%', 'actual');

  doc.setFontSize(9);
  doc.text('Achievement vs Target Distribution:', 20, y + 65);
  stats.forEach((s, i) => {
    doc.text(`${s.name}: ${s.actual}% Achievement (Target: ${s.target}%)`, 25, y + 72 + (i * 5));
  });

  doc.addPage();
  drawHeader(doc, 'Strategic Intelligence Audit (Cont.)', primaryColor);
  y = 40;

  doc.setFontSize(14);
  doc.setFont('helvetica', 'bold');
  doc.setTextColor(139, 92, 246);
  doc.text('Lens II: Sentiment & Collaboration Map', 20, y);

  doc.setFontSize(10);
  doc.setFont('helvetica', 'normal');
  doc.setTextColor(80);
  const sentDesc = "Linguistic elevation analysis derived from organizational signals. Tracks the psychological 'Mood Index' and participation density across the review period.";
  doc.text(doc.splitTextToSize(sentDesc, 170), 20, y + 7);

  drawMiniChart(doc, stats, 20, y + 15, 170, 45, [139, 92, 246], 'area', '%', 'sentiment');

  doc.setFontSize(9);
  doc.text('Engagement Share:', 20, y + 65);
  participation.slice(0, 4).forEach((p, i) => {
    doc.text(`${p.name}: ${p.value}% share of voice`, 100 * (i % 2) + 25, y + 72 + (Math.floor(i / 2) * 6));
  });

  y += 95;

  doc.setFontSize(14);
  doc.setFont('helvetica', 'bold');
  doc.setTextColor(239, 68, 68);
  doc.text('Lens III: Risk & Blocker Matrix', 20, y);

  doc.setFontSize(10);
  doc.setFont('helvetica', 'normal');
  doc.setTextColor(50);
  doc.text("Autonomous risk identification focusing on aging action items and technical debt. Probability: " + risk.level, 20, y + 7);

  risk.solutions.forEach((sol, i) => {
    doc.setFillColor(245, 245, 245);
    doc.setDrawColor(200);
    doc.rect(20, y + 12 + (i * 10), 170, 8, 'FD');
    doc.setTextColor(30, 41, 59);
    doc.text(`• Tactical Mitigation: ${sol}`, 25, y + 17 + (i * 10));
  });

  doc.addPage();
  drawHeader(doc, 'Strategic Intelligence Audit (Final)', primaryColor);
  y = 40;

  doc.setFontSize(14);
  doc.setFont('helvetica', 'bold');
  doc.setTextColor(245, 158, 11);
  doc.text('Lens IV: Resource Hub & Burn Rate', 20, y);

  doc.setFontSize(10);
  doc.setFont('helvetica', 'normal');
  doc.setTextColor(80);
  doc.text("Economic audit of operational budget versus time allocation per sector (Execution vs. Tech Debt).", 20, y + 7);

  drawMiniChart(doc, stats, 20, y + 15, 170, 45, [245, 158, 11], 'area', '$', 'budget');

  doc.setTextColor(50);
  doc.text('Operational Directives:', 20, y + 70);
  doc.text('1. Re-align resource distribution for technical debt reduction.', 25, y + 77);
  doc.text('2. Validate security vault encryption sequences.', 25, y + 83);
  doc.text('3. Synchronize cross-module bridge latency targets.', 25, y + 89);

  doc.save(`Master_Audit_${subject.replace(/\s+/g, '_')}_${new Date().getMonth() + 1}.pdf`);
};
