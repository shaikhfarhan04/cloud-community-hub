
"""Initial database schema

Revision ID: 69923f6ad039
Revises:
Create Date: 2026-12-02

Creates the complete Cloud Community Hub database schema.
"""

from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision = "69923f6ad039"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():

    # 1. Users
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("full_name", sa.String(length=150), nullable=False),
        sa.Column("email", sa.String(length=254), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("user_type", sa.String(length=30), nullable=False),
        sa.Column("skills", sa.String(length=500), nullable=True),
        sa.Column("experience_years", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("is_active_account", sa.Boolean(), nullable=True),
        sa.PrimaryKeyConstraint("id")
    )

    op.create_index(
        "ix_users_email",
        "users",
        ["email"],
        unique=True
    )

    # 2. Categories
    op.create_table(
        "categories",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name")
    )

    # 3. Posts
    op.create_table(
        "posts",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("category_id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["category_id"], ["categories.id"]),
        sa.PrimaryKeyConstraint("id")
    )

    # 4. Post attachments
    op.create_table(
        "post_attachments",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("post_id", sa.Integer(), nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("s3_key", sa.String(length=512), nullable=False),
        sa.Column("content_type", sa.String(length=150), nullable=False),
        sa.Column("file_size", sa.BigInteger(), nullable=False),
        sa.Column("uploaded_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["post_id"], ["posts.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("s3_key")
    )

    op.create_index(
        "ix_post_attachments_post_id",
        "post_attachments",
        ["post_id"],
        unique=False
    )


def downgrade():

    # Drop tables in reverse dependency order
    op.drop_index(
        "ix_post_attachments_post_id",
        table_name="post_attachments"
    )

    op.drop_table("post_attachments")
    op.drop_table("posts")
    op.drop_table("categories")

    op.drop_index(
        "ix_users_email",
        table_name="users"
    )

    op.drop_table("users")
