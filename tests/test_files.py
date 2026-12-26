import io
import zipfile
from docx import Document
from flask import Flask
from api.file_routes import files_api


def test_extraction_docx_et_zip():
    app = Flask(__name__)
    app.register_blueprint(files_api)
    doc, docx = Document(), io.BytesIO()
    doc.add_paragraph("Bonjour Word")
    doc.save(docx)
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("cours/a.txt", "Texte du zip")
    docx.seek(0)
    archive.seek(0)
    reply = app.test_client().post("/api/extract", data={"files": [(docx, "a.docx"), (archive, "b.zip")]})
    assert [f["text"].strip() for f in reply.get_json()["files"]] == ["Bonjour Word", "Texte du zip"]
