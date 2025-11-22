from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from datetime import datetime
import logging
import io
from services.graph_exporter import export_graph_png

logger = logging.getLogger(__name__)

def generate_forensic_report(data: dict, output_path: str):
    """Generate a forensic PDF report"""
    try:
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=12
        )
        
        disclaimer_style = ParagraphStyle(
            'Disclaimer',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.red,
            alignment=TA_CENTER,
            spaceAfter=20
        )
        
        # Header
        story.append(Paragraph("TOR Network Analyzer", title_style))
        story.append(Paragraph("Tamil Nadu Police - Forensic Training Edition", styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Disclaimer
        disclaimer_text = """
        <b>LEGAL DISCLAIMER:</b> This tool is for educational and authorized forensic training purposes only.
        It uses public TOR directory data and investigator-supplied network logs. This system performs
        statistical correlation analysis and does not attempt to break TOR encryption or deanonymize users.
        All analysis must be conducted with proper legal authority and oversight.
        """
        story.append(Paragraph(disclaimer_text, disclaimer_style))
        story.append(Spacer(1, 0.3*inch))
        
        # Case Information
        story.append(Paragraph("Case Information", heading_style))
        case_data = data.get("case", {})
        case_table_data = [
            ["Case ID:", case_data.get("case_id", "N/A")],
            ["Investigator:", case_data.get("investigator", "N/A")],
            ["Description:", case_data.get("description", "N/A")],
            ["Created:", case_data.get("created_at", "N/A")],
            ["Status:", case_data.get("status", "N/A")]
        ]
        case_table = Table(case_table_data, colWidths=[2*inch, 4*inch])
        case_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
        ]))
        story.append(case_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Evidence Chain of Custody
        story.append(Paragraph("Evidence Chain of Custody", heading_style))
        flows_data = data.get("flows", {})
        evidence_text = f"""
        Total flows analyzed: {flows_data.get('total', 0)}<br/>
        File hashes: {', '.join(flows_data.get('file_hashes', [])[:3])}
        """
        story.append(Paragraph(evidence_text, styles['Normal']))
        story.append(Spacer(1, 0.3*inch))
        
        # Correlation Results
        story.append(Paragraph("Correlation Analysis Results", heading_style))
        correlation = data.get("correlation", {})
        candidates = correlation.get("candidates", [])
        
        if candidates:
            story.append(Paragraph(f"<b>Executive Summary:</b> Analysis identified {len(candidates)} probable origin candidates.", styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
            
            # Top candidates table
            story.append(Paragraph("Top Probable Origin IPs", heading_style))
            candidate_table_data = [["Rank", "Origin IP", "Confidence", "Timing Score", "Bandwidth Score"]]
            
            for candidate in candidates[:10]:
                candidate_table_data.append([
                    str(candidate.get("rank", "N/A")),
                    candidate.get("origin_ip", "N/A"),
                    f"{candidate.get('confidence', 0):.2%}",
                    f"{candidate.get('timing_score', 0):.2f}",
                    f"{candidate.get('bandwidth_score', 0):.2f}"
                ])
            
            candidate_table = Table(candidate_table_data, colWidths=[0.7*inch, 2*inch, 1.2*inch, 1.2*inch, 1.2*inch])
            candidate_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
            ]))
            story.append(candidate_table)
            story.append(Spacer(1, 0.3*inch))
            
            # Network Graph Visualization
            story.append(PageBreak())
            story.append(Paragraph("Network Topology Visualization", heading_style))
            story.append(Paragraph("The following graph shows the probable TOR circuit paths identified in this analysis:", styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
            
            try:
                # Generate graph image
                graph_png_bytes = export_graph_png(correlation, data.get("case", {}).get("case_id", "UNKNOWN"))
                graph_img = Image(io.BytesIO(graph_png_bytes), width=6.5*inch, height=5*inch)
                story.append(graph_img)
                story.append(Spacer(1, 0.2*inch))
                
                # Graph legend
                legend_text = """
                <b>Graph Legend:</b><br/>
                • <font color="green">Green nodes:</font> Origin IPs and Entry relays<br/>
                • <font color="blue">Blue nodes:</font> Middle relays<br/>
                • <font color="orange">Orange nodes:</font> Exit relays and Destinations<br/>
                • Arrows indicate direction of traffic flow through the TOR network
                """
                story.append(Paragraph(legend_text, styles['Normal']))
            except Exception as e:
                logger.warning(f"Could not generate graph for report: {e}")
                story.append(Paragraph("Graph visualization unavailable", styles['Normal']))
            
            story.append(Spacer(1, 0.3*inch))
            
            # Detailed breakdown for top candidate
            if candidates:
                top_candidate = candidates[0]
                story.append(Paragraph("Top Candidate Detailed Analysis", heading_style))
                detail_text = f"""
                <b>Origin IP:</b> {top_candidate.get('origin_ip', 'N/A')}<br/>
                <b>Overall Confidence:</b> {top_candidate.get('confidence', 0):.2%}<br/>
                <b>Score Breakdown:</b><br/>
                - Timing Score: {top_candidate.get('timing_score', 0):.4f} (temporal correlation)<br/>
                - Bandwidth Score: {top_candidate.get('bandwidth_score', 0):.4f} (relay capacity)<br/>
                - Repeat Score: {top_candidate.get('repeat_score', 0):.4f} (pattern frequency)<br/>
                - Prior Score: {top_candidate.get('prior_score', 0):.4f} (relay characteristics)<br/>
                """
                story.append(Paragraph(detail_text, styles['Normal']))
        else:
            story.append(Paragraph("No probable candidates identified in this analysis.", styles['Normal']))
        
        story.append(Spacer(1, 0.3*inch))
        
        # Methodology
        story.append(PageBreak())
        story.append(Paragraph("Methodology & Limitations", heading_style))
        methodology_text = """
        <b>Analysis Approach:</b><br/>
        This system performs statistical correlation between observed network flows and public TOR relay data.
        The correlation engine uses a Bayesian-inspired scoring model that considers:<br/>
        <br/>
        1. <b>Temporal Correlation:</b> Time window analysis between entry and exit events<br/>
        2. <b>Flow Characteristics:</b> Packet size, count, and protocol patterns<br/>
        3. <b>Relay Properties:</b> Bandwidth, uptime, and role flags<br/>
        4. <b>Pattern Repetition:</b> Historical frequency of similar patterns<br/>
        <br/>
        <b>Important Limitations:</b><br/>
        • This is a probabilistic analysis tool, not definitive proof<br/>
        • TOR is designed to resist traffic analysis; correlation is inherently uncertain<br/>
        • Results may include false positives and false negatives<br/>
        • This tool does not break encryption or compromise TOR security<br/>
        • All findings must be corroborated with additional evidence<br/>
        • Use only with proper legal authorization and oversight<br/>
        <br/>
        <b>Recommended Next Steps:</b><br/>
        • Obtain ISP logs for identified candidate IPs (with legal warrant)<br/>
        • Cross-reference with other investigative data sources<br/>
        • Consult with legal counsel before taking action<br/>
        • Document all investigative steps for chain of custody<br/>
        """
        story.append(Paragraph(methodology_text, styles['Normal']))
        story.append(Spacer(1, 0.3*inch))
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        footer_text = f"""
        <b>Report Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br/>
        <b>System Version:</b> 1.0.0<br/>
        <b>For Official Use Only</b> - Tamil Nadu Police Forensic Training Division
        """
        story.append(Paragraph(footer_text, styles['Normal']))
        
        # Build PDF
        doc.build(story)
        logger.info(f"Report generated successfully: {output_path}")
        
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        raise
