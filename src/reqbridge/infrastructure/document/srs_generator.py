
"""Generates IEEE-oriented SRS documents."""

from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.sax.saxutils import escape


class SRSGenerator:
    """Generates Word-compatible SRS documents."""

    def __init__(self):
        self.output_directory = Path("generated_documents")
        self.output_directory.mkdir(parents=True, exist_ok=True)

    def generate(self, requirement: dict) -> str:

        requirement_id = (
            requirement.get("requirement_id")
            or requirement.get("_id")
            or "unknown"
        )

        description = (
            requirement.get("clarified_description")
            or requirement.get("description")
            or ""
        )

        if not isinstance(description, str) or not description.strip():
            raise ValueError("Requirement description is missing.")

        quality = requirement.get("quality_analysis") or {}
        issues = quality.get("issues") or []

        paragraphs = []

        def add(text, style="Normal"):
            paragraphs.append((str(text), style))

        def heading(text):
            add(text, "Heading1")

        add("Software Requirements Specification", "Title")
        add("ReqBridge Generated SRS")
        add(f"Document ID: {requirement_id}")
        add(
            "Generated: "
            + datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        )

        heading("1. Introduction")

        add("1.1 Purpose", "Heading2")
        add(
            "This document describes the software requirements "
            "identified and analyzed through ReqBridge."
        )

        add("1.2 Scope", "Heading2")
        add(
            "This document defines the expected functionality "
            "and behavior of the proposed software system."
        )

        heading("2. Overall Description")

        add("2.1 Product Perspective", "Heading2")
        add(
            "The system is described through requirements "
            "provided by the client."
        )

        add("2.2 Product Functions", "Heading2")
        add(
            "The system shall provide the functionality "
            "described in the approved requirements."
        )

        heading("3. Functional Requirements")

        add("3.1 Requirement Description", "Heading2")
        add(description)

        heading("4. External Interface Requirements")

        add("4.1 User Interfaces", "Heading2")
        add(
            "The user interface shall support interactions "
            "specified in the approved requirements."
        )

        add("4.2 Software Interfaces", "Heading2")
        add(
            "Software interfaces shall be defined according "
            "to approved system requirements."
        )

        heading("5. Requirement Quality Analysis")

        for key in (
            "is_vague",
            "is_incomplete",
            "is_duplicate",
            "is_conflicting",
        ):
            add(
                f"{key.replace('_', ' ').title()}: "
                f"{quality.get(key, False)}"
            )

        add("5.1 Identified Issues", "Heading2")

        if issues:
            for issue in issues:
                add(f"• {issue}")
        else:
            add("No identified quality issues.")

        heading("6. Review and Approval")

        add(
            f"Requirement Status: "
            f"{requirement.get('status', 'pending')}"
        )

        add("Client/Business Analyst Approval: Pending")

        xml_paragraphs = []

        for text, style in paragraphs:

            safe_text = escape(text)

            xml_paragraphs.append(
                f'<w:p><w:pPr><w:pStyle w:val="{style}"/>'
                f'</w:pPr><w:r><w:t xml:space="preserve">'
                f'{safe_text}</w:t></w:r></w:p>'
            )

        document_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:body>
""" + "\n".join(xml_paragraphs) + """
<w:sectPr>
<w:pgSz w:w="12240" w:h="15840"/>
<w:pgMar w:top="1152" w:right="1152" w:bottom="1152" w:left="1152"/>
</w:sectPr>
</w:body>
</w:document>
"""

        styles_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:style w:type="paragraph" w:default="1" w:styleId="Normal">
<w:name w:val="Normal"/>
<w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial"/>
<w:sz w:val="22"/></w:rPr>
</w:style>
<w:style w:type="paragraph" w:styleId="Title">
<w:name w:val="Title"/>
<w:rPr><w:b/><w:sz w:val="36"/></w:rPr>
</w:style>
<w:style w:type="paragraph" w:styleId="Heading1">
<w:name w:val="heading 1"/>
<w:basedOn w:val="Normal"/>
<w:rPr><w:b/><w:sz w:val="28"/></w:rPr>
</w:style>
<w:style w:type="paragraph" w:styleId="Heading2">
<w:name w:val="heading 2"/>
<w:basedOn w:val="Normal"/>
<w:rPr><w:b/><w:sz w:val="24"/></w:rPr>
</w:style>
</w:styles>
"""

        content_types = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>
"""

        relationships = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>
"""

        document_relationships = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>
"""

        output_path = self.output_directory / (
            f"SRS_{requirement_id}.docx"
        )

        with ZipFile(output_path, "w", ZIP_DEFLATED) as docx:

            docx.writestr("[Content_Types].xml", content_types)
            docx.writestr("_rels/.rels", relationships)
            docx.writestr("word/document.xml", document_xml)
            docx.writestr("word/styles.xml", styles_xml)

            docx.writestr(
                "word/_rels/document.xml.rels",
                document_relationships,
            )

        return str(output_path.resolve())
