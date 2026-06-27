import io
import os

from datetime import datetime
from fastapi import HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT

from app.models.case import Case
from app.models.evidence import Evidence
from app.models.analysis_result import AnalysisResult


class ReportService:

    @staticmethod
    def _get_case(db: Session, case_id: int, user_id: int) -> Case:
        case = db.query(Case).filter(
            Case.id == case_id,
            Case.user_id == user_id
        ).first()
        if not case:
            raise HTTPException(status_code=404, detail="Kasus tidak ditemukan")
        return case

    @staticmethod
    def generate_report(db: Session, case_id: int, user_id: int) -> StreamingResponse:
        case = ReportService._get_case(db, case_id, user_id)

        analysis = db.query(AnalysisResult).filter(
            AnalysisResult.case_id == case_id
        ).first()

        evidences = db.query(Evidence).filter(
            Evidence.case_id == case_id
        ).all()

        if not analysis:
            raise HTTPException(
                status_code=404,
                detail="Hasil analisis belum tersedia untuk kasus ini"
            )

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )

        styles = getSampleStyleSheet()
        story = []

        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Title'],
            fontSize=16,
            spaceAfter=6,
            alignment=TA_CENTER
        )
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.grey,
            alignment=TA_CENTER,
            spaceAfter=20
        )
        section_style = ParagraphStyle(
            'SectionHeader',
            parent=styles['Heading2'],
            fontSize=11,
            textColor=colors.HexColor('#1a1a2e'),
            spaceBefore=16,
            spaceAfter=8
        )
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['Normal'],
            fontSize=10,
            leading=16,
            spaceAfter=6
        )

        # -- Header --
        story.append(Paragraph("LAPORAN AHLI HUKUM REKONSTRUKSI TAA", title_style))
        story.append(Paragraph("Berkas BAP Olah TKP", subtitle_style))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#cccccc')))
        story.append(Spacer(1, 12))

        # -- Info Kasus --
        case_ref = f"TAA-{case.tanggal.year}-{str(case.id).zfill(3)}"
        info_data = [
            ["Case Ref", f": {case_ref}"],
            ["Judul Kasus", f": {case.judul_kasus}"],
            ["Tanggal Kejadian", f": {case.tanggal.strftime('%d %B %Y, %H:%M')}"],
            ["Status", f": {case.status.upper()}"],
            ["Tanggal Laporan", f": {datetime.now().strftime('%d %B %Y, %H:%M')}"],
        ]
        info_table = Table(info_data, colWidths=[4*cm, 13*cm])
        info_table.setStyle(TableStyle([
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        story.append(info_table)
        story.append(Spacer(1, 12))
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#cccccc')))

        # -- Kronologi --
        story.append(Paragraph("DESKRIPSI NARASI KRONOLOGI", section_style))
        story.append(Paragraph(analysis.kronologi, body_style))

        # -- Confidence Score --
        story.append(Paragraph("CONFIDENCE SCORE", section_style))
        score_data = [
            ["Overall Confidence Score", analysis.confidence_score]
        ]
        score_table = Table(score_data, colWidths=[10*cm, 7*cm])
        score_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f0f4ff')),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#1a1a2e')),
            ('ALIGN', (1, 0), (1, -1), 'CENTER'),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
        ]))
        story.append(score_table)

        # -- Bukti Visual --
        foto_evidences = [
            e for e in evidences
            if e.jenis_bukti in ("foto_kendaraan", "foto_tkp")
            and os.path.exists(e.path_file)
        ]

        if foto_evidences:
            story.append(Paragraph("BUKTI VISUAL TERUNGGAH", section_style))
            for evidence in foto_evidences:
                try:
                    img = Image(evidence.path_file, width=8*cm, height=5*cm)
                    label = Paragraph(
                        f"{evidence.jenis_bukti.replace('_', ' ').upper()}",
                        body_style
                    )
                    story.append(label)
                    story.append(img)
                    story.append(Spacer(1, 8))
                except Exception:
                    pass

        # -- Footer --
        story.append(Spacer(1, 20))
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#cccccc')))
        story.append(Spacer(1, 8))
        story.append(Paragraph(
            "Laporan ini dibuat secara otomatis oleh sistem AI Traffic Accident Analysis. "
            "Laporan ini bersifat asistensi dan tidak menggantikan keputusan hukum.",
            ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.grey, alignment=TA_CENTER)
        ))

        doc.build(story)
        buffer.seek(0)

        filename = f"Berkas_BAP_Olah_TKP_{case_ref}.pdf"
        return StreamingResponse(
            buffer,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )

    @staticmethod
    def get_all_reports(db: Session, user_id: int) -> list:
        cases = db.query(Case).filter(
            Case.user_id == user_id
        ).order_by(Case.tanggal.desc()).all()

        reports = []
        for case in cases:
            analysis = db.query(AnalysisResult).filter(
                AnalysisResult.case_id == case.id
            ).first()

            if analysis:
                case_ref = f"TAA-{case.tanggal.year}-{str(case.id).zfill(3)}"
                reports.append({
                    "case_id": case.id,
                    "case_ref": case_ref,
                    "judul_kasus": case.judul_kasus,
                    "tanggal": case.tanggal,
                    "filename": f"Berkas_BAP_Olah_TKP_{case_ref}.pdf"
                })

        return reports