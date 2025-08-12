from src.core.database import db


class WorkLog(db.Model):
    __tablename__ = 'work_log'

    id = db.Column(db.Integer, primary_key=True)
    jya_id = db.Column(
        db.Integer,
        db.ForeignKey('jya.id'),
        nullable=True,
        unique=True)
    proposal = db.Column(db.String(255), nullable=False)
    condition = db.Column(db.String(255), nullable=False)
    site = db.Column(db.String(255), nullable=False)
    day = db.Column(db.ARRAY(db.Boolean, dimensions=1), nullable=False)

    jya = db.relationship('JyA', back_populates='work_log')

    horse_id = db.Column(db.Integer, db.ForeignKey('horse.id'), nullable=True)
    horse = db.relationship('Horse', back_populates='work_log')
    professor_id = db.Column(
        db.Integer,
        db.ForeignKey('employee.id'),
        nullable=True)
    professor = db.relationship(
        'Employee',
        foreign_keys=[professor_id],
        back_populates='professor_work_logs')
    conductor_id = db.Column(
        db.Integer,
        db.ForeignKey('employee.id'),
        nullable=True)
    conductor = db.relationship(
        'Employee',
        foreign_keys=[conductor_id],
        back_populates='conductor_work_logs')
    assistant_id = db.Column(
        db.Integer,
        db.ForeignKey('employee.id'),
        nullable=True)
    assistant = db.relationship(
        'Employee',
        foreign_keys=[assistant_id],
        back_populates='assistant_work_logs')
