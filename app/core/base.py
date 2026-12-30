from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

# The LABELLING RULES: how database rules (constraints) get named.
# Predictable names let Alembic find and change them later.
NAMING_CONVENTION = {
    "pk": "pk_%(table_name)s",  # primary key  -> pk_users
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",  # foreign key -> fk_courses_instructor_id_users
    "uq": "uq_%(table_name)s_%(column_0_name)s",  # unique      -> uq_users_email
    "ix": "ix_%(column_0_label)s",  # index       -> ix_users_email
    "ck": "ck_%(table_name)s_%(constraint_name)s",  # check rule  -> ck_users_role
}


# The OFFICIAL FORM TEMPLATE: every table class (User, Course, ...) inherits from Base,
# so SQLAlchemy knows it is a table and applies the labelling rules above.
class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)
