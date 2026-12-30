import os
from flask import Flask, render_template, request, jsonify

from services.ai_analyzer import analyze_request
from services.validator import validate_analysis
import io
from html import escape
from flask import send_file
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import HRFlowable

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 100 * 1024


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    try:
        data = request.get_json(silent=True) or {}

        project_request = data.get("project_request", "")

        if not isinstance(project_request, str):
            return jsonify({
                "success": False,
                "error": "Invalid project request."
            }), 400

        project_request = project_request.strip()

        if not project_request:
            return jsonify({
                "success": False,
                "error": "Please enter a project request."
            }), 400

        if len(project_request) < 20:
            return jsonify({
                "success": False,
                "error": "Please provide more project details (at least 20 characters)."
            }), 400

        if len(project_request) > 12000:
            return jsonify({
                "success": False,
                "error": "Project request is too long. Maximum 12,000 characters."
            }), 400

        # Step 1: AI analysis
        analysis = analyze_request(project_request)

        # Step 2: Evidence validation
        analysis = validate_analysis(
            project_request,
            analysis
        )

        return jsonify({
            "success": True,
            "original_request": project_request,
            "analysis": analysis
        })

    except ValueError as error:

        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:

        app.logger.exception("Analysis failed")

        return jsonify({
            "success": False,
            "error": "Analysis could not be completed. Please check your API configuration and try again."
        }), 500


@app.errorhandler(413)
def request_too_large(error):

    return jsonify({
        "success": False,
        "error": "Request is too large."
    }), 413


@app.route("/health")
def health():

    return jsonify({
        "status": "healthy",
        "application": "BriefReady"
    })
@app.route("/download-pdf", methods=["POST"])
def download_pdf():
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "success": False,
                "error": "No project brief provided."
            }), 400

        project_title = data.get("project_title", "Project Brief")
        brief_content = data.get("brief_content", "")

        if not isinstance(brief_content, str) or not brief_content.strip():
            return jsonify({
                "success": False,
                "error": "Project brief is empty."
            }), 400

        pdf_buffer = io.BytesIO()

        document = SimpleDocTemplate(
            pdf_buffer,
            pagesize=A4,
            rightMargin=0.7 * inch,
            leftMargin=0.7 * inch,
            topMargin=0.8 * inch,
            bottomMargin=0.8 * inch
        )

        styles = getSampleStyleSheet()

        # Main title style
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Title"],
            fontSize=23,
            textColor=colors.HexColor("#6D28D9"),
            alignment=TA_CENTER,
            spaceAfter=12
        )

        # Section heading style
        heading_style = ParagraphStyle(
            "SectionHeading",
            parent=styles["Heading2"],
            fontSize=12,
            textColor=colors.HexColor("#6D28D9"),
            spaceBefore=14,
            spaceAfter=7
        )

        # Normal paragraph style
        normal_style = ParagraphStyle(
            "NormalText",
            parent=styles["BodyText"],
            fontSize=10,
            leading=16,
            textColor=colors.HexColor("#333333"),
            spaceAfter=5
        )

        # Bullet style
        bullet_style = ParagraphStyle(
            "BulletText",
            parent=normal_style,
            leftIndent=15,
            firstLineIndent=-10,
            spaceAfter=5
        )

        story = []

        # Add project title
        story.append(
            Paragraph(escape(project_title), title_style)
        )

        story.append(
            HRFlowable(
                width="100%",
                thickness=2,
                color=colors.HexColor("#8B5CF6"),
                spaceAfter=20
            )
        )

        # Process editable project brief
        lines = (
            brief_content
            .replace("\r\n", "\n")
            .replace("\r", "\n")
            .split("\n")
        )

        section_headings = [
            "PROJECT TITLE",
            "PROJECT OVERVIEW",
            "CONFIRMED DELIVERABLES",
            "CONFIRMED FEATURES",
            "CONSTRAINTS",
            "DEADLINE",
            "RESPONSIBILITIES",
            "ACCEPTANCE CRITERIA"
        ]

        for line in lines:

            line = line.strip()

            if not line:
                story.append(Spacer(1, 5))
                continue

            # Remove Markdown bold markers if present
            line = line.replace("**", "")

            # Section headings
            if line.upper() in section_headings:

                story.append(
                    Paragraph(
                        escape(line),
                        heading_style
                    )
                )

            # Bullet points
            elif line.startswith(("-", "•")):

                bullet_text = escape(line[1:].strip())

                story.append(
                    Paragraph(
                        "&#8226; " + bullet_text,
                        bullet_style
                    )
                )

            # Normal text
            else:

                story.append(
                    Paragraph(
                        escape(line),
                        normal_style
                    )
                )

        # Footer with page numbers
        def add_footer(canvas, doc):

            canvas.saveState()

            canvas.setStrokeColor(
                colors.HexColor("#DDD6FE")
            )

            canvas.line(
                0.7 * inch,
                0.6 * inch,
                A4[0] - 0.7 * inch,
                0.6 * inch
            )

            canvas.setFont("Helvetica", 8)

            canvas.setFillColor(
                colors.HexColor("#777777")
            )

            canvas.drawString(
                0.7 * inch,
                0.4 * inch,
                "Generated by BriefReady"
            )

            canvas.drawRightString(
                A4[0] - 0.7 * inch,
                0.4 * inch,
                f"Page {doc.page}"
            )

            canvas.restoreState()

        document.build(
            story,
            onFirstPage=add_footer,
            onLaterPages=add_footer
        )

        pdf_buffer.seek(0)

        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name="BriefReady_Project_Brief.pdf"
        )

    except Exception:

        app.logger.exception("PDF generation failed")

        return jsonify({
            "success": False,
            "error": "Unable to generate PDF. Please try again."
        }), 500
    
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )