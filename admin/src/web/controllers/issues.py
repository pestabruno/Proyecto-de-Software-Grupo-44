from flask import Blueprint
from flask import render_template
from src.core import board

blueprint = Blueprint("issues", __name__, url_prefix="/consultas")


@blueprint.route("/")
def index():
    issues = "tabla"

    return render_template("issues/issues.html", issues=issues)
