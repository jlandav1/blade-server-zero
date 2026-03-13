# app/models/gig_tool.py
from app.extensions import db

gig_tool = db.Table("gig_tool", db.metadata, db.Column("gig_id", db.Integer, db.ForeignKey("gigs.id", ondelete="CASCADE"), primary_key=True), db.Column("tool_id", db.Integer, db.ForeignKey("tools.id", ondelete="CASCADE"), primary_key=True))

